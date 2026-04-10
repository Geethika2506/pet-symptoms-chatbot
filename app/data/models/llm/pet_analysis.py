from pydantic import BaseModel, Field


class PetImageAnalysisExtraction(BaseModel):
    """What the vision model extracts from pet image."""
    body_condition: str = Field(description="Overall physical condition")
    visible_issues: list[str] = Field(description="Issues visible in image")
    is_valid: bool = Field(
        default=True,
        description="False if image doesn't show a pet or is unclear"
    )


class HealthAssessmentResult(BaseModel):
    """AI assessment of pet health from image."""
    recommendation: str = Field(
        description="normal, monitor_at_home, book_vet_soon, see_vet_immediately"
    )
    confidence: float = Field(description="0.0 to 1.0")
    detailed_findings: str = Field(description="What was observed")
    possible_conditions: list[str] = Field(description="Possible conditions")
    suggested_actions: list[str] = Field(description="Recommended actions")
    warning_signs: list[str] = Field(description="Signs to watch for")
    is_urgent: bool = Field(description="Whether needs immediate vet visit")


class SymptomAssessmentResult(BaseModel):
    """AI assessment of pet health from text symptoms."""
    condition_category: str = Field(
        description="Identified condition category from dataset (Skin Irritations, Digestive Issues, Parasites, Ear Infections, Mobility Problems, or Unknown)"
    )
    condition_confidence: float = Field(
        description="Confidence in condition classification (0.0 to 1.0)"
    )
    recommendation: str = Field(
        description="normal, monitor_at_home, book_vet_soon, see_vet_immediately"
    )
    key_observations: list[str] = Field(
        description="Key symptoms identified from the description"
    )
    suggested_actions: list[str] = Field(
        description="Specific steps the owner should take"
    )
    warning_signs: list[str] = Field(
        description="Critical symptoms to watch for"
    )
