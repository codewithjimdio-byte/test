from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

import google.generativeai as genai
import pandas as pd
import base64
import mimetypes
import tempfile
import json
import os
import logging
from dotenv import load_dotenv

# --------------------- LOGGING ---------------------
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# --------------------- ENV -------------------------
load_dotenv()
API_KEY = os.getenv("GOOGLE_API_KEY")
if not API_KEY:
    raise ValueError("GOOGLE_API_KEY missing")

genai.configure(api_key=API_KEY)

# --------------------- FASTAPI ---------------------
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # ✅ Allows all origins (for development)
    allow_methods=["*"],  # ✅ Allows all HTTP methods
    allow_headers=["*"],
    allow_credentials=True
)
# --------------------- CONSTANTS -------------------
MAPPING_FILE_PATH = r"sample_data.xlsx"

# --------------------- JSON SAFE PARSER ------------
def safe_json_loads(text: str):
    if not text or not text.strip():
        raise ValueError("Model returned empty response.")

    try:
        return json.loads(text)
    except:
        pass

    try:
        s = text.find("{")
        e = text.rfind("}")
        if s != -1 and e != -1:
            return json.loads(text[s:e+1])
    except:
        pass

    raise ValueError(f"Invalid JSON returned by model:\n{text}")


# --------------------- UTILS ------------------------
def save_temp(upload: UploadFile):
    ext = os.path.splitext(upload.filename)[1]
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=ext)
    tmp.write(upload.file.read())
    tmp.close()
    return tmp.name


def create_file_obj(path: str):
    mime, _ = mimetypes.guess_type(path)
    if not mime:
        mime = "application/octet-stream"

    with open(path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode("utf-8")

    return {"inline_data": {"mime_type": mime, "data": encoded}}


def load_mapping(path: str):
    df = pd.read_excel(path, sheet_name="Sheet1")
    df["document_type"] = df["document_type"].ffill()
    df = df[df["Attributes"].notna()]

    mapping = {}
    for doc_type, grp in df.groupby("document_type"):
        cleaned = []
        for val in grp["Attributes"]:
            attr = str(val).strip()
            if attr and attr[0].isdigit():
                for i, c in enumerate(attr):
                    if c.isalpha():
                        attr = attr[i:].strip()
                        break
            cleaned.append(attr)
        mapping[doc_type] = cleaned

    return mapping


# --------------------- ROUTES -----------------------
@app.get("/api/get-mapping")
async def get_mapping():
    return load_mapping(MAPPING_FILE_PATH)


# ---------------- SINGLE LLM PIPELINE ----------------
@app.post("/api/process-document")
async def process_document(file: UploadFile = File(...)):
    temp_path = save_temp(file)

    try:
        mapping = load_mapping(MAPPING_FILE_PATH)
        doc_types = list(mapping.keys())

        numbered_types = "\n".join([f"{i+1}. {t}" for i, t in enumerate(doc_types)])

        prompt = f"""You are an AI Document Intelligence System with expertise in document analysis and classification.

==============================================
TASK 1: SOURCE ANALYSIS
==============================================
Analyze the document source and provide:
- source_type: Choose ONE from [Scanned, Digital/Native, Photographed, Screenshot]
- confidence: Choose ONE from [high, medium, low]
- quality_score: Rate from 1-10 (1=poor, 10=excellent)
- reasoning: Brief explanation of your assessment

==============================================
TASK 2: DOCUMENT TYPE IDENTIFICATION
==============================================
**CRITICAL INSTRUCTIONS:**
1. You MUST select EXACTLY ONE document type from the list below
2. The selected type MUST match EXACTLY as written (case-sensitive)
3. Carefully examine ALL text, headers, logos, layouts, and structural elements
4. If uncertain between multiple types, choose the MOST SPECIFIC match
5. ONLY return "Not Applicable" if the document truly matches NONE of the types

**AVAILABLE DOCUMENT TYPES:**
{numbered_types}

**SELECTION CRITERIA:**
- Read ALL visible text in the document carefully
- Look for document titles, headers, and official labels
- Examine the document structure and format
- Consider the purpose and content of the document
- Match against the EXACT type names provided above

==============================================
TASK 3: ATTRIBUTE EXTRACTION
==============================================
**LANGUAGE REQUIREMENTS (MANDATORY):**
- Extract ALL text in ENGLISH ONLY
- Translate any Kannada, Hindi, or regional language text to English
- NEVER output non-English characters
- NEVER use transliteration (e.g., "ನಾಮ" should become "Name", NOT "Naama")
- If translation is impossible, use "Not Found"

**EXTRACTION RULES:**
- If document_type = "Not Applicable": return empty extraction object {{}}
- Otherwise: Extract ALL attributes listed for that document type
- Use the attribute mapping provided below
- Return "Not Found" for missing attributes
- Ensure all dates are in DD/MM/YYYY format
- Ensure all monetary values include currency symbols

**ATTRIBUTE MAPPING:**
{json.dumps(mapping, indent=2)}

==============================================
OUTPUT FORMAT (JSON ONLY - NO MARKDOWN)
==============================================
Return ONLY valid JSON in this EXACT structure:

{{
  "source_info": {{
    "source_type": "string",
    "confidence": "string",
    "quality_score": number,
    "reasoning": "string"
  }},
  "identification": {{
    "document_type": "string",
    "confidence": "string",
    "reasoning": "string"
  }},
  "extraction": {{
    "attribute_name": "extracted_value"
  }}
}}

**IMPORTANT:**
- Return ONLY the JSON object
- NO markdown code blocks (no ```json```)
- NO explanatory text before or after
- NO comments in the JSON
- Ensure all strings are properly escaped
- Double-check document_type matches EXACTLY from the list
"""

        model = genai.GenerativeModel("gemini-2.0-flash-exp")
        file_obj = create_file_obj(temp_path)

        response = model.generate_content(
            contents=[prompt, file_obj],
            generation_config={
                "temperature": 0.1,
                "top_p": 0.95,
                "top_k": 40,
            }
        )

        logger.info(f"Raw model response: {response.text[:500]}...")

        result = safe_json_loads(response.text)

        # Validate and correct document type
        doc_type = result.get("identification", {}).get("document_type", "")

        # Case-insensitive matching with correction
        matched_type = None
        for valid_type in doc_types:
            if doc_type.lower() == valid_type.lower():
                matched_type = valid_type
                break

        if matched_type:
            result["identification"]["document_type"] = matched_type
        else:
            logger.warning(f"Document type '{doc_type}' not found in mapping. Available types: {doc_types}")
            result["identification"]["document_type"] = "Not Applicable"
            result["identification"]["confidence"] = "low"
            result["identification"]["reasoning"] = f"Original classification '{doc_type}' not found in allowed types"
            result["extraction"] = {}

        result["filename"] = file.filename
        logger.info(f"Final result: {json.dumps(result, indent=2)}")

        return JSONResponse(content=result)

    except Exception as e:
        logger.error(f"ERROR processing document: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)


# --------------------- RUN -------------------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
