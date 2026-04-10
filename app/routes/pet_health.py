from datetime import datetime

from fastapi import APIRouter, Depends, UploadFile

from app.core.dependencies import get_pet_health_analyzer, get_symptom_analyzer
from app.core.security import JwtPayload, get_current_user
from app.data.models.pet_health import (
    AnalyzePetHealthRequest,
    AnalyzePetHealthResponse,
    AnalyzeSymptomRequest,
    AnalyzeSymptomResponse,
    PetHealthAssessment,
)
from app.services.pet_health_analyzer import PetHealthAnalyzerService
from app.services.symptom_analyzer import SymptomAnalyzerService

router = APIRouter(tags=["Pet Health"])


@router.post("/health/analyze", response_model=AnalyzePetHealthResponse)
async def analyze_pet_health(
    body: AnalyzePetHealthRequest,
    _user: JwtPayload = Depends(get_current_user),
    service: PetHealthAnalyzerService = Depends(get_pet_health_analyzer),
) -> AnalyzePetHealthResponse:
    """
    Analyze pet's health from image of body part.
    
    Accepts: pet_id, pet_name, pet_type, body_part, image_base64, user_notes
    Returns: AI assessment with recommendation (normal, monitor_at_home, book_vet_soon, see_vet_immediately)
    """
    assessment, token_usage = await service.analyze(
        image_base64=body.image_base64,
        pet_type=body.pet_type,
        body_part=body.body_part,
        owner_notes=body.user_notes,
    )

    return AnalyzePetHealthResponse(
        pet_id=body.pet_id,
        pet_name=body.pet_name,
        body_part=body.body_part,
        timestamp=datetime.utcnow().isoformat(),
        assessment=assessment,
        token_usage=token_usage,
    )


@router.post("/symptoms/analyze", response_model=AnalyzeSymptomResponse)
async def analyze_pet_symptoms(
    body: AnalyzeSymptomRequest,
    _user: JwtPayload = Depends(get_current_user),
    service: SymptomAnalyzerService = Depends(get_symptom_analyzer),
) -> AnalyzeSymptomResponse:
    """
    Analyze pet's health from symptom description (text-based).
    
    Uses the Hugging Face pet health symptoms dataset to provide context.
    Accepts: pet_id, pet_name, pet_type, symptom_description, severity, onset_duration
    Returns: AI assessment with recommended condition category and urgency level
    """
    assessment, token_usage = await service.analyze_symptoms(
        pet_type=body.pet_type,
        symptom_description=body.symptom_description,
        severity=body.severity,
        onset_duration=body.onset_duration,
    )

    return AnalyzeSymptomResponse(
        pet_id=body.pet_id,
        pet_name=body.pet_name,
        timestamp=datetime.utcnow().isoformat(),
        assessment=assessment,
        token_usage=token_usage,
    )
