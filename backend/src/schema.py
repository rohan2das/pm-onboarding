# src/schema.py
from pydantic import BaseModel, Field
from typing import Optional, List

# ---------------------------------------------------------
# 1. Roles_Responsibility
# ---------------------------------------------------------
class RoleRow(BaseModel):
    role_name: Optional[str] = Field(default=None, description="The job title or role")
    company_or_client: Optional[str] = Field(default=None, description="Company or Client")
    committed_nos: Optional[int] = Field(default=None, description="Committed number of resources")
    actual_nos: Optional[int] = Field(default=None, description="Actual number of resources (often left blank during onboarding)")
    responsibilities: Optional[str] = Field(default=None, description="Description of the role's responsibilities")

class RolesSheet(BaseModel):
    roles_list: List[RoleRow] = Field(default_factory=list, description="List of all project roles mentioned")


# ---------------------------------------------------------
# 2. Infrastructure
# ---------------------------------------------------------
class InfrastructureRow(BaseModel):
    item_category: Optional[str] = Field(default=None, description="Hardware, Software, Licenses, etc.")
    description: Optional[str] = Field(default=None, description="Specific item description")
    quantity: Optional[int] = Field(default=None, description="Number of items required")
    start_date: Optional[str] = Field(default=None, description="Required start date (YYYY-MM-DD)")
    end_date: Optional[str] = Field(default=None, description="Retirement end date (YYYY-MM-DD)")

class InfrastructureSheet(BaseModel):
    infrastructure_list: List[InfrastructureRow] = Field(default_factory=list, description="Infrastructure requirements")


# ---------------------------------------------------------
# 3. Communication
# ---------------------------------------------------------
class CommunicationRow(BaseModel):
    contractual_requirement: Optional[str] = Field(default=None, description="Type of meeting, report, or sync (e.g., Weekly Status Report)")
    responsible: Optional[str] = Field(default=None, description="Role or person responsible for the communication")
    timing_or_frequency: Optional[str] = Field(default=None, description="e.g., Weekly, Monthly, Ad-hoc")
    distribution: Optional[str] = Field(default=None, description="Who receives this communication")
    internal_external: Optional[str] = Field(default=None, description="Is this Internal or External communication?")

class CommunicationSheet(BaseModel):
    communication_list: List[CommunicationRow] = Field(default_factory=list, description="Communication matrix and cadence")


# ---------------------------------------------------------
# 4. Stake_Holder
# ---------------------------------------------------------
class StakeholderRow(BaseModel):
    department: Optional[str] = Field(default=None, description="Department of the stakeholder")
    stakeholder_name: Optional[str] = Field(default=None, description="Name of the stakeholder")
    responsibility: Optional[str] = Field(default=None, description="Role in the project (e.g., Sponsor, Approver)")
    email_id: Optional[str] = Field(default=None, description="Stakeholder Email")
    contact_no: Optional[str] = Field(default=None, description="Stakeholder Phone Number")
    dependency: Optional[str] = Field(default=None, description="Project dependencies tied to this stakeholder")
    escalation_path_1: Optional[str] = Field(default=None, description="First level escalation contact")
    escalation_path_2: Optional[str] = Field(default=None, description="Second level escalation contact")
    escalation_path_3: Optional[str] = Field(default=None, description="Third level escalation contact")
    sla_details: Optional[str] = Field(default=None, description="Specific SLAs related to stakeholder approvals")

class StakeholderSheet(BaseModel):
    stakeholder_list: List[StakeholderRow] = Field(default_factory=list, description="List of key stakeholders")


# ---------------------------------------------------------
# 5. Assumption_Constraint
# ---------------------------------------------------------
class AssumptionConstraintRow(BaseModel):
    type: Optional[str] = Field(default=None, description="'Assumption' or 'Constraint'")
    relates_to: Optional[str] = Field(default=None, description="Category or project phase this relates to")
    assumption: Optional[str] = Field(default=None, description="The assumption itself")
    description: Optional[str] = Field(default=None, description="Detail of the assumption or constraint")
    status: Optional[str] = Field(default=None, description="Current status (e.g., Open, Closed)")
    status_date: Optional[str] = Field(default=None, description="Date of status update")
    status_comments: Optional[str] = Field(default=None, description="Additional context")

class AssumptionConstraintSheet(BaseModel):
    assumption_constraint_list: List[AssumptionConstraintRow] = Field(default_factory=list, description="Project assumptions and constraints")


# ---------------------------------------------------------
# 6. Training
# ---------------------------------------------------------
class TrainingRow(BaseModel):
    resource_name: Optional[str] = Field(default=None, description="Who requires training")
    training_details: Optional[str] = Field(default=None, description="Name or description of training")
    planned_completion_date: Optional[str] = Field(default=None, description="Expected date of completion")
    actual_completion_date: Optional[str] = Field(default=None, description="Actual date of completion")
    remarks: Optional[str] = Field(default=None, description="Notes regarding training")

class TrainingSheet(BaseModel):
    training_list: List[TrainingRow] = Field(default_factory=list, description="Training requirements for project team")


# ---------------------------------------------------------
# 7. Configuration
# ---------------------------------------------------------
class ConfigurationRow(BaseModel):
    work_product: Optional[str] = Field(default=None, description="Item under configuration management")
    timing_or_criteria: Optional[str] = Field(default=None, description="When baselining occurs")
    naming_convention: Optional[str] = Field(default=None, description="File naming rules")
    type_of_control: Optional[str] = Field(default=None, description="Version control mechanism")
    access_rights: Optional[str] = Field(default=None, description="Who has read/write access")
    baseline_library: Optional[str] = Field(default=None, description="Tool or location where baselines are stored")
    information_classification: Optional[str] = Field(default=None, description="e.g., Confidential, Public, Internal")

class ConfigurationSheet(BaseModel):
    configuration_list: List[ConfigurationRow] = Field(default_factory=list, description="Configuration management plan")


# ---------------------------------------------------------
# 8. Quality
# ---------------------------------------------------------
class QualityRow(BaseModel):
    activity_or_work_product: Optional[str] = Field(default=None, description="Item being checked for quality")
    verification_or_validation: Optional[str] = Field(default=None, description="'Verification' or 'Validation'")
    methods: Optional[str] = Field(default=None, description="How quality is checked (e.g., Peer Review, Testing)")
    entry_criteria: Optional[str] = Field(default=None, description="Prerequisites to start quality check")
    exit_criteria: Optional[str] = Field(default=None, description="Conditions for successful quality check")
    responsibility: Optional[str] = Field(default=None, description="Role performing the check")
    approval_authority: Optional[str] = Field(default=None, description="Role approving the results")
    acceptance_criteria: Optional[str] = Field(default=None, description="Final sign-off requirements")

class QualitySheet(BaseModel):
    quality_list: List[QualityRow] = Field(default_factory=list, description="Quality assurance and control plan")


# ---------------------------------------------------------
# 9. Tool
# ---------------------------------------------------------
class ToolRow(BaseModel):
    category: Optional[str] = Field(default=None, description="Tool category (e.g., Development, Testing, Management)")
    activity: Optional[str] = Field(default=None, description="What the tool is used for")
    tool_name: Optional[str] = Field(default=None, description="Name of the software or tool")

class ToolSheet(BaseModel):
    tool_list: List[ToolRow] = Field(default_factory=list, description="Software tools required for the project")


# ---------------------------------------------------------
# 10. Objectives
# ---------------------------------------------------------
class ObjectiveRow(BaseModel):
    sla_metrics_name: Optional[str] = Field(default=None, description="Name of the SLA or Metric")
    management_or_client_sla: Optional[str] = Field(default=None, description="Is this an internal Management SLA or a Client SLA?")
    lower_limit: Optional[str] = Field(default=None, description="Minimum acceptable threshold")
    target: Optional[str] = Field(default=None, description="Target value for SLA")
    upper_limit: Optional[str] = Field(default=None, description="Maximum acceptable threshold")
    quantitatively_managed: Optional[str] = Field(default=None, description="'Y' or 'N'")
    penalty: Optional[str] = Field(default=None, description="Financial or contractual penalty for missing SLA")
    rewards: Optional[str] = Field(default=None, description="Incentives for beating SLA")
    analysis_method: Optional[str] = Field(default=None, description="How the metric is measured")
    analysis_frequency: Optional[str] = Field(default=None, description="How often the metric is measured")

class ObjectiveSheet(BaseModel):
    objective_list: List[ObjectiveRow] = Field(default_factory=list, description="Project objectives, metrics, and SLAs")


# ---------------------------------------------------------
# 11. Backup
# ---------------------------------------------------------
class BackupRow(BaseModel):
    description: Optional[str] = Field(default=None, description="What data is being backed up")
    frequency: Optional[str] = Field(default=None, description="How often backups occur (e.g., Daily, Weekly)")
    location: Optional[str] = Field(default=None, description="Where backups are stored (e.g., AWS S3, On-Prem)")
    media: Optional[str] = Field(default=None, description="Type of backup media")
    backup_format: Optional[str] = Field(default=None, description="Format of backup files")
    no_of_copies: Optional[str] = Field(default=None, description="Number of retained copies")
    remarks: Optional[str] = Field(default=None, description="Additional notes on backups")
    responsible: Optional[str] = Field(default=None, description="Role responsible for backups")

class BackupSheet(BaseModel):
    backup_list: List[BackupRow] = Field(default_factory=list, description="Data backup and recovery plan")


# ---------------------------------------------------------
# 12. Deliverable_Milestone
# ---------------------------------------------------------
class MilestoneRow(BaseModel):
    milestone_name: Optional[str] = Field(default=None, description="Name of the deliverable or milestone")
    contractual_requirement: Optional[str] = Field(default=None, description="Description if contractually bound")
    planned_completion_date: Optional[str] = Field(default=None, description="Target date (YYYY-MM-DD)")
    actual_completion_date: Optional[str] = Field(default=None, description="Actual date (usually blank at start)")
    status: Optional[str] = Field(default=None, description="Usually 'Not Started'")

class MilestoneSheet(BaseModel):
    milestone_list: List[MilestoneRow] = Field(default_factory=list, description="Project timeline, deliverables and milestones")


# ---------------------------------------------------------
# THE MASTER SCHEMA
# ---------------------------------------------------------
class MasterExcelTemplate(BaseModel):
    sheet_roles: RolesSheet
    sheet_infrastructure: InfrastructureSheet
    sheet_communication: CommunicationSheet
    sheet_stake_holder: StakeholderSheet
    sheet_assumption_constraint: AssumptionConstraintSheet
    sheet_training: TrainingSheet
    sheet_configuration: ConfigurationSheet
    sheet_quality: QualitySheet
    sheet_tool: ToolSheet
    sheet_objectives: ObjectiveSheet
    sheet_backup: BackupSheet
    sheet_deliverable_milestone: MilestoneSheet