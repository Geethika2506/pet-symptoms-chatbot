from app.services.pet_health_analyzer import PetHealthAnalyzerService
from app.services.symptom_analyzer import SymptomAnalyzerService


def get_pet_health_analyzer() -> PetHealthAnalyzerService:
    """Dependency for pet health analyzer service."""
    return PetHealthAnalyzerService()


def get_symptom_analyzer() -> SymptomAnalyzerService:
    """Dependency for symptom analyzer service."""
    return SymptomAnalyzerService()
