# src/core/excel_writer.py
import openpyxl
from mapping import TABULAR_MAPPING

def append_to_template(extracted_data: dict, template_path: str, output_path: str):
    wb = openpyxl.load_workbook(template_path)

    for section_key, section_data in extracted_data.items():
        if section_key not in TABULAR_MAPPING:
            continue
            
        mapping = TABULAR_MAPPING[section_key]
        sheet_name = mapping["_sheet_name"]
        
        if sheet_name not in wb.sheetnames:
            continue
            
        ws = wb[sheet_name]
        current_row = mapping["_start_row"]
        columns_map = mapping["columns"]
        
        # Get the list of rows from the dictionary (e.g., roles_list)
        list_key = list(section_data.keys())[0] 
        rows_to_write = section_data.get(list_key, [])
        
        for idx, row_data in enumerate(rows_to_write, start=1):
            ws[f"A{current_row}"] = idx # Write Serial Number
            
            for field_name, col_letter in columns_map.items():
                value = row_data.get(field_name)
                if value is not None:
                    ws[f"{col_letter}{current_row}"] = value
                        
            current_row += 1

    wb.save(output_path)