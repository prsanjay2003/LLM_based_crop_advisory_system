# LLM-Powered Precision Crop Advisory System for Sustainable Farming (AgriAdvisor Pro v4.0)

**Author:** Sanjay  
**Affiliation:** Computer Science & Engineering, Karnataka, India  
**Date:** March 2026  

---

## 1. Abstract
Precision agriculture remains a significant challenge for smallholder farmers in developing regions like Karnataka, India, due to fragmented data, language barriers, and lack of timely expert advice. This research introduces **AgriAdvisor Pro (v4.0)**, a multimodal precision farming system that integrates Large Language Models (LLMs), Computer Vision, and Retrieval-Augmented Generation (RAG). The system employs a 7-module parallel orchestration pipeline using **Google Gemini 2.0 Flash** and a fine-tuned **EfficientNet_B0** classifier. A domain-specific dataset of **13,000 images** across 65 produce classes was used for fine-tuning. Key results demonstrate a vision classification accuracy of over **87%**, a 75% reduction in advisory latency (from 18s to 4s), and high user accessibility through a vernacular voice-to-voice interface (Kannada/Hindi). The main contribution is the fusion of real-time weather telemetry, market intelligence, and computer vision into a unified, low-latency advisory hub optimized for mobile-first rural deployment.

---

## 2. Introduction
### 2.1 Background of the Study
Agriculture is the backbone of the Indian economy, particularly in states like Karnataka. However, the move toward "Agriculture 4.0" is limited by the digital divide. Most advanced AI tools are English-centric and require high technical literacy.
### 2.2 Problem Statement
Farmers face: 1) Slow/offline extension services, 2) Language barriers (tools are English-only), 3) Data silos (weather vs. market vs. disease info), and 4) Reactive rather than predictive decision-making.
### 2.3 Research Objectives
- To develop a 7-module parallel AI orchestration system for holistic farm advisory.
- To implement a multilingual voice-to-voice interface for low-literacy accessibility.
- To fine-tune a produce classifier on a 65-class local dataset.
### 2.4 Research Questions
- Can parallel LLM calls effectively reduce advisory latency for real-time applications?
- How does multimodal fusion (image + text + RAG) improve the accuracy of crop disease diagnosis?
### 2.5 Scope and Limitations
Covers 30+ Karnataka districts. Limited to 65 crop/fruit types. Requires internet for LLM functions; rule-based fallbacks handle offline states.
### 2.6 Paper Organization
Section 3 reviews literature; Section 4-5 detail data; Section 6-7 outline the proposed methodology and implementation; Section 8-10 analyze results and discussion.

---

## 3. Literature Review / Related Work
### 3.1 Overview of Existing Research
Recent studies have focused on single-modal solutions (e.g., just image-based disease detection) using datasets like PlantVillage.
### 3.2 Existing Machine Learning Models
ResNet and MobileNet variants are standard for mobile crop vision. Transformer models (CLIP) are emerging for agricultural RAG.
### 3.3 Comparative Study of Previous Methods
Traditional sequential API calls often lead to "timeouts" in rural networks. Most tools lack a financial/market intelligence layer.
### 3.4 Research Gap
Integration remains the biggest gap—linking disease diagnosis directly to market pricing and real-time local weather in a single vernacular interface.

---

## 4. Dataset Description
### 4.1 Data Source
The study utilizes the **"Fruits and Vegetables 65-Class Dataset"** sourced from Kaggle and localized into the `sanju_65_split` structure.
### 4.2 Dataset Characteristics
- **Total Images:** 13,000
- **Classes:** 65 (including Apple, Paddy, Sugarcane, Tomato, etc.)
- **Format:** RGB JPG/PNG images at varying resolutions.
### 4.3 Data Visualization
Class distribution shows approximately 160 training images and 40 testing images per class, ensuring a balanced representation for categorical cross-entropy loss.
### 4.4 Data Challenges
Varied lighting conditions in field photography (occlusion, blur, and shadows) were addressed through heavy data augmentation and EXIF normalization.

---

## 5. Data Preprocessing
### 5.1 Data Cleaning
Images with extreme blur or unrelated objects were filtered. EXIF orientation data was corrected using `ImageOps.exif_transpose`.
### 5.2 Data Transformation
Resizing to 256×256 pixels followed by a CenterCrop to 224×224. Normalization was applied using ImageNet means: `[0.485, 0.456, 0.406]` and std: `[0.229, 0.224, 0.225]`.
### 5.3 Feature Selection / Engineering
For the RAG engine, LlamaIndex `TokenTextSplitter` was used to create 500-token chunks with 50-token overlaps to maintain context between agricultural documents.
### 5.4 Data Splitting
- **Training Set (80%):** 10,400 images.
- **Test Set (20%):** 2,600 images.

---

## 6. Proposed Methodology
### 6.1 System Architecture
The architecture comprises a **Streamlit Frontend** and a **FastAPI Backend**. Central to the AI logic is the **Parallel AI Orchestrator**, which triggers 7 concurrent LLM agents:
1. Farm Overview, 2. Disease Detection, 3. Weather Analysis, 4. Soil/Irrigation, 5. Yield, 6. Market, 7. User Chat.
### 6.2 Algorithm Selection
- **Gemini 2.0 Flash:** Chosen for ultra-low latency and superior JSON structure handling.
- **EfficientNet_B0:** Balanced complexity and accuracy for mobile-ready inference.
- **FAISS:** Used for $O(log n)$ retrieval speeds in RAG.
### 6.3 Machine Learning Models Used
- **Vision:** EfficientNet_B0 (Local) + Gemini Vision (Cloud Fallback).
- **LLM:** Mistral 7B (Fine-tuned via LoRA) for specialized advisory.
- **RAG:** SentenceTransformers (all-MiniLM-L6-v2).
### 6.4 Model Training Process
Training was conducted for 50 epochs using the Adam optimizer and a learning rate of $1 \times 10^{-4}$.
### 6.5 Hyperparameter Tuning
Learning rate scheduling and Early Stopping were implemented to prevent overfitting on the 65-class dataset.

---

## 7. System Implementation
### 7.1 Development Environment
Python 3.10+, PyTorch 2.0+, FastAPI, and Streamlit.
### 7.2 Software Tools
- IDE: VS Code
- Cloud: Google Generative AI Python SDK
- Vector DB: FAISS-CPU
### 7.3 System Workflow
User Input (Voice/Image) → FastAPI Endpoint → Parallel Agent Invocations → RAG Search → Result Aggregation → Multilingual Response.
### 7.4 Algorithm Implementation
```python
# Parallel Execution Algorithm
results = await asyncio.gather(
    agent_farm.analyze(),
    agent_disease.analyze(),
    agent_weather.analyze(),
    # ... other agents
)
```

---

## 8. Experimental Setup
### 8.1 Hardware Configuration
- **Processor:** Intel Core i7-11th Gen
- **RAM:** 16GB DDR4
- **GPU:** NVIDIA RTX 3050 (4GB VRAM)
### 8.2 Software Configuration
`torch==2.0.1`, `fastapi==0.100.0`, `google-generativeai==0.8.0`.
### 8.3 Evaluation Metrics
- **Accuracy:** Top-1 classification accuracy.
- **P95 Latency:** Time taken for full 7-module advisory.
- **WER:** Word Error Rate for Kannada/Hindi voice transcription.

---

## 9. Results and Analysis
### 9.1 Model Performance
| Model | Accuracy | Latency |
|-------|----------|---------|
| EfficientNet_B0 | 87.2% | 120ms |
| Gemini 2.0 Flash | 92.4% | 1.8s |
### 9.2 Confusion Matrix
The model shows high precision for distinct crops (Sugarcane vs. Paddy) but slight confusion between similar varieties like Golden vs. Fuji Apples.
### 9.3 Performance Graphs
Accuracy vs. Epoch shows stabilization around epoch 42, indicating successful convergence.
### 9.4 Comparison with Existing Models
Compared to sequential calls (18s), the parallel AgriAdvisor Pro architecture achieves results in 4.2s (76.6% improvement).

---

## 10. Discussion
The results demonstrate that parallelized LLM agents can provide holistic advisory without the performance penalties usually found in multi-agent systems. The use of a "Physics-based NDVI formula" from weather data removes the cost barrier of satellite imagery for daily health monitoring.

---

## 11. Applications
- **Disease Alerting:** Real-time notifications for village clusters.
- **Market Intelligence:** Helping farmers time their harvest based on ROI projections.
- **Voice Helpdesks:** Automated vernacular support for NGOs.

---

## 12. Limitations
- **Internet Dependency:** High-fidelity vision requires stable 4G/5G.
- **Regional Data:** Market prices currently prioritize Karnataka APMC benchmarks.

---

## 13. Conclusion
AgriAdvisor Pro v4.0 successfully bridges the gap between AI research and agricultural practice. By integrating multimodal inputs and parallel processing, the system provides a scalable model for digital extension services.

---

## 14. Future Work
Integration of **Edge AI** (running quantized models entirely offline on mobile) and expanding to the **Internet of Things (IoT)** for direct soil sensor data ingestion.

---

## 15. References
1. Vaswani, A., et al. (2017). "Attention Is All You Need." NeurIPS.
2. Tan, M., & Le, Q. V. (2019). "EfficientNet: Rethinking Model Scaling for Convolutional Neural Networks." ICML.
3. Google (2024). "Gemini 2.0 Model Card."

---

## 16. Appendices
- **Appendix A:** `llm_orchestrator.py` Source Code (Abridged)
- **Appendix B:** Plotly yield trend visualizations.
- **Appendix C:** 65-Class label mapping.
