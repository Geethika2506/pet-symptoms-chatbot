from typing import ClassVar

from pydantic import BaseModel, Field


class PetBodyPart(BaseModel):
    """Enum-like list of pet body parts we analyze."""
    PARTS: ClassVar[list[str]] = [
        "fur", "eyes", "ears", "skin", "nose", 
        "teeth", "mouth", "paws", "general"
    ]


class AnalyzePetHealthRequest(BaseModel):
    pet_id: int = Field(description="ID of the pet being analyzed")
    pet_name: str = Field(description="Name of the pet")
    pet_type: str = Field(description="Type: dog, cat, bird, rabbit, etc.")
    body_part: str = Field(description="Body part being analyzed: fur, eyes, ears, skin, nose, teeth, mouth, paws, general")
    image_base64: str = Field(description="Base64-encoded image of pet body part")
    user_notes: str | None = Field(default=None, description="Optional notes from owner about symptoms")


class PetHealthAssessment(BaseModel):
    recommendation: str = Field(description="Assessment: normal, monitor_at_home, book_vet_soon, see_vet_immediately")
    confidence: float = Field(description="Confidence score 0-1")
    findings: str = Field(description="What the AI observed")
    suggested_actions: list[str] = Field(description="Recommended next steps")
    warning_signs: list[str] = Field(description="Warning signs to watch for")


class AnalyzePetHealthResponse(BaseModel):
    pet_id: int
    pet_name: str
    body_part: str
    timestamp: str
    assessment: PetHealthAssessment
    token_usage: dict


class PetHealthHistory(BaseModel):
    pet_id: int
    pet_name: str
    pet_type: str
    owner_id: int
    analyses: list[dict] = Field(description="Array of past analyses")


class SetReminderRequest(BaseModel):
    pet_id: int
    reminder_type: str = Field(description="grooming, vaccination, medication, checkup, etc.")
    frequency: str = Field(description="one_time, daily, weekly, monthly")
    note: str | None = None


class ReminderResponse(BaseModel):
    reminder_id: int
    pet_id: int
    reminder_type: str
    next_reminder: str


class AnalyzeSymptomRequest(BaseModel):
    """Request to analyze pet health symptoms from text."""
    pet_id: int = Field(description="ID of the pet being analyzed")
    pet_name: str = Field(description="Name of the pet")
    pet_type: str = Field(description="Type: dog, cat, bird, rabbit, etc.")
    symptom_description: str = Field(description="Description of symptoms observed")
    onset_duration: str | None = Field(default=None, description="How long symptoms have been present (e.g., '2 days', 'a week')")
    severity: str = Field(default="moderate", description="Perceived severity: mild, moderate, severe")


class SymptomAssessment(BaseModel):
    """Assessment of symptoms from text description."""
    condition_category: str = Field(description="Identified condition: Skin Irritations, Digestive Issues, Parasites, Ear Infections, Mobility Problems, Unknown")
    condition_confidence: float = Field(description="Confidence score 0-1")
    recommendation: str = Field(description="Assessment: monitor_at_home, book_vet_soon, see_vet_immediately")
    key_observations: list[str] = Field(description="Key observations from symptom description")
    similar_cases: list[str] = Field(description="Similar cases from training data")
    suggested_actions: list[str] = Field(description="Recommended next steps")
    warning_signs: list[str] = Field(description="Warning signs to watch for")


class AnalyzeSymptomResponse(BaseModel):
    """Response with symptom analysis."""
    pet_id: int
    pet_name: str
    timestamp: str
    assessment: SymptomAssessment
    token_usage: dict
