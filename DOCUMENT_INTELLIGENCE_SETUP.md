# Document Intelligence API - Setup & Improvements

## Overview
This document explains the improvements made to fix document type extraction issues in the AI-powered document intelligence system.

## Key Issues Fixed

### 1. **Malformed Prompt Structure**
**Problem:** The original prompt had incomplete "STRICT DISAMBIGUATION RULES" section with no actual rules defined.

**Solution:** Restructured the prompt with clear, numbered sections and specific instructions for each task.

### 2. **Unclear Document Type Selection**
**Problem:** The LLM wasn't receiving clear enough instructions on how to match document types exactly.

**Solution:** Added explicit instructions:
- MUST select EXACTLY ONE type from the provided list
- Type names are case-sensitive
- Detailed selection criteria (examine headers, logos, layout, structure)
- Clear fallback to "Not Applicable" only if truly no match

### 3. **Model Selection**
**Change:** Switched from `gemini-2.5-pro` to `gemini-2.0-flash-exp`
- Faster response times
- Better instruction following for structured tasks
- More cost-effective

### 4. **Case-Insensitive Matching with Correction**
**Added:** Post-processing validation that:
- Checks if returned document type exists in mapping
- Performs case-insensitive matching
- Corrects the type name to match exactly
- Logs warnings for debugging

### 5. **Better Language Translation Instructions**
**Enhanced:** More explicit rules for Kannada/regional language translation:
- Examples of what NOT to do (transliteration)
- Clear examples of correct translation
- Mandatory English-only output

### 6. **Improved Logging**
**Added:**
- Log raw model responses for debugging
- Log final processed results
- Warning logs when document type doesn't match
- Error logging with stack traces

## Setup Instructions

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Environment
```bash
cp .env.example .env
# Edit .env and add your Google API key
```

### 3. Generate Sample Data
```bash
python create_sample_data.py
```

This creates `sample_data.xlsx` with document types:
- Aadhaar Card
- PAN Card
- Driving License
- Passport
- Voter ID
- Bank Statement
- Electricity Bill
- Property Tax Receipt
- Ration Card
- Birth Certificate

### 4. Run the API
```bash
python main2.py
```

The API will start at `http://localhost:8000`

## API Endpoints

### GET `/api/get-mapping`
Returns the current document type and attribute mapping.

### POST `/api/process-document`
Processes an uploaded document and returns:
```json
{
  "source_info": {
    "source_type": "Scanned|Digital/Native|Photographed|Screenshot",
    "confidence": "high|medium|low",
    "quality_score": 1-10,
    "reasoning": "explanation"
  },
  "identification": {
    "document_type": "exact type from mapping",
    "confidence": "high|medium|low",
    "reasoning": "why this type was selected"
  },
  "extraction": {
    "attribute_name": "extracted_value"
  },
  "filename": "uploaded_filename.pdf"
}
```

## Customizing Document Types

### Adding New Document Types

1. Edit `create_sample_data.py` and add new entries:
```python
data = {
    "document_type": [
        # ... existing types
        "New Document Type", "New Document Type", "New Document Type",
    ],
    "Attributes": [
        # ... existing attributes
        "Attribute 1", "Attribute 2", "Attribute 3",
    ]
}
```

2. Regenerate the Excel file:
```bash
python create_sample_data.py
```

3. Restart the API

### Document Type Best Practices

1. **Use Specific Names:** "Electricity Bill" instead of just "Bill"
2. **Include Compound Types:** "Income Tax Return - Individual" vs "Income Tax Return - Business"
3. **Avoid Ambiguity:** Make type names clearly distinguishable
4. **Be Consistent:** Use the same naming convention throughout

## Troubleshooting

### Issue: Wrong Document Type Detected

**Check:**
1. Review logs for `Raw model response` to see what the LLM originally returned
2. Check if document type is in the mapping (`Available types:` in warning)
3. Verify the document quality (quality_score should be > 5)
4. Ensure document type names in Excel match exactly (case-sensitive)

**Solutions:**
- Add more specific attributes to distinguish similar documents
- Improve document image quality
- Add disambiguation rules in the prompt if needed

### Issue: Attributes Not Extracted

**Check:**
1. Verify the attribute exists in the document
2. Check language (must be translatable to English)
3. Review document quality score

**Solutions:**
- Ensure text is clearly visible in the image
- Use higher resolution scans
- Verify attributes are listed in sample_data.xlsx for that document type

### Issue: JSON Parsing Errors

**Check:**
1. Review raw model response in logs
2. Check if response contains markdown code blocks

**Solutions:**
- The `safe_json_loads` function handles most edge cases
- If persistent, adjust temperature or add explicit "NO markdown" instruction

## Performance Optimization

### Current Configuration
```python
generation_config={
    "temperature": 0.1,      # Low randomness for consistency
    "top_p": 0.95,          # Nucleus sampling
    "top_k": 40,            # Top-k sampling
}
```

### Tuning Guidelines

- **Higher Accuracy:** Lower temperature (0.0 - 0.2)
- **More Creative:** Higher temperature (0.5 - 0.8)
- **Faster Response:** Keep using gemini-2.0-flash-exp
- **Better Quality:** Switch to gemini-2.5-pro (slower, more expensive)

## Security Considerations

1. **API Key:** Never commit `.env` file to version control
2. **File Upload:** Current implementation allows all file types - consider limiting to specific MIME types
3. **CORS:** Currently set to allow all origins (`*`) - restrict in production
4. **Rate Limiting:** Consider adding rate limiting for production use

## Cost Optimization

Using `gemini-2.0-flash-exp`:
- ~95% cheaper than Pro models
- Sufficient for most document processing tasks
- Faster response times

For high-value or complex documents, consider:
- Using Pro model for first-pass classification
- Using Flash for attribute extraction
- Hybrid approach based on document type

## Next Steps

1. **Add Unit Tests:** Test document type classification accuracy
2. **Add Batch Processing:** Process multiple documents at once
3. **Add Confidence Thresholds:** Flag low-confidence results for manual review
4. **Add Document Validation:** Verify extracted data format (dates, numbers, etc.)
5. **Add Audit Trail:** Log all processing for compliance

## Support

For issues or questions:
1. Check logs in console output
2. Verify API key is valid
3. Ensure all dependencies are installed
4. Review this documentation

## Version History

**v2.0** (Current)
- Fixed prompt structure
- Added case-insensitive matching
- Improved logging
- Better error handling
- Model switch to gemini-2.0-flash-exp

**v1.0** (Original)
- Basic document processing
- Malformed prompt issues
- Limited error handling
