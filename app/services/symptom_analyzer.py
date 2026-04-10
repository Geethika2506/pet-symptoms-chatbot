"""
Analyzes pet health symptoms from text descriptions using LLM.
"""

import logging
from datetime import datetime

from langchain_core.messages import HumanMessage, SystemMessage

from app.core.exceptions import LLMError
from app.data.models.llm.pet_analysis import SymptomAssessmentResult
from app.data.models.pet_health import SymptomAssessment
from app.prompts.pet_health import format_symptom_assessment_prompt
from app.services.llm import gpt4_text
from app.utils.dataset_loader import (
    get_all_conditions,
    get_sample_by_condition,
    search_symptoms,
)

logger = logging.getLogger(__name__)


class SymptomAnalyzerService:
    """Analyzes pet health symptoms from text descriptions."""

    async def analyze_symptoms(
        self,
        pet_type: str,
        symptom_description: str,
        severity: str = "moderate",
        onset_duration: str | None = None,
    ) -> tuple[SymptomAssessment, dict]:
        """
        Analyze pet health symptoms from text description.
        
        Args:
            pet_type: Type of pet (dog, cat, bird, etc.)
            symptom_description: Description of symptoms
            severity: Perceived severity (mild, moderate, severe)
            onset_duration: How long symptoms have been present
        
        Returns:
            Tuple of (SymptomAssessment, token_usage)
        """
        try:
            # Step 1: Find similar cases from the dataset
            similar_cases = self._find_similar_cases(symptom_description)
            
            # Step 2: Use LLM to analyze and classify symptoms
            assessment, usage = await self._assess_symptoms_with_llm(
                pet_type=pet_type,
                symptom_description=symptom_description,
                severity=severity,
                onset_duration=onset_duration,
                similar_cases=similar_cases,
            )
            
            return assessment, usage.details if hasattr(usage, 'details') else usage
            
        except LLMError:
            raise
        except Exception as e:
            logger.error(f"Symptom analysis failed: {e}")
            raise LLMError(f"Symptom analysis failed: {e}") from e

    def _find_similar_cases(self, symptom_description: str, limit: int = 3) -> list[str]:
        """
        Find similar symptom cases from the dataset.
        
        Args:
            symptom_description: User's symptom description
            limit: Number of similar cases to retrieve
        
        Returns:
            List of similar case descriptions
        """
        try:
            # Extract key terms from symptom description
            common_terms = [
                "scratch", "itc", "itch", "vomit", "diarrhea", "lethargy",
                "limping", "lameness", "ear", "infection", "allergy",
                "skin", "rash", "scab", "hair loss", "mange", "flea",
                "tick", "cough", "sneeze", "discharge", "weight"
            ]
            
            # Search for relevant terms
            all_results = []
            for term in common_terms:
                if term in symptom_description.lower():
                    results = search_symptoms(term, limit=2)
                    all_results.extend(results)
            
            # Deduplicate and format results
            seen = set()
            similar_cases = []
            for result in all_results:
                text = result["text"]
                if text not in seen:
                    similar_cases.append(text)
                    seen.add(text)
                if len(similar_cases) >= limit:
                    break
            
            return similar_cases
            
        except Exception as e:
            logger.warning(f"Failed to find similar cases: {e}")
            return []

    async def _assess_symptoms_with_llm(
        self,
        pet_type: str,
        symptom_description: str,
        severity: str,
        onset_duration: str | None,
        similar_cases: list[str],
    ) -> tuple[SymptomAssessment, object]:
        """Use LLM to assess symptoms and provide recommendations."""
        
        # Get available conditions from dataset
        conditions = get_all_conditions()
        
        prompt = format_symptom_assessment_prompt(
            pet_type=pet_type,
            symptom_description=symptom_description,
            severity=severity,
            onset_duration=onset_duration,
            similar_cases=similar_cases,
            available_conditions=conditions,
        )
        
        messages = [
            SystemMessage(content=prompt),
            HumanMessage(content="Please analyze these symptoms and provide a structured assessment."),
        ]
        
        # Call LLM with structured output
        result, usage = await gpt4_text(messages, SymptomAssessmentResult)
        
        return SymptomAssessment(
            condition_category=result.condition_category,
            condition_confidence=result.condition_confidence,
            recommendation=result.recommendation,
            key_observations=result.key_observations,
            similar_cases=similar_cases[:3],
            suggested_actions=result.suggested_actions,
            warning_signs=result.warning_signs,
        ), usage
