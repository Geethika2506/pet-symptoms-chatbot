import json
import logging

from langchain_core.messages import HumanMessage, SystemMessage

from app.core.exceptions import LLMError
from app.data.models.llm.pet_analysis import (
    HealthAssessmentResult,
    PetImageAnalysisExtraction,
)
from app.data.models.pet_health import PetHealthAssessment
from app.prompts.pet_health import (
    EXTRACT_PET_IMAGE_PROMPT,
    format_assessment_prompt,
)
from app.services.llm import gpt4_text, gpt4_vision

logger = logging.getLogger(__name__)


class PetHealthAnalyzerService:
    """Analyzes pet health from images using AI vision."""

    async def analyze(
        self,
        image_base64: str,
        pet_type: str,
        body_part: str,
        owner_notes: str | None = None,
    ) -> tuple[PetHealthAssessment, dict]:
        """
        Analyze pet health from image.
        
        Returns: (assessment, token_usage)
        """
        try:
            # Step 1: Extract visible issues from image
            extraction, extraction_usage = await self._extract_from_image(image_base64)

            if not extraction.is_valid:
                raise LLMError("Image does not show a clear pet or body part")

            # Step 2: Assess health based on findings
            assessment, assessment_usage = await self._assess_health(
                pet_type=pet_type,
                body_part=body_part,
                findings=extraction.body_condition + "\n" + ", ".join(extraction.visible_issues),
                owner_notes=owner_notes,
            )

            # Merge token usage
            total_usage = {
                "extraction": extraction_usage.details,
                "assessment": assessment_usage.details,
                "total_tokens": extraction_usage.total_tokens + assessment_usage.total_tokens,
            }

            return assessment, total_usage

        except LLMError:
            raise
        except Exception as e:
            logger.error(f"Pet health analysis failed: {e}")
            raise LLMError(f"Analysis failed: {e}") from e

    async def _extract_from_image(
        self, image_base64: str
    ) -> tuple[PetImageAnalysisExtraction, object]:
        """Extract visible condition from pet image using vision model."""
        messages = [
            HumanMessage(
                content=[
                    {"type": "text", "text": EXTRACT_PET_IMAGE_PROMPT},
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/jpeg;base64,{image_base64}"},
                    },
                ]
            ),
        ]

        return await gpt4_vision(messages, PetImageAnalysisExtraction)

    async def _assess_health(
        self,
        pet_type: str,
        body_part: str,
        findings: str,
        owner_notes: str | None,
    ) -> tuple[PetHealthAssessment, object]:
        """Assess health based on extracted findings."""
        prompt = format_assessment_prompt(pet_type, body_part, owner_notes, findings)

        messages = [
            SystemMessage(content=prompt),
            HumanMessage(content=f"Please evaluate this pet's health based on the findings above."),
        ]

        result, usage = await gpt4_text(messages, HealthAssessmentResult)

        return PetHealthAssessment(
            recommendation=result.recommendation,
            confidence=result.confidence,
            findings=result.detailed_findings,
            suggested_actions=result.suggested_actions,
            warning_signs=result.warning_signs,
        ), usage
