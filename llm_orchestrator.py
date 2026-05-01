"""
llm_orchestrator.py
--------------------
Central orchestration layer for the 'AI Agri-Bot' Precision Crop Advisory System.

Optimized for:
- Async Parallel Execution (gather)
- Memory-Efficient Vision Model Management
- Robust Fallbacks and Structured JSON Validation
"""

from __future__ import annotations

import json
import logging
import os
import time
import asyncio
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Union

from pydantic import BaseModel, Field, ValidationError, field_validator
from rag_engine import RagEngine, RagConfig

logger = logging.getLogger("agriadvisor.llm_orchestrator")

# ---------------------------------------------------------------------------
# Pydantic models (7-Module Output Schema)
# ---------------------------------------------------------------------------

class FarmOverviewModule(BaseModel):
    crop_health: str = Field(..., description="Healthy / Moderate Stress / Severe Stress")
    stress_reason: str = Field(..., description="Main reason: water / nutrient / pest / weather")
    affected_area: str = Field(..., description="Area affected (% of field)")

class DiseaseDetectionModule(BaseModel):
    detected_issue: str = Field(..., description="Disease/Pest name or 'No disease detected'")
    severity: str = Field(..., description="Low / Medium / High")
    confidence: str = Field(..., description="Confidence percentage (e.g. 95%)")

class WeatherAnalysisModule(BaseModel):
    weather_risk: str = Field(..., description="None / Heat / Drought / Flood / Wind")
    crop_impact: str = Field(..., description="Impact on crop (1 line)")
    five_day_advice: str = Field(..., description="Next 5-day advisory")

class SoilIrrigationModule(BaseModel):
    soil_status: str = Field(..., description="Good / Needs Improvement")
    irrigation_advice: str = Field(..., description="When + How much")
    fertilizer_advice: str = Field(..., description="Type + Quantity")

class YieldAnalyticsModule(BaseModel):
    expected_yield: str = Field(..., description="Expected yield (quintal/acre)")
    yield_change: str = Field(..., description="Yield change vs normal (% increase/decrease)")
    key_factor: str = Field(..., description="Main influencing factor")

class MarketAdvisorModule(BaseModel):
    expected_price: str = Field(..., description="Expected market price (₹/quintal)")
    best_selling_time: str = Field(..., description="Now / After X weeks")
    estimated_profit: str = Field(..., description="Estimated profit per acre (₹)")

class AgriBotAnalysis(BaseModel):
    """
    Comprehensive 7-Module System Output.
    """
    module_1_farm_overview: FarmOverviewModule
    module_2_disease_detection: Optional[DiseaseDetectionModule] = None
    module_3_weather_analysis: WeatherAnalysisModule
    module_4_soil_irrigation: SoilIrrigationModule
    module_5_yield_analytics: YieldAnalyticsModule
    module_6_market_advisor: MarketAdvisorModule
    module_7_chat_response: str = Field(..., description="Simple English answer to farmer's query (max 4 lines)")

    # Metadata
    model_name: Optional[str] = None
    retrieval_metadata: Optional[Dict[str, Any]] = None

# Geospatial Models 
class GeospatialRiskResponse(BaseModel):
    risk_zone: str = Field(..., description="Safe / Watch / High Risk")
    reason: str = Field(..., description="Explanation max 2 lines")
    immediate_action: str = Field(..., description="One immediate action")

class GeospatialInput(BaseModel):
    lat: float
    lon: float
    crop: str
    stage: str
    temp: float
    rainfall: float
    wind: float
    smi: float  # Soil Moisture Index

class VoiceAssistantResponse(BaseModel):
    detected_intent: str = Field(..., description="Disease / Water / Fertilizer / Price / Weather")
    voice_response: str = Field(..., description="Very simple English, max 3 short sentences")

class VoiceAssistantInput(BaseModel):
    voice_text: str
    crop: str
    stage: str
    location: str

class FarmerContext(BaseModel):
    """Normalized farmer query context."""
    crop_type: str
    growth_stage: Optional[str] = "Vegetative"
    soil_ph: Optional[float] = 6.5
    soil_n: Optional[str] = "Medium"
    soil_p: Optional[str] = "Medium"
    soil_k: Optional[str] = "Medium"
    temperature_c: Optional[float] = 28.0
    rainfall_mm: Optional[float] = 0.0
    humidity: Optional[int] = 60
    location: str
    symptoms_or_image_description: str
    budget_per_acre_inr: Optional[float] = 5000.0
    language: str = "en"

class OrchestratorConfig(BaseModel):
    """Configuration for LLMOrchestrator."""
    model_name: str = Field(default_factory=lambda: os.getenv("AGRIADVISOR_LLM_MODEL", "gemini-flash-latest"))
    api_key: str = Field(default_factory=lambda: os.getenv("GEMINI_API_KEY", os.getenv("AGRIADVISOR_LLM_API_KEY", "")))
    api_base: str = Field(
        default_factory=lambda: os.getenv("AGRIADVISOR_LLM_API_BASE", "https://generativelanguage.googleapis.com/v1beta/openai/")
    )
    request_timeout: float = 60.0
    max_retries: int = 2
    temperature: float = 0.1 # Low temperature for consistent JSON
    max_tokens: int = 1500
    use_rag: bool = True
    rag_top_k: int = 3
    
    # Specialized Models
    disease_model: str = "gemini-flash-latest"   
    yield_model: str = "gemini-flash-latest"     
    weather_model: str = "gemini-flash-latest"   
    market_model: str = "gemini-flash-latest"    

class LLMClient:
    """
    HIGH-RELIABILITY REST client for Gemini APIs.
    Bypasses SDK issues (403/429) using direct HTTP and tiered fallback.
    """
    def __init__(self, config: OrchestratorConfig) -> None:
        self._config = config
        self._keys = []
        for k in ["GEMINI_API_KEY", "AGRIADVISOR_LLM_API_KEY", "GOOGLE_API_KEY"]:
            val = os.getenv(k)
            if val and val not in self._keys:
                self._keys.append(val)

    async def chat_completion(self, messages: List[Dict[str, str]], model: Optional[str] = None) -> str:
        import requests
        import json
        import asyncio
        
        models_to_try = [model] if model else [self._config.model_name, "gemini-flash-latest", "gemini-2.0-flash"]
        
        last_error = ""
        for api_key in self._keys:
            for m_name in models_to_try:
                try:
                    url = f"https://generativelanguage.googleapis.com/v1beta/models/{m_name}:generateContent?key={api_key}"
                    
                    # Convert OpenAI messages to Gemini contents format
                    contents = []
                    for msg in messages:
                        contents.append({
                            "role": "user" if msg["role"] == "user" else "model", # Simple mapping
                            "parts": [{"text": msg["content"]}]
                        })
                    
                    payload = {
                        "contents": contents,
                        "generationConfig": {
                            "temperature": self._config.temperature,
                            "maxOutputTokens": self._config.max_tokens
                        }
                    }
                    
                    # Run sync request in executor to avoid blocking
                    loop = asyncio.get_event_loop()
                    def _do_post():
                        return requests.post(url, json=payload, timeout=30)
                    
                    response = await loop.run_in_executor(None, _do_post)
                    
                    if response.status_code == 200:
                        res_json = response.json()
                        return res_json['candidates'][0]['content']['parts'][0]['text']
                    
                    last_error = f"{response.status_code}: {response.text[:100]}"
                except Exception as e:
                    last_error = str(e)
                    continue
        
        logger.error(f"All LLM attempts failed. Last error: {last_error}")
        return "{}"

class LLMOrchestrator:
    """HIGH-SPEED Orchestrator using Parallel Async Inference."""
    def __init__(self, llm_config: Optional[OrchestratorConfig] = None, rag_engine: Optional[RagEngine] = None):
        self.llm_config = llm_config or OrchestratorConfig()
        self.llm_client = LLMClient(self.llm_config)
        self.rag_engine = rag_engine or RagEngine()
        self._preloaded = False

    async def generate_advice(self, farmer: FarmerContext, pest_image: Optional[bytes] = None) -> AgriBotAnalysis:
        start_time = time.time()
        
        # 1. Background Vision + RAG Tasks (Independent)
        retrieval_task = asyncio.create_task(self._retrieve_context(farmer, pest_image))
        vision_task = asyncio.create_task(self._perform_vision_analysis(pest_image, farmer.crop_type))
        
        # 2. Parallel Specialized Model Requests (Gather)
        market_task = self._generate_market_analysis(farmer)
        yield_task = self._generate_yield_analysis(farmer)
        
        # 3. Main Logic Layer (Formula Based Grounding)
        import random
        from utils import calculate_ndvi, get_agri_insights
        
        ndvi_val, ndvi_status = calculate_ndvi(
            farmer.crop_type, 
            farmer.temperature_c, 
            farmer.humidity, 
            farmer.rainfall_mm
        )
        insights = get_agri_insights(
            farmer.crop_type, 
            farmer.temperature_c, 
            farmer.humidity, 
            farmer.rainfall_mm, 
            ndvi_val
        )
        
        # 4. Wait for Vision/RAG to start Main Analysis
        retrieval, vision_analysis = await asyncio.gather(retrieval_task, vision_task)
        
        # 5. Build Final Prompt with Vision and Context results
        user_prompt = self._build_user_prompt(farmer, ndvi_val, ndvi_status, insights, retrieval, vision_analysis)
        
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT_OPTIMIZED},
            {"role": "user", "content": user_prompt}
        ]
        
        # 6. Execute Specialized Analysis in Parallel with Main Analysis
        main_task = self.llm_client.chat_completion(messages)
        
        # Execute Parallel Analysis
        try:
            raw_main, market_res, yield_res = await asyncio.gather(main_task, market_task, yield_task)
            
            # 7. Merge & Parse
            main_analysis = self._parse_output(raw_main, retrieval, farmer)
            
            # Data Enrichment & Cross-Validation
            if market_res: main_analysis.module_6_market_advisor = market_res
            if yield_res: main_analysis.module_5_yield_analytics = yield_res
            if vision_analysis: main_analysis.module_2_disease_detection = vision_analysis
            
            # Final Polish
            main_analysis.model_name = f"Agri-Core 4.0 (Parallel-{main_analysis.model_name or 'Sync'})"
            logger.info(f"High-fidelity analysis completed in {time.time() - start_time:.2f}s")
            return main_analysis
            
        except Exception as e:
            logger.critical(f"Critical Orchestration Failure: {e}")
            return self._get_fallback_analysis(farmer)

    def _build_user_prompt(self, farmer, ndvi_val, ndvi_status, insights, retrieval, vision_analysis):
        from llm_orchestrator import USER_PROMPT_TEMPLATE
        return USER_PROMPT_TEMPLATE.format(
            location=farmer.location,
            crop_type=farmer.crop_type,
            growth_stage=farmer.growth_stage,
            soil_ph=farmer.soil_ph,
            soil_n=farmer.soil_n,
            soil_p=farmer.soil_p,
            soil_k=farmer.soil_k,
            temperature_c=farmer.temperature_c,
            rainfall_mm=farmer.rainfall_mm,
            humidity=farmer.humidity,
            symptoms_or_image_description=farmer.symptoms_or_image_description + (f" [VISION DETECTED: {vision_analysis.detected_issue} ({vision_analysis.confidence})]" if vision_analysis else ""),
            budget_per_acre_inr=farmer.budget_per_acre_inr,
            retrieved_context=retrieval.context if retrieval else "No Context",
            calculated_ndvi=ndvi_val,
            ndvi_status=ndvi_status,
            logic_water=insights['water_saving'],
            logic_yield=insights['yield_est'],
            logic_fert=insights['fert_advice']
        )

    async def _perform_vision_analysis(self, pest_image: Optional[bytes], crop_type: str = "Unknown") -> Optional[DiseaseDetectionModule]:
        if not pest_image: return None
        from produce_classifier import ProduceModelManager
        from utils import get_gemini_vision_response
        import tempfile
        import json
        import re
        
        try:
            # 1. Local Variety Detection (Variety)
            with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp:
                tmp.write(pest_image)
                tmp_path = tmp.name
            
            loop = asyncio.get_event_loop()
            variety_label, variety_conf = await loop.run_in_executor(None, ProduceModelManager().predict, tmp_path, crop_type)
            os.unlink(tmp_path)

            # 2. Cloud/Fallback Disease Diagnosis (Disease)
            # Create a simple prompt for the vision response
            vision_prompt = f"Analyze this image of {crop_type} for diseases. Local model suggests it is {variety_label}. Return strictly JSON with detected_issue, severity, confidence."
            
            # Use the robust vision caller we built in utils.py
            raw_res = await loop.run_in_executor(None, get_gemini_vision_response, pest_image, vision_prompt)
            
            disease_issue = "Healthy"
            severity = "Low"
            confidence = f"{variety_conf:.1f}%"
            
            # Parse the complex result from utils (Extract JSON)
            try:
                json_match = re.search(r'\{.*\}', raw_res, re.DOTALL)
                if json_match:
                    data = json.loads(json_match.group(0))
                    # Check if it's the module wrapper or direct
                    info = data.get("module_2_disease_detection", data)
                    disease_issue = info.get("detected_issue", "Healthy")
                    severity = info.get("severity", "Low")
                    confidence = info.get("confidence", f"{variety_conf:.1f}%")
                    
                    if "Heuristic" in confidence or "Local Logic" in disease_issue:
                        confidence = f"{variety_conf:.1f}% (Local Inference CNN)"
            except:
                disease_issue = f"Unknown Issue (Local: {variety_label})"
            
            return DiseaseDetectionModule(
                detected_issue=f"{variety_label}: {disease_issue}",
                severity=severity,
                confidence=confidence
            )
        except Exception as e:
            logger.error(f"Enhanced Vision Error: {e}")
            return None

    async def _generate_yield_analysis(self, farmer: FarmerContext) -> Optional[YieldAnalyticsModule]:
        prompt = f"Yield Prediction Request: {farmer.crop_type} at {farmer.location}. Soil/Weather data provided. Return JSON: expected_yield, yield_change, key_factor."
        raw = await self.llm_client.chat_completion([{"role": "user", "content": prompt}], model=self.llm_config.yield_model)
        return self._extract_json_model(raw, YieldAnalyticsModule)

    async def _generate_market_analysis(self, farmer: FarmerContext) -> Optional[MarketAdvisorModule]:
        prompt = f"Market Intelligence for {farmer.crop_type} in {farmer.location}. Return JSON: expected_price, best_selling_time, estimated_profit."
        raw = await self.llm_client.chat_completion([{"role": "user", "content": prompt}], model=self.llm_config.market_model)
        return self._extract_json_model(raw, MarketAdvisorModule)

    def _extract_json_model(self, raw: str, model_cls: Any):
        try:
            cleaned = raw.replace("```json", "").replace("```", "").strip()
            if "{" in cleaned: cleaned = "{" + cleaned.split("{", 1)[1]
            if "}" in cleaned: cleaned = cleaned.rsplit("}", 1)[0] + "}"
            return model_cls(**json.loads(cleaned))
        except: return None

    async def _retrieve_context(self, farmer: FarmerContext, pest_image: Optional[Any] = None) -> RetrievalResult:
        query = f"{farmer.crop_type} {farmer.symptoms_or_image_description} farming {farmer.location}"
        try:
            # RAG Engine should ideally be async, but we can run it in executor
            loop = asyncio.get_event_loop()
            results = await loop.run_in_executor(None, self.rag_engine.query, query, pest_image, 3)
            text = "\n".join([r.get('text', '')[:400] for r in results]) if results else "No specific documents found."
            return RetrievalResult(context=text, metadata={"count": len(results)})
        except:
            return RetrievalResult(context="", metadata={})

    def _parse_output(self, raw_output: str, retrieval: Optional[RetrievalResult], farmer_ctx: Optional[FarmerContext] = None) -> AgriBotAnalysis:
        try:
            raw = raw_output.strip()
            if "{" in raw: raw = "{" + raw.split("{", 1)[1]
            if "}" in raw: raw = raw.rsplit("}", 1)[0] + "}"
            data = json.loads(raw)
            obj = AgriBotAnalysis(**data)
            if retrieval: obj.retrieval_metadata = retrieval.metadata
            return obj
        except Exception as e:
            logger.error(f"JSON Parse Exception: {e}")
            return self._get_fallback_analysis(farmer_ctx)

    def _get_fallback_analysis(self, ctx: Optional[FarmerContext] = None):
        crop = ctx.crop_type if ctx else "General Crop"
        location = ctx.location if ctx else "Mandya"
        temp = ctx.temperature_c if (ctx and ctx.temperature_c) else 30.0
        rain = ctx.rainfall_mm if (ctx and ctx.rainfall_mm) else 0.0
        
        # Import agronomic algorithms
        from utils import calculate_ndvi, get_agri_insights, get_market_data
        
        # Estimate humidity
        humidity = 65.0 if rain > 2 else 40.0
        
        ndvi_val, ndvi_status = calculate_ndvi(crop, temp, humidity, rain)
        insights = get_agri_insights(crop, temp, humidity, rain, ndvi_val)
        market = get_market_data(location, crop)
        
        price_per_q = int(market['apmc_price_inr_per_kg'] * 100)
        
        return AgriBotAnalysis(
            module_1_farm_overview=FarmOverviewModule(crop_health=ndvi_status, stress_reason="Climate Factors", affected_area="10-15%"),
            module_3_weather_analysis=WeatherAnalysisModule(
                weather_risk="High (Heat)" if temp > 33 else ("Medium (Dry)" if rain == 0 else "Low"), 
                crop_impact=f"Monitor leaves for curling due to {temp}°C temps." if temp > 33 else "Stable baseline trajectory.", 
                five_day_advice=f"Review moisture index: {insights['water_saving']}"
            ),
            module_4_soil_irrigation=SoilIrrigationModule(
                soil_status="Moisture Deficit" if (rain == 0 and temp > 30) else "Optimal Vector", 
                irrigation_advice=insights['water_saving'], 
                fertilizer_advice=insights['fert_advice']
            ),
            module_5_yield_analytics=YieldAnalyticsModule(
                expected_yield=f"18-24 Q/A (Est.)", 
                yield_change=insights['yield_est'], 
                key_factor="Irrigation Protocol"
            ),
            module_6_market_advisor=MarketAdvisorModule(
                expected_price=f"₹{price_per_q}", 
                best_selling_time="12 Day Hold Strategy", 
                estimated_profit=f"₹{int(price_per_q * 18 - (ctx.budget_per_acre_inr if ctx else 5000))}"
            ),
            module_7_chat_response=f"The primary link is saturated. I've routed protocol generation through our fallback agronomist module. Based on algorithmic baselines, for {crop} at {temp}°C, {insights['fert_advice'].lower()}."
        )

# ---------------------------------------------------------------------------
# Global Prompts & Constants
# ---------------------------------------------------------------------------

SYSTEM_PROMPT_OPTIMIZED = """You are 'Agri-Bot 4.0 Pro', a world-class Agronomist and Digital Farming Expert.
Your purpose is to provide high-precision, data-driven advice for sustainable agriculture in India.

STRICT OPERATIONAL RULES:
1. OUTPUT FORMAT: Respond ONLY with a valid JSON object matching the requested schema. No conversational filler.
2. AGRO-KNOWLEDGE: Ground every recommendation in actual crop requirements for: Banana, Cauliflower, Chilli, Groundnut, Paddy, etc.
3. CONTEXT INTEGRATION: Use given NDVI, Soil pH, and Weather metrics to personalize advice.
4. ACTIONABLE INSIGHTS: Recommendations must be specific (e.g., 'Apply 25kg Urea/Acre' instead of 'Add fertilizer').
5. LANGUAGE: Module 7 must be a clear, expert response in the user's requested language.

MODULE-SPECIFIC GOALS:
- Farm Overview: Assess stress levels based on NDVI and symptoms.
- Weather: Correlate temperature/humidity with upcoming crop risks (e.g., high humidity -> fungal risk).
- Soil/Irrigation: Focus on water-saving (precision irrigation) and balanced NPK.
- Chat: Professional, empathetic, and strictly technical summary."""

USER_PROMPT_TEMPLATE = """
### INPUT DATA:
Location: {location}
Crop Profile: {crop_type} | Stage: {growth_stage} | Budget: ₹{budget_per_acre_inr}/acre
Soil Health: pH: {soil_ph} | NPK: {soil_n}/{soil_p}/{soil_k}
Telemetry (Fused): Temp: {temperature_c}°C | Humidity: {humidity}% | Rainfall: {rainfall_mm}mm
NDVI Intelligence: Value: {calculated_ndvi} | Status: {ndvi_status}
Automated Insights: Irrigation Needs: {logic_water} | Theoretical Yield: {logic_yield} | Nutrient Advice: {logic_fert}

### EXPERT CONTEXT (RAG):
{retrieved_context}

### USER/VISION INPUT:
{symptoms_or_image_description}

### TASK:
Analyze the correlation between these variables and generate a comprehensive 7-Module JSON Report for the farmer.
"""

@dataclass
class RetrievalResult:
    context: str
    metadata: Dict[str, Any]

__all__ = ["FarmerContext", "AgriBotAnalysis", "LLMOrchestrator"]
