from fastapi import APIRouter

router = APIRouter(tags=["Health"])


@router.get("/health", include_in_schema=False)
async def health_check():
    """Health check endpoint."""
    return {"status": "ok", "service": "petcare-ai-core"}
