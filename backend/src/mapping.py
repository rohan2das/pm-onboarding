# src/mapping.py

"""
Configuration mapping Pydantic tabular lists to Excel columns.
Matches all 12 target data sheets in 'onbpardingTemplate.xlsx'.
Note: Column A is reserved for automatically generated Serial Numbers.
"""

TABULAR_MAPPING = {
    "sheet_roles": {
        "_sheet_name": "Roles_Responsibility",
        "_start_row": 2,
        "columns": {
            "role_name": "B",
            "company_or_client": "C",
            "committed_nos": "D",
            "actual_nos": "E",
            "responsibilities": "F"
        }
    },
    "sheet_infrastructure": {
        "_sheet_name": "Infrastructure",
        "_start_row": 2,
        "columns": {
            "item_category": "B",
            "description": "C",
            "quantity": "D",
            "start_date": "E",
            "end_date": "F"
        }
    },
    "sheet_communication": {
        "_sheet_name": "Communication",
        "_start_row": 2,
        "columns": {
            "contractual_requirement": "B",
            "responsible": "C",
            "timing_or_frequency": "D",
            "distribution": "E",
            "internal_external": "F"
        }
    },
    "sheet_stake_holder": {
        "_sheet_name": "Stake_Holder",
        "_start_row": 2,
        "columns": {
            "department": "B",
            "stakeholder_name": "C",
            "responsibility": "D",
            "email_id": "E",
            "contact_no": "F",
            "dependency": "G",
            "escalation_path_1": "H",
            "escalation_path_2": "I",
            "escalation_path_3": "J",
            "sla_details": "K"
        }
    },
    "sheet_assumption_constraint": {
        "_sheet_name": "Assumption_Constraint",
        "_start_row": 2,
        "columns": {
            "type": "B",
            "relates_to": "C",
            "assumption": "D",
            "description": "E",
            "status": "F",
            "status_date": "G",
            "status_comments": "H"
        }
    },
    "sheet_training": {
        "_sheet_name": "Training",
        "_start_row": 2,
        "columns": {
            "resource_name": "B",
            "training_details": "C",
            "planned_completion_date": "D",
            "actual_completion_date": "E",
            "remarks": "F"
        }
    },
    "sheet_configuration": {
        "_sheet_name": "Configuration",
        "_start_row": 2,
        "columns": {
            "work_product": "B",
            "timing_or_criteria": "C",
            "naming_convention": "D",
            "type_of_control": "E",
            "access_rights": "F",
            "baseline_library": "G",
            "information_classification": "H"
        }
    },
    "sheet_quality": {
        "_sheet_name": "Quality",
        "_start_row": 2,
        "columns": {
            "activity_or_work_product": "B",
            "verification_or_validation": "C",
            "methods": "D",
            "entry_criteria": "E",
            "exit_criteria": "F",
            "responsibility": "G",
            "approval_authority": "H",
            "acceptance_criteria": "I"
        }
    },
    "sheet_tool": {
        "_sheet_name": "Tool",
        "_start_row": 2,
        "columns": {
            "category": "B",
            "activity": "C",
            "tool_name": "D"
        }
    },
    "sheet_objectives": {
        "_sheet_name": "Objectives",
        "_start_row": 2,
        "columns": {
            "sla_metrics_name": "B",
            "management_or_client_sla": "C",
            "lower_limit": "D",
            "target": "E",
            "upper_limit": "F",
            "quantitatively_managed": "G",
            "penalty": "H",
            "rewards": "I",
            "analysis_method": "J",
            "analysis_frequency": "K"
        }
    },
    "sheet_backup": {
        "_sheet_name": "Backup",
        "_start_row": 2,
        "columns": {
            "description": "B",
            "frequency": "C",
            "location": "D",
            "media": "E",
            "backup_format": "F",
            "no_of_copies": "G",
            "remarks": "H",
            "responsible": "I"
        }
    },
    "sheet_deliverable_milestone": {
        "_sheet_name": "Deliverable_Milestone",
        "_start_row": 2,
        "columns": {
            "milestone_name": "B",
            "contractual_requirement": "C",
            "planned_completion_date": "D",
            "actual_completion_date": "E",
            "status": "F"
        }
    }
}