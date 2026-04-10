from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI

from app.routes import pet_router

app = FastAPI(
    title="Pet Care AI Core",
    description="AI-powered pet health analysis platform",
    version="0.1.0",
)

app.include_router(pet_router)


@app.get("/", include_in_schema=False)
async def root():
    return {
        "name": "petcare-ai-core",
        "status": "ok",
        "version": app.version,
        "docs": "/docs",
    }
