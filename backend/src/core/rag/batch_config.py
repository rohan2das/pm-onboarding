# src/core/rag/batch_config.py
"""
Defines the 5 extraction batches that group the 12 PM template sheets
by semantic similarity. Each batch contains:
  - batch_id: Unique numeric ID (1-5)
  - batch_name: Human-readable label for UI display
  - sheet_keys: Keys matching MasterExcelTemplate field names
  - sheet_names: Excel sheet names (for frontend display)
  - retrieval_queries: Semantic keywords used to retrieve relevant chunks from the vector store
  - schema_fields: Mapping of sheet_key -> (SheetModel, RowModel) for building batch-specific Pydantic schemas
"""
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from schema import (
    RolesSheet, RoleRow,
    InfrastructureSheet, InfrastructureRow,
    CommunicationSheet, CommunicationRow,
    StakeholderSheet, StakeholderRow,
    AssumptionConstraintSheet, AssumptionConstraintRow,
    TrainingSheet, TrainingRow,
    ConfigurationSheet, ConfigurationRow,
    QualitySheet, QualityRow,
    ToolSheet, ToolRow,
    ObjectiveSheet, ObjectiveRow,
    BackupSheet, BackupRow,
    MilestoneSheet, MilestoneRow,
)

from pydantic import BaseModel, Field
from typing import List


# --- Batch-specific Pydantic models (subsets of MasterExcelTemplate) ---

class Batch1Schema(BaseModel):
    """People & Governance — Roles + Stakeholders"""
    sheet_roles: RolesSheet = Field(default_factory=RolesSheet)
    sheet_stake_holder: StakeholderSheet = Field(default_factory=StakeholderSheet)


class Batch2Schema(BaseModel):
    """Tech & Infrastructure — Infrastructure + Tools + Backup"""
    sheet_infrastructure: InfrastructureSheet = Field(default_factory=InfrastructureSheet)
    sheet_tool: ToolSheet = Field(default_factory=ToolSheet)
    sheet_backup: BackupSheet = Field(default_factory=BackupSheet)


class Batch3Schema(BaseModel):
    """Communications & People Dev — Communication + Training"""
    sheet_communication: CommunicationSheet = Field(default_factory=CommunicationSheet)
    sheet_training: TrainingSheet = Field(default_factory=TrainingSheet)


class Batch4Schema(BaseModel):
    """Process & Quality — Quality + Configuration + Objectives"""
    sheet_quality: QualitySheet = Field(default_factory=QualitySheet)
    sheet_configuration: ConfigurationSheet = Field(default_factory=ConfigurationSheet)
    sheet_objectives: ObjectiveSheet = Field(default_factory=ObjectiveSheet)


class Batch5Schema(BaseModel):
    """Planning & Constraints — Assumptions/Constraints + Milestones"""
    sheet_assumption_constraint: AssumptionConstraintSheet = Field(default_factory=AssumptionConstraintSheet)
    sheet_deliverable_milestone: MilestoneSheet = Field(default_factory=MilestoneSheet)


# --- Batch definitions ---

EXTRACTION_BATCHES = [
    {
        "batch_id": 1,
        "batch_name": "People & Governance",
        "sheet_keys": ["sheet_roles", "sheet_stake_holder"],
        "sheet_names": ["Roles_Responsibility", "Stake_Holder"],
        "retrieval_queries": (
            "project roles team members responsibilities staffing "
            "stakeholders contacts escalation governance sponsor "
            "department email phone SLA approver"
        ),
        "schema_class": Batch1Schema,
    },
    {
        "batch_id": 2,
        "batch_name": "Tech & Infrastructure",
        "sheet_keys": ["sheet_infrastructure", "sheet_tool", "sheet_backup"],
        "sheet_names": ["Infrastructure", "Tool", "Backup"],
        "retrieval_queries": (
            "hardware software infrastructure licenses tools "
            "development testing management backup recovery "
            "server database environment technology platform"
        ),
        "schema_class": Batch2Schema,
    },
    {
        "batch_id": 3,
        "batch_name": "Communications & People Dev",
        "sheet_keys": ["sheet_communication", "sheet_training"],
        "sheet_names": ["Communication", "Training"],
        "retrieval_queries": (
            "communication meetings reports status review "
            "weekly monthly frequency distribution "
            "training resource skills knowledge transfer onboarding"
        ),
        "schema_class": Batch3Schema,
    },
    {
        "batch_id": 4,
        "batch_name": "Process & Quality",
        "sheet_keys": ["sheet_quality", "sheet_configuration", "sheet_objectives"],
        "sheet_names": ["Quality", "Configuration", "Objectives"],
        "retrieval_queries": (
            "quality assurance verification validation review testing "
            "configuration management version control baseline naming "
            "SLA metrics objectives KPI target threshold penalty "
            "performance measurement analysis quantitative"
        ),
        "schema_class": Batch4Schema,
    },
    {
        "batch_id": 5,
        "batch_name": "Planning & Constraints",
        "sheet_keys": ["sheet_assumption_constraint", "sheet_deliverable_milestone"],
        "sheet_names": ["Assumption_Constraint", "Deliverable_Milestone"],
        "retrieval_queries": (
            "assumptions constraints limitations dependencies risks "
            "milestones deliverables timeline schedule deadline "
            "planned completion date phase go-live"
        ),
        "schema_class": Batch5Schema,
    },
]
