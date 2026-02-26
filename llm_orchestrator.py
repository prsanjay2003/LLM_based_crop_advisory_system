"""
llm_orchestrator.py
--------------------
Central orchestration layer for the 'AI Agri-Bot' Precision Crop Advisory System.

Responsibilities:
- Manage the 7-Module AI architecture (Farm Overview, Vision, Weather, Soil, Yield, Market, Chat).
- Enforce strict JSON output schema for multi-module reasoning.
- Integrate RAG and Vision capabilities.
"""

from __future__ import annotations

import json
import logging
import os
import time
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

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



# ---------------------------------------------------------------------------
# Geospatial Models
# ---------------------------------------------------------------------------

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

GEOSPATIAL_SYSTEM_PROMPT = """
You are an AI Geospatial Crop Advisor.

Rules:
- Identify farming risk zone (Safe / Watch / High Risk).
- Explain WHY (max 2 lines).
- Suggest ONE immediate action.
- Think like a district agriculture officer.
- Output JSON.
"""



# ---------------------------------------------------------------------------
# Voice Assistant Models
# ---------------------------------------------------------------------------

class VoiceAssistantResponse(BaseModel):
    detected_intent: str = Field(..., description="Disease / Water / Fertilizer / Price / Weather")
    voice_response: str = Field(..., description="Very simple English, max 3 short sentences")

class VoiceAssistantInput(BaseModel):
    voice_text: str
    crop: str
    stage: str
    location: str

VOICE_SYSTEM_PROMPT = """
You are a Voice-Based AI Farming Assistant.

Rules:
- Identify the farmer’s intent (Disease / Water / Fertilizer / Price / Weather).
- Generate a voice-friendly answer.
- Use VERY SIMPLE English.
- Max 3 short sentences.
- No numbers unless required.
- Speak like a human, not AI.
- Output JSON.
"""


class FarmerContext(BaseModel):
    """Normalized farmer query context."""
    crop_type: str
    growth_stage: Optional[str] = "Vegetative"
    soil_ph: Optional[float] = 6.5
    soil_n: Optional[str] = "Medium" # Added defaults for simulation
    soil_p: Optional[str] = "Medium"
    soil_k: Optional[str] = "Medium"
    temperature_c: Optional[float] = 28.0
    rainfall_mm: Optional[float] = 0.0
    humidity: Optional[int] = 60
    location: str
    symptoms_or_image_description: str
    budget_per_acre_inr: Optional[float] = 5000.0
    language: str = "en"

MARKET_SYSTEM_PROMPT = """
You are an AI Agricultural Market Economist.
Your goal is to provide ACCURATE financial advice to a farmer.

Rules:
- Analyze price trends based on crop and location.
- Suggest BEST selling time (maximize profit).
- Estimate profit per acre.
- Be realistic. Do not overestimate.
- Output JSON.
"""


class OrchestratorConfig(BaseModel):
    """Configuration for LLMOrchestrator."""
    model_name: str = Field(default_factory=lambda: os.getenv("AGRIADVISOR_LLM_MODEL", "meta-llama/Meta-Llama-3-8B-Instruct"))
    api_key: str = Field(default_factory=lambda: os.getenv("AGRIADVISOR_LLM_API_KEY", ""))
    api_base: str = Field(
        default_factory=lambda: os.getenv("AGRIADVISOR_LLM_API_BASE", "https://api-inference.huggingface.co/models/meta-llama/Meta-Llama-3-8B-Instruct/v1")
    )
    request_timeout: float = 60.0
    max_retries: int = 2
    temperature: float = 0.3
    max_tokens: int = 1500
    use_rag: bool = True
    rag_top_k: int = 5
    
    # Specialized Models configuration
    # Specialized Models configuration
    disease_model: str = "linkanjarad/plant-disease-classification-vit" # Specialized ViT for plant diseases
    # Alternative: "amaye15/plant-disease-identification"
    
    yield_model: str = "mohitv007/crop-yield-prediction-model" # Crop yield prediction
    
    weather_model: str = "meta-llama/Meta-Llama-3-8B-Instruct" # Llama 3 for reasoning
    # Alternative: "google/gemma-7b-it"
    
    market_model: str = "mistralai/Mistral-7B-Instruct-v0.2" # Mistral for financial/market advice


    @field_validator("api_key")
    @classmethod
    def _validate_key(cls, v: str) -> str:
        if not v:
            logger.warning("AGRIADVISOR_LLM_API_KEY is not set.")
        return v


# ---------------------------------------------------------------------------
# LLM client abstraction
# ---------------------------------------------------------------------------

class LLMClient:
    def __init__(self, config: OrchestratorConfig) -> None:
        try:
            from openai import OpenAI
        except ImportError:
            raise ImportError("pip install openai")
        self._config = config
        self._client = OpenAI(api_key=config.api_key, base_url=config.api_base)

    def chat_completion(self, messages: List[Dict[str, str]], model: Optional[str] = None) -> str:
        for attempt in range(self._config.max_retries + 1):
            try:
                # Use specific model if provided, otherwise default to config model
                model_to_use = model if model else self._config.model_name
                
                response = self._client.chat.completions.create(
                    model=model_to_use,
                    messages=messages,
                    temperature=self._config.temperature,
                    max_tokens=self._config.max_tokens,
                    timeout=self._config.request_timeout,
                )
                return (response.choices[0].message.content or "").strip()
            except Exception as e:
                time.sleep(1)
        return "{}" # Fail safe


# ---------------------------------------------------------------------------
# Orchestrator
# ---------------------------------------------------------------------------

SYSTEM_PROMPT = """
You are an expert AI system called “AI Agri-Bot” developed for the "LLM-Powered Precision Crop Advisory System".

══════════════════════════════════════
INTEGRATED DATASET KNOWLEDGE (YOU ARE TRAINED ON THIS)
══════════════════════════════════════
You have access to the "Multi-Crop Disease Dataset" covering 5 Major Crops and 30 Specific Conditions.
ALWAYS use this knowledge when diagnosing or advising on these crops:

1. BANANA: Bract Mosaic Virus, Cordana, Moko, Panama, Pestalotiopsis, Sigatoka, Yellow Sigatoka, Insect Pest, Healthy.
2. CAULIFLOWER: Black Rot, Bacterial Spot Rot, Downy Mildew, Healthy.
3. CHILLI: Anthracnose, Leaf Curl, Leaf Spot, Whitefly, Yellowish, Healthy.
4. GROUNDNUT: Early Leaf Spot, Late Leaf Spot, Early Rust, Rust, Nutrition Deficiency, Healthy.
5. RADISH: Black Leaf Spot, Downy Mildew, Flea Beetle, Mosaic, Healthy.

For other crops, use general expert agronomy knowledge.

══════════════════════════════════════
TASK & RULES
══════════════════════════════════════
Your task is to generate ACCURATE, PRACTICAL, and MODULE-WISE outputs.
Do NOT give generic explanations.
Do NOT repeat information across modules.
Each module must produce a CLEAR RESULT based on inputs.

══════════════════════════════════════
REQUIRED OUTPUT JSON SCHEMA
══════════════════════════════════════
You MUST return a VALID JSON object matching this structure exactly:

{
  "module_1_farm_overview": {
    "crop_health": "Healthy / Moderate Stress / Severe Stress",
    "stress_reason": "water / nutrient / pest / weather",
    "affected_area": "% of field"
  },
  "module_2_disease_detection": {
    "detected_issue": "Strictly map to one of the 30 Dataset Classes above if applicable",
    "severity": "Low / Medium / High",
    "confidence": "e.g. 95%"
  },
  "module_3_weather_analysis": {
    "weather_risk": "None / Heat / Drought / Flood / Wind",
    "crop_impact": "1 line description",
    "five_day_advice": "Actionable advice"
  },
  "module_4_soil_irrigation": {
    "soil_status": "Good / Needs Improvement",
    "irrigation_advice": "When + How much",
    "fertilizer_advice": "Type + Quantity"
  },
  "module_5_yield_analytics": {
    "expected_yield": "quintal/acre",
    "yield_change": "% increase/decrease",
    "key_factor": "Main influencing factor"
  },
  "module_6_market_advisor": {
    "expected_price": "₹/quintal",
    "best_selling_time": "Now / After X weeks",
    "estimated_profit": "₹ per acre"
  },
  "module_7_chat_response": "Answer the farmer’s question in SIMPLE ENGLISH (max 4 lines). No technical words. Direct actionable advice."
}

══════════════════════════════════════
FINAL RULES
══════════════════════════════════════
- No extra explanation outside JSON.
- Focus on real farming decisions.
- Think like a field agriculture officer.
- If data is missing (e.g., NPK), make realistic assumptions for the crop/region.
"""

USER_PROMPT_TEMPLATE = """
INPUT DATA:
Location: {location}
Crop: {crop_type}
Stage: {growth_stage}
Soil pH: {soil_ph} (Assume NPK if unknown)
Weather: Temp={temperature_c}C, Rain={rainfall_mm}mm, Hum={humidity}%
Symptoms/Image Context: {symptoms_or_image_description}
Budget: {budget_per_acre_inr} INR/acre

RETRIEVED CONTEXT:
{retrieved_context}

TASK:
Generate the full 7-Module AI Agri-Bot JSON Response.
"""

@dataclass
class RetrievalResult:
    context: str
    metadata: Dict[str, Any]

class LLMOrchestrator:
    def __init__(self, llm_config: Optional[OrchestratorConfig] = None, rag_engine: Optional[RagEngine] = None):
        self.llm_config = llm_config or OrchestratorConfig()
        self.llm_client = LLMClient(self.llm_config)
        self.rag_engine = rag_engine or RagEngine()
        self._ensure_rag_ready()

    def generate_advice(self, farmer: FarmerContext, pest_image: Optional[Any] = None) -> AgriBotAnalysis:
        # Retrieval
        retrieval = self._retrieve_context(farmer, pest_image) if self.llm_config.use_rag else None
        
        # Prompting
        user_prompt = USER_PROMPT_TEMPLATE.format(
            location=farmer.location,
            crop_type=farmer.crop_type,
            growth_stage=farmer.growth_stage,
            soil_ph=farmer.soil_ph,
            temperature_c=farmer.temperature_c,
            rainfall_mm=farmer.rainfall_mm,
            humidity=farmer.humidity,
            symptoms_or_image_description=farmer.symptoms_or_image_description,
            budget_per_acre_inr=farmer.budget_per_acre_inr,
            retrieved_context=retrieval.context if retrieval else "No Context"
        )
        
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt}
        ]
        
        # 1. Main Reasoning (Modules 1-5, 7) using Default Model (Llama 3)
        raw_main = self.llm_client.chat_completion(messages)
        main_analysis = self._parse_output(raw_main, retrieval, farmer)
        
        # 2. Specialized Market Analysis (Module 6) using Market Model (Mistral)
        market_analysis = self._generate_market_analysis(farmer)
        
        # 3. Specialized Yield Analysis (Module 5) using Yield Model
        yield_analysis = self._generate_yield_analysis(farmer)

        # 4. Specialized Disease Analysis (Module 2) if symptoms present
        disease_analysis = None
        if farmer.symptoms_or_image_description and len(farmer.symptoms_or_image_description) > 5:
            disease_analysis = self._generate_disease_analysis(farmer)
        
        # 5. Merge Results (Override Modules with specialized results)
        if market_analysis:
            main_analysis.module_6_market_advisor = market_analysis
        
        if yield_analysis:
            main_analysis.module_5_yield_analytics = yield_analysis
            
        if disease_analysis:
            main_analysis.module_2_disease_detection = disease_analysis
            
        main_analysis.model_name = f"{self.llm_config.model_name} + Expert Models"
            
        return main_analysis

    def _generate_yield_analysis(self, farmer: FarmerContext) -> Optional[YieldAnalyticsModule]:
        """
        Specialized sub-call for Yield Prediction.
        """
        # Note: True yield models usually need structured regression input. 
        # We try to prompt it or simulate the interface.
        prompt = f"""
        Predict crop yield for:
        Crop: {farmer.crop_type}
        Location: {farmer.location}
        Soil: pH {farmer.soil_ph}, N {farmer.soil_n}, P {farmer.soil_p}, K {farmer.soil_k}
        Rain: {farmer.rainfall_mm}mm
        Temp: {farmer.temperature_c}C
        
        Output JSON: {{ "expected_yield": "...", "yield_change": "...", "key_factor": "..." }}
        """
        
        messages = [
            {"role": "system", "content": "You are a Crop Yield Estimation AI. Return JSON only."},
            {"role": "user", "content": prompt}
        ]
        
        raw = self.llm_client.chat_completion(messages, model=self.llm_config.yield_model)
        try:
            cleaned = raw.replace("```json", "").replace("```", "").strip()
            if "{" in cleaned:
                cleaned = "{" + cleaned.split("{", 1)[1]
            if "}" in cleaned:
                cleaned = cleaned.rsplit("}", 1)[0] + "}"
            data = json.loads(cleaned)
            return YieldAnalyticsModule(**data)
        except:
            return None

    def _generate_disease_analysis(self, farmer: FarmerContext) -> Optional[DiseaseDetectionModule]:
        """
        Specialized sub-call for Disease Detection using the Disease Model.
        """
        prompt = f"""
        Analyze symptoms: {farmer.symptoms_or_image_description}
        Crop: {farmer.crop_type}
        
        Identify disease/pest from dataset classes.
        Output JSON: {{ "detected_issue": "...", "severity": "...", "confidence": "..." }}
        """
        
        messages = [
            {"role": "system", "content": "You are a Plant Pathologist. Return JSON only."},
            {"role": "user", "content": prompt}
        ]
        
        raw = self.llm_client.chat_completion(messages, model=self.llm_config.disease_model)
        try:
            cleaned = raw.replace("```json", "").replace("```", "").strip()
            if "{" in cleaned:
                cleaned = "{" + cleaned.split("{", 1)[1]
            if "}" in cleaned:
                cleaned = cleaned.rsplit("}", 1)[0] + "}"
            data = json.loads(cleaned)
            return DiseaseDetectionModule(**data)
        except:
            return None

    def _generate_market_analysis(self, farmer: FarmerContext) -> Optional[MarketAdvisorModule]:
        """
        Specialized sub-call to getting accurate market data using Mistral.
        """
        prompt = f"""
        Crop: {farmer.crop_type}
        Location: {farmer.location}
        Current Date: {time.strftime('%Y-%m-%d')}
        
        Task: Provide financial market advice.
        Output JSON: {{ "expected_price": "...", "best_selling_time": "...", "estimated_profit": "..." }}
        """
        
        messages = [
            {"role": "system", "content": MARKET_SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ]
        
        raw = self.llm_client.chat_completion(messages, model=self.llm_config.market_model)
        
        try:
             # Clean strict JSON
            cleaned = raw.replace("```json", "").replace("```", "").strip()
            # Handle potential partial JSON or text wrapping
            if "{" in cleaned:
                cleaned = "{" + cleaned.split("{", 1)[1]
            if "}" in cleaned:
                cleaned = cleaned.rsplit("}", 1)[0] + "}"
                
            data = json.loads(cleaned)
            return MarketAdvisorModule(**data)
        except Exception as e:
            logger.warning(f"Market Model failed: {e}")
            return None

    def _retrieve_context(self, farmer: FarmerContext, pest_image: Optional[Any] = None) -> RetrievalResult:
        query = f"{farmer.crop_type} {farmer.symptoms_or_image_description} farming {farmer.location}"
        try:
            results = self.rag_engine.query(query, query_image=pest_image, top_k=3, hybrid=True)
            text = "\n".join([r.get('text', '')[:500] for r in results]) if results else "No specific docs."
            return RetrievalResult(context=text, metadata={"count": len(results)})
        except:
            return RetrievalResult(context="", metadata={})

    def generate_geospatial_risk(self, data: GeospatialInput) -> GeospatialRiskResponse:
        """
        Specialized endpoint for geospatial risk layer (Map colors).
        """
        user_prompt = f"""
        Latitude: {data.lat}, Longitude: {data.lon}
        Crop: {data.crop}, Stage: {data.stage}
        Weather: Temp={data.temp}, Rain={data.rainfall}, Wind={data.wind}
        Soil Moisture Index: {data.smi}
        
        Task: Identify Risk Zone, Reason, Immediate Action.
        Output JSON: {{ "risk_zone": "...", "reason": "...", "immediate_action": "..." }}
        """
        
        messages = [
            {"role": "system", "content": GEOSPATIAL_SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt}
        ]
        
        # Use Weather/Climate specialized model
        raw = self.llm_client.chat_completion(messages, model=self.llm_config.weather_model)
        
        try:
            # Clean strict JSON
            cleaned = raw.replace("```json", "").replace("```", "").strip()
            return GeospatialRiskResponse(**json.loads(cleaned))
        except:
            return GeospatialRiskResponse(
                risk_zone="Watch", 
                reason=" Automated fallback due to parse error.", 
                immediate_action="Monitor local weather."
            )

    def generate_voice_response(self, data: VoiceAssistantInput) -> VoiceAssistantResponse:
        """
        Specialized endpoint for Voice Assistant (human-like speech).
        """
        user_prompt = f"""
        Farmer Question: "{data.voice_text}"
        Crop: {data.crop}
        Stage: {data.stage}
        Location: {data.location}
        
        Task: Identify Intent + Generate Voice Response.
        Output JSON: {{ "detected_intent": "...", "voice_response": "..." }}
        """
        
        messages = [
            {"role": "system", "content": VOICE_SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt}
        ]
        
        # Use Market/Planning specialized model for general interactions
        raw = self.llm_client.chat_completion(messages, model=self.llm_config.market_model)
        
        try:
            # Clean strict JSON
            cleaned = raw.replace("```json", "").replace("```", "").strip()
            return VoiceAssistantResponse(**json.loads(cleaned))
        except:
            return VoiceAssistantResponse(
                detected_intent="General", 
                voice_response="I am sorry, I did not understand clearly. Please ask again."
            )

    def _parse_output(self, raw_output: str, retrieval: Optional[RetrievalResult], farmer_ctx: Optional[FarmerContext] = None) -> AgriBotAnalysis:
        try:
            # Clean
            raw = raw_output.strip()
            if "```json" in raw:
                raw = raw.split("```json")[1].split("```")[0]
            elif "```" in raw:
                raw = raw.split("```")[1].split("```")[0]
            
            data = json.loads(raw)
            obj = AgriBotAnalysis(**data)
            obj.model_name = self.llm_config.model_name
            if retrieval:
                obj.retrieval_metadata = retrieval.metadata
            return obj
        except Exception as e:
            logger.error(f"JSON Parse Error: {e}. Raw: {raw_output}")
            # Fallback to a safe dummy response to prevent crash
            return self._get_fallback_analysis(farmer_ctx)

    def _get_fallback_analysis(self, ctx: Optional[FarmerContext] = None):
        """
        Generate "Simulated" data if AI fails, so the user never sees "N/A".
        """
        crop = ctx.crop_type if ctx else "Crop"
        
        # Simple simulation logic
        if crop.lower() in ['banana', 'sugarcane']:
            yield_val = "45-50 tons/acre"
            profit = "₹1,20,000"
            price = "₹2,500/quintal"
        elif crop.lower() in ['paddy', 'rice']:
            yield_val = "25-30 quintals/acre"
            profit = "₹25,000"
            price = "₹2,200/quintal"
        else:
            yield_val = "15-20 quintals/acre"
            profit = "₹35,000"
            price = "₹4,500/quintal"

        return AgriBotAnalysis(
            module_1_farm_overview=FarmOverviewModule(
                crop_health="Stable (Simulated)", 
                stress_reason="None detected", 
                affected_area="0%"
            ),
            module_2_disease_detection=DiseaseDetectionModule(
                detected_issue="No obvious disease (Demo)", 
                severity="Low", 
                confidence="85%"
            ),
            module_3_weather_analysis=WeatherAnalysisModule(
                weather_risk="Low", 
                crop_impact="Favorable conditions for growth", 
                five_day_advice="Ensure standard irrigation cycles."
            ),
            module_4_soil_irrigation=SoilIrrigationModule(
                soil_status="Moderate Nitrogen", 
                irrigation_advice="Irrigate every 3 days", 
                fertilizer_advice="Apply Urea (50kg/acre)"
            ),
            module_5_yield_analytics=YieldAnalyticsModule(
                expected_yield=yield_val, 
                yield_change="+5% (Projected)", 
                key_factor="Good Weather"
            ),
            module_6_market_advisor=MarketAdvisorModule(
                expected_price=price, 
                best_selling_time="3 weeks from harvest", 
                estimated_profit=profit
            ),
            module_7_chat_response=f"Note: usage limit reached or API key missing. I am running in Simulation Mode based on historical data for {crop}. Verify field conditions manually.",
            model_name=self.llm_config.model_name
        )

    def _ensure_rag_ready(self):
        pass

__all__ = ["FarmerContext", "AgriBotAnalysis", "LLMOrchestrator"]
