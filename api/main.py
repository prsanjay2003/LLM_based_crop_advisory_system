"""
api/main.py
-----------
FastAPI backend entrypoint for AgriAdvisor Pro.

Provides:
- Health check.
- NDVI summary API using lat/lon (for accurate map + metrics).
- Advisor prediction stub (to be powered by LLMOrchestrator).
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

# Add project root to sys.path to allow imports from parent directory
sys.path.append(str(Path(__file__).resolve().parent.parent))

os.environ["TF_USE_LEGACY_KERAS"] = "1"  # Fix for Keras 3 compatibility with Transformers

import logging
from typing import Optional

from fastapi import FastAPI, File, Form, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from llm_orchestrator import FarmerContext, LLMOrchestrator


logger = logging.getLogger("agriadvisor.api")


class HealthResponse(BaseModel):
    status: str
    version: str


class NDVISummaryRequest(BaseModel):
    location: str
    lat: float
    lon: float


class NDVISummaryResponse(BaseModel):
    latest_ndvi: float
    trend: str
    risk: str
    grid: list[dict]


app = FastAPI(title="AgriAdvisor Pro API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {
        "message": "Welcome to AgriAdvisor Pro API",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(status="ok", version=app.version or "dev")


def _synthetic_ndvi(lat: float, lon: float) -> float:
    """Simple deterministic NDVI approximation for demo purposes."""
    base = 0.65
    jitter = ((hash(f"{lat:.2f}{lon:.2f}") % 15) - 7) / 100.0
    return max(0.2, min(0.9, base + jitter))


@app.get("/ndvi-summary", response_model=NDVISummaryResponse)
async def ndvi_summary(location: str, lat: float, lon: float) -> NDVISummaryResponse:
    """
    NDVI summary for given coordinates.

    In production, this would query NASA Harvest / ISRO Bhuvan.
    Here we generate a small NDVI grid around the point, but deterministic.
    """
    offsets = [(-0.05, -0.05), (0.0, 0.0), (0.04, 0.06), (-0.03, 0.03)]
    grid = []
    values = []
    for dlat, dlon in offsets:
        cell_lat = lat + dlat
        cell_lon = lon + dlon
        ndvi = _synthetic_ndvi(cell_lat, cell_lon)
        values.append(ndvi)
        grid.append({"lat": cell_lat, "lon": cell_lon, "ndvi": round(ndvi, 3)})

    latest = sum(values) / len(values)
    trend = "+0.04 (last 7 days)" if latest > 0.6 else "-0.03 (last 7 days)"
    risk = "low" if latest >= 0.6 else "medium"

    return NDVISummaryResponse(
        latest_ndvi=round(latest, 3),
        trend=trend,
        risk=risk,
        grid=grid,
    )


orchestrator: Optional[LLMOrchestrator] = None


def get_orchestrator() -> LLMOrchestrator:
    global orchestrator
    if orchestrator is None:
        orchestrator = LLMOrchestrator()
    return orchestrator


@app.post("/advisor/predict")
async def advisor_predict(
    crop_type: str = Form(...),
    location: str = Form(...),
    growth_stage: str = Form("Vegetative"),
    symptoms_or_image_description: str = Form(...),
    language: str = Form("en"),
    soil_ph: Optional[float] = Form(None),
    temperature_c: Optional[float] = Form(None),
    rainfall_mm: Optional[float] = Form(None),
    budget_per_acre_inr: Optional[float] = Form(5000.0),
    image: Optional[UploadFile] = File(None),
):
    """
    Simple advisor endpoint used by Streamlit photo advisor.
    """
    farmer = FarmerContext(
        crop_type=crop_type,
        growth_stage=growth_stage,
        soil_ph=soil_ph,
        temperature_c=temperature_c,
        rainfall_mm=rainfall_mm,
        location=location,
        symptoms_or_image_description=symptoms_or_image_description,
        language=language,
        budget_per_acre_inr=budget_per_acre_inr,
    )

    pest_image = None
    if image is not None:
        data = await image.read()
        pest_image = data  # vision_analyzer can later interpret this

    orch = get_orchestrator()
    advice = orch.generate_advice(farmer, pest_image=pest_image)
    return advice.model_dump()


from llm_orchestrator import GeospatialInput, GeospatialRiskResponse

@app.post("/geospatial/risk", response_model=GeospatialRiskResponse)
async def geospatial_risk(data: GeospatialInput):
    """
    Geospatial Risk Analysis (Module 1 / 3 Hybrid).
    """
    orch = get_orchestrator()
    return orch.generate_geospatial_risk(data)


from llm_orchestrator import VoiceAssistantInput, VoiceAssistantResponse

@app.post("/assistant/voice", response_model=VoiceAssistantResponse)
async def voice_assistant(data: VoiceAssistantInput):
    """
    Voice Assistant Endpoint (Human-like Speech).
    """
    orch = get_orchestrator()
    return orch.generate_voice_response(data)


@app.post("/system/ingest")
async def ingest_knowledge_base():
    """
    Trigger RAG Ingestion (Rebuild Index from data/knowledge_base).
    """
    orch = get_orchestrator()
    # Rebuild index to include new files
    orch.rag_engine.ingest_directory(rebuild=True)
    return {"status": "Ingestion Complete", "message": "Knowledge Base Updated."}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("api.main:app", host="0.0.0.0", port=8000, reload=True)

