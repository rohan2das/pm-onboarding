# src/main.py
import os
from core.document_parser import parse_document
from core.llm_engine import extract_project_data
from core.excel_writer import append_to_template

def main():
    # 1. Define paths
    input_file = "data/input_docs/sample_sow.pdf" # Change to your test file
    template_file = "data/templates/onbpardingTemplate.xlsx"
    output_file = "output/prefilled_templates/project_abc_onboarding.xlsx"
    
    print(f"Parsing document: {input_file}...")
    document_text = parse_document(input_file)
    
    print("Extracting data via Gemini API...")
    extracted_json = extract_project_data(document_text)
    
    print("Writing data to Excel template...")
    append_to_template(extracted_json, template_file, output_file)
    
    print(f"Success! Prefilled template saved to: {output_file}")

if __name__ == "__main__":
    main()