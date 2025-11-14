"""
Script to create sample_data.xlsx with document type mappings
Run this script to generate the Excel file needed by main2.py
"""

import pandas as pd

# Define document types and their attributes
data = {
    "document_type": [
        "Aadhaar Card", "Aadhaar Card", "Aadhaar Card", "Aadhaar Card", "Aadhaar Card",
        "PAN Card", "PAN Card", "PAN Card", "PAN Card", "PAN Card",
        "Driving License", "Driving License", "Driving License", "Driving License", "Driving License",
        "Passport", "Passport", "Passport", "Passport", "Passport", "Passport",
        "Voter ID", "Voter ID", "Voter ID", "Voter ID",
        "Bank Statement", "Bank Statement", "Bank Statement", "Bank Statement", "Bank Statement",
        "Electricity Bill", "Electricity Bill", "Electricity Bill", "Electricity Bill", "Electricity Bill",
        "Property Tax Receipt", "Property Tax Receipt", "Property Tax Receipt", "Property Tax Receipt",
        "Ration Card", "Ration Card", "Ration Card", "Ration Card", "Ration Card",
        "Birth Certificate", "Birth Certificate", "Birth Certificate", "Birth Certificate", "Birth Certificate",
    ],
    "Attributes": [
        "Full Name", "Aadhaar Number", "Date of Birth", "Gender", "Address",
        "Full Name", "PAN Number", "Father's Name", "Date of Birth", "Signature",
        "Full Name", "License Number", "Date of Birth", "Date of Issue", "Date of Expiry",
        "Full Name", "Passport Number", "Date of Birth", "Date of Issue", "Date of Expiry", "Nationality",
        "Full Name", "Voter ID Number", "Date of Birth", "Address",
        "Account Holder Name", "Account Number", "Bank Name", "Statement Period", "Address",
        "Consumer Name", "Consumer Number", "Bill Date", "Amount Due", "Address",
        "Property Owner Name", "Property ID", "Assessment Year", "Amount Paid",
        "Head of Family", "Ration Card Number", "Address", "Number of Members", "Issue Date",
        "Child Name", "Date of Birth", "Place of Birth", "Father's Name", "Mother's Name",
    ]
}

# Create DataFrame
df = pd.DataFrame(data)

# Save to Excel
output_file = "sample_data.xlsx"
df.to_excel(output_file, sheet_name="Sheet1", index=False)

print(f"✅ Created {output_file} successfully!")
print(f"\nDocument types included:")
for doc_type in df["document_type"].unique():
    attrs = df[df["document_type"] == doc_type]["Attributes"].tolist()
    print(f"  - {doc_type}: {len(attrs)} attributes")
