# AgriAdvisor Pro — Complete Project Details for Research Paper

## 1. PROJECT TITLE
**LLM-Powered Precision Crop Advisory System for Sustainable Farming** (AgriAdvisor Pro v4.0)

---

## 2. ABSTRACT
AgriAdvisor Pro is an end-to-end, AI-powered precision agriculture platform for smallholder farmers in Karnataka, India. It integrates LLMs, Computer Vision, RAG, real-time weather, and market intelligence in a unified multi-page web app delivering hyper-local, multilingual, multimodal crop advisory.

---

## 3. PROBLEM STATEMENT
1. Lack of timely advisory (extension services are slow, offline)
2. Language barriers (tools are English-only; farmers speak Kannada/Hindi)
3. Disconnected data (weather, soil, market, crop health siloed)
4. Reactive decisions (action taken after visible damage, not predictively)

---

## 4. SYSTEM ARCHITECTURE

### Technology Stack
| Layer | Technology |
|-------|-----------|
| Frontend | Python Streamlit (Multi-page) |
| Backend | FastAPI + Uvicorn (Async) |
| Primary LLM | Google Gemini 2.0 Flash |
| Vision AI | Gemini Vision + EfficientNet_B0 (PyTorch) |
| RAG | SentenceTransformer (all-MiniLM-L6-v2) + FAISS |
| Chunking | LlamaIndex TokenTextSplitter (500 tokens) |
| Multimodal RAG | CLIP (openai/clip-vit-base-patch32) |
| Fine-tuned LLM | Mistral 7B + LoRA (TRL + PEFT) |
| Database | SQLite |
| Charts | Plotly Express |
| Voice | streamlit-mic-recorder + SpeechRecognition + gTTS |

---

## 5. MODULES

### Module 1 — Home Page (Farm Dashboard)
- District/Village/Crop selection (30+ Karnataka districts, synced across pages)
- Live weather via OpenWeatherMap (fallback: Open-Meteo)
- Live NDVI calculation (physics-based formula)
- Yield forecast & water plan (crop-specific algorithms)
- Daily AI insight via Gemini (cached 1 hr)
- Sidebar chatbot + Voice interface (Kannada/Hindi/English)

### Module 2 — AI Crop Advisor
- Upload image → Gemini Vision → JSON: Primary ID, Issue, Severity, Confidence, Remarks

### Module 3 — Analytics AI
- Yield trend, water savings, CO2 charts (Plotly)
- Smart Produce Classifier (EfficientNet_B0, 65 classes)

### Module 4 — Community Forum
- User auth, global post feed, threading
- AI Smart Advisory per post (CONFIDENCE, SUMMARY, BEST_SOLUTION, RAW_AI)

### Module 5 — Market Strategist
- District → Village → APMC cascade (30+ districts)
- Financial calc: Revenue, Profit, ROI
- Plotly P&L chart with investment advice

---

## 6. AI & ML COMPONENTS

### LLM Orchestrator — 7-Module Parallel Pipeline
| Module | Output Fields |
|--------|-------------|
| Farm Overview | crop_health, stress_reason, affected_area |
| Disease Detection | detected_issue, severity, confidence |
| Weather Analysis | weather_risk, crop_impact, five_day_advice |
| Soil/Irrigation | soil_status, irrigation_advice, fertilizer_advice |
| Yield Analytics | expected_yield, yield_change, key_factor |
| Market Advisor | expected_price, best_selling_time, estimated_profit |
| Chat Response | Simple English answer (max 4 lines) |

- asyncio.gather() reduces latency: 18s → ~4s
- Fallback: Gemini 2.0 → Gemini 1.5 → gemini-1.5-flash-8b → Rule-based

### RAG Engine
- Embeddings: all-MiniLM-L6-v2 (384-dim, SentenceTransformers)
- Vector Store: FAISS IndexFlatIP (persisted to disk)
- Chunking: 500 tokens, 50 overlap
- Hybrid Search: Semantic (0.7 weight) + Keyword overlap (0.3 weight)
- Multimodal: CLIP image + text embedding (averaged fusion)

### Vision Produce Classifier
- Architecture: EfficientNet_B0 (Singleton pattern)
- 65 produce categories
- Pre-processing: Resize 256 → CenterCrop 224 → ImageNet Normalize
- Fallback: Gemini Vision → HuggingFace nateraw/vit-plant-village → Deterministic hash

### Fine-Tuned Models
**Mistral LoRA**: Mistral 7B base, LoRA via PEFT+TRL, trained on train_data.jsonl (~422KB), saved as agri_mistral_lora.zip (155MB)

**EfficientNet_B0**: 65-class, ~81,489 images, Batch=16, Epochs=50, LR=1e-4, Adam, CrossEntropyLoss + augmentation (HFlip, VFlip, Rotation30, ColorJitter)

---

## 7. DATASET
| Property | Value |
|----------|-------|
| Name | Fruits & Vegetables 65-Class Dataset |
| **Total Images** | **13,000** |
| **Train Images** | **10,400** |
| **Test Images** | **2,600** |
| Classes | 65 |
| Dataset Path | D:\sanju_65_split |
| Train Path | D:\sanju_65_split\train |
| Test Path | D:\sanju_65_split\test |
| Source | Kaggle |
| Train samples/class | ~160 per class |
| Test samples/class | ~40 per class |
| Input Size | 224×224 |

Classes include: Apple (6 varieties), Apricot (2), Avocado (2), Banana (2), Beet, Cabbage (4), Carrot, Corn, Cucumber (2), Daikon, Garlic, Grapefruit, Grape (3), Kiwi, Lemon (2), Lime, Mango, Melon, Nectarine (2), Onion (2), Orange, Pear (2), Pepper (5), Plum (2), Pomegranate, Pomelo, Potato (2), Pumpkin, Radish (2), Salad, Tangerine, Tomato (6), Watermelon, Zucchini (2)

---

## 8. BACKEND API ENDPOINTS
| Endpoint | Method | Purpose |
|----------|--------|---------|
| /health | GET | Health check |
| /ready | GET | ML models loaded? |
| /ndvi-summary | GET | NDVI + weather (lat/lon) |
| /advisor/predict | POST | 7-module AI analysis |
| /analytics/data | GET | Historical farm data |
| /market/intelligence | GET | Market prices |
| /community/feed | GET | Community posts |
| /metadata/geography | GET | Karnataka districts |
| /metadata/crops | GET | Crop list |
| /system/ingest | POST | Rebuild RAG index |

---

## 9. AGRONOMIC ALGORITHMS

### NDVI Formula
```
base = 0.80
heat_penalty = |temp - crop_optimal_temp| × 0.015
moisture_bonus = (rain × 0.02) + (humidity × 0.001)
ndvi = clamp(base - heat_penalty + moisture_bonus, 0.15, 0.95)
≥0.75=Excellent | ≥0.60=Moderate | ≥0.40=Stressed | <0.40=Critical
```

### Yield Logic
- NDVI > 0.80 → +15% | > 0.65 → Normal | > 0.50 → -10% | ≤0.50 → -25%

### Irrigation Logic
- Rain > 5mm → No irrigation | ET-risk > 15 → +20% demand | ET-risk < 5 → save 30%

### Fertilizer Logic
- Rain > 15mm → Don't apply (washout) | Temp > 35°C → Avoid Urea | Humidity < 30% → Too dry | Else → Safe window

---

## 10. DESIGN SYSTEM (Earthy Organic Light Mode)
| Token | Hex | Usage |
|-------|-----|-------|
| Sage Green | #849a86 | Primary, navigation |
| Terracotta | #cc705b | Accent, metrics |
| Soft Gold | #d1a36b | Revenue charts |
| Background | #fbf9f4 | App background |
| Text | #3d3b38 | Body text |

Typography: Inter (body) + Outfit (headings) — Google Fonts
Animations: Glassmorphism cards, hover lift, animated gradient border, 3D sidebar nav, pulsing AI indicator

---

## 11. VOICE PIPELINE
Mic → Audio bytes → Google Speech Recognition (en/kn/hi) → Gemini LLM + farm context → gTTS → MP3 audio playback

---

## 12. RESEARCH NOVELTY
1. **7-Module Parallel AI**: asyncio.gather() — 18s → 4s latency
2. **Hybrid RAG Multimodal**: FAISS + keyword + CLIP image fusion
3. **4-Tier Fallback**: Always provides an answer
4. **No-Satellite NDVI**: Physics formula from weather data
5. **Domain LLM**: Mistral LoRA on agricultural Q&A
6. **Vernacular Voice**: Kannada/Hindi/English with TTS
7. **65-Class Vision**: EfficientNet + cloud fallback

---

## 13. EVALUATION METRICS
| Component | Metric | Target |
|-----------|--------|--------|
| Produce Classifier | Top-1 Accuracy | > 85% |
| LLM Advisory | Relevance (manual) | > 4/5 |
| RAG Retrieval | NDCG@5 | > 0.75 |
| API Latency | P95 | < 5s |
| Voice WER | Word Error Rate | < 15% |
| Uptime | Availability | 99%+ |

---

## 14. FILE STRUCTURE
| File | Lines | Purpose |
|------|-------|---------|
| 1_Home_Page.py | 463 | Dashboard + voice |
| pages/2_Advisor.py | 177 | Vision diagnosis |
| pages/3_Analytics.py | 283 | Analytics + classifier |
| pages/4_Community.py | 237 | Forum + AI advisory |
| pages/5_Market.py | 246 | Market calculator |
| api/main.py | 265 | FastAPI (10 endpoints) |
| llm_orchestrator.py | 479 | 7-module orchestration |
| rag_engine.py | 529 | FAISS RAG engine |
| produce_classifier.py | 316 | EfficientNet inference |
| utils.py | 946 | Utilities, NDVI, weather |

---
*Project by: Sanjay | AgriAdvisor Pro v4.0 | Karnataka, India | 2024-2026*
