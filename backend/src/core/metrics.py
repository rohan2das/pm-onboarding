# src/core/metrics.py
from typing import Dict, Any, List
from mapping import TABULAR_MAPPING

def compute_extraction_metrics(extracted_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Computes column-level metrics for extracted JSON data across all 12 target template sheets.
    Measures number of distinct schema columns filled per sheet and overall.
    """
    total_columns_all = 0
    filled_columns_all = 0
    sheet_details: List[Dict[str, Any]] = []

    for section_key, mapping in TABULAR_MAPPING.items():
        sheet_name = mapping["_sheet_name"]
        columns = mapping["columns"]
        sheet_total_columns = len(columns)
        
        # Get section data if present in extracted JSON
        section_data = extracted_data.get(section_key, {}) if isinstance(extracted_data, dict) else {}
        
        rows = []
        if isinstance(section_data, dict) and section_data:
            list_key = list(section_data.keys())[0] if section_data.keys() else None
            if list_key:
                rows = section_data.get(list_key, [])
                if not isinstance(rows, list):
                    rows = []
                    
        # Count how many columns have at least one non-null, non-empty value in any extracted row
        filled_columns_set = set()
        for row in rows:
            if isinstance(row, dict):
                for field_name in columns.keys():
                    val = row.get(field_name)
                    if val is not None and str(val).strip() != "" and str(val).lower() != "null":
                        filled_columns_set.add(field_name)
                        
        sheet_filled_columns = len(filled_columns_set)
        sheet_fill_percent = round((sheet_filled_columns / sheet_total_columns * 100), 1) if sheet_total_columns > 0 else 0.0
        
        total_columns_all += sheet_total_columns
        filled_columns_all += sheet_filled_columns
        
        sheet_details.append({
            "section_key": section_key,
            "sheet_name": sheet_name,
            "row_count": len(rows),
            "total_columns": sheet_total_columns,
            "filled_columns": sheet_filled_columns,
            "fill_percentage": sheet_fill_percent
        })

    overall_fill_rate = round((filled_columns_all / total_columns_all * 100), 1) if total_columns_all > 0 else 0.0
    
    # Calculate LLM confidence score based on column coverage of active sheets (sheets with extracted rows)
    active_sheets = [s for s in sheet_details if s["row_count"] > 0]
    if active_sheets:
        active_fill_rates = [s["fill_percentage"] for s in active_sheets]
        avg_active_rate = sum(active_fill_rates) / len(active_fill_rates)
        confidence_score = round(min(98.0, avg_active_rate * 0.96), 1)
    else:
        confidence_score = 0.0

    return {
        "total_columns": total_columns_all,
        "filled_columns": filled_columns_all,
        "overall_fill_rate": overall_fill_rate,
        "confidence_score": confidence_score,
        "active_sheets_count": len(active_sheets),
        "total_sheets_count": len(sheet_details),
        "sheet_details": sheet_details
    }
