"""
pages/advisor.py
----------------
Photo-based AI Advisor (Module 2 of Agri-Bot) focused on vision-based disease detection,
integrated into the larger 7-module system context.
"""

from __future__ import annotations

import io
import os
import json
from typing import Optional

import requests
import streamlit as st
from PIL import Image

from utils import get_gemini_vision_response, render_sidebar_chatbot, apply_custom_styles
from data import ALL_CROPS

def _translate_label(en: str, kn: str, hi: str) -> str:
    lang = st.session_state.get("language", "en")
    if lang == "kn":
        return kn
    if lang == "hi":
        return hi
    return en

def _analyze_image_with_gemini(crop, location, symptoms, image_bytes) -> Optional[dict]:
    """
    Call Gemini Pro Vision. Matches Module 2 output requirement:
    - Disease/Pest name
    - Severity
    - Confidence
    """
    prompt = f"""
    You are 'AI Agri-Bot' (Module 2: Image Detection).
    Crop: {crop}, Location: {location}, Symptoms: {symptoms}.
    
    You are trained on the "Multi-Crop Disease Dataset". 
    Strictly classify the image into one of these 30 classes if relevant:
    
    [Unknown, Healthy] OR:
    - CAULIFLOWER: Black Rot, Bacterial Spot Rot, Downy Mildew
    - BANANA: Bract Mosaic Virus, Cordana, Moko, Panama, Pestalotiopsis, Sigatoka, Yellow Sigatoka, Insect Pest
    - CHILLI: Anthracnose, Leaf Curl, Leaf Spot, Whitefly, Yellowish
    - GROUNDNUT: Early Leaf Spot, Early Rust, Late Leaf Spot, Nutrition Deficiency, Rust
    - RADISH: Black Leaf Spot, Downy Mildew, Flea Beetle, Mosaic
    
    TASK:
    Analyze the image for pests/diseases.
    
    REQUIRED OUTPUT JSON:
    {{
      "module_2_disease_detection": {{
        "detected_issue": "Strict Class Name from list above",
        "severity": "Low / Medium / High",
        "confidence": "e.g. 95%"
      }},
      "module_7_chat_response": "A simple 1-sentence diagnostic summary for the farmer."
    }}
    """
    
    try:
        response_text = get_gemini_vision_response(image_bytes, prompt)
        # Clean up
        if "```json" in response_text:
            response_text = response_text.split("```json")[1].split("```")[0]
        elif "```" in response_text:
             response_text = response_text.split("```")[1].split("```")[0]
             
        data = json.loads(response_text)
        return data
    except Exception as e:
        st.error(f"Error: {e}")
        return None

def main() -> None:
    st.set_page_config(page_title="Agri-Bot: Vision", page_icon="📸", layout="wide", initial_sidebar_state="expanded")
    apply_custom_styles()
    render_sidebar_chatbot()

    col_h, col_an = st.columns([4, 1])
    with col_h:
        st.markdown("### 📸 " + _translate_label("AI Agri-Bot: Image Detector", "AI ಕೃಷಿ-ಬಾಟ್: ಚಿತ್ರ ಪತ್ತೆ", "AI कृषि-बॉट: छवि पहचान"))
        st.caption("Module 2: Upload photo to detect disease, severity, and confidence score.")
    
    with col_an:
        from utils import render_lottie_animation
        # Scanning Animation
        render_lottie_animation("https://assets9.lottiefiles.com/packages/lf20_kuhijlvx.json", height=80)

    col1, col2 = st.columns([1,1])
    
    with col1:
        if "advisor_crop" not in st.session_state:
            st.session_state.advisor_crop = st.session_state.get('shared_crop', ALL_CROPS[0])
        
        if "advisor_location" not in st.session_state:
             st.session_state.advisor_location = st.session_state.get("shared_district", "Rural India")

        crop = st.selectbox("Select Crop", options=ALL_CROPS, key="advisor_crop")
        location = st.text_input("Location", key="advisor_location")
        symptoms = st.text_input("Symptoms (Optional)", "Leaf spots")
        image_file = st.file_uploader("Upload Leaf Image", type=["jpg", "png", "jpeg"])

        if st.button("RUN MODULE 2", type="primary"):
            if not image_file:
                st.error("Please upload an image.")
            else:
                image = Image.open(image_file)
                buf = io.BytesIO()
                image.save(buf, format="JPEG")
                img_bytes = buf.getvalue()
                
                with st.spinner("AI Agri-Bot Analyzing..."):
                    result = _analyze_image_with_gemini(crop, location, symptoms, img_bytes)
                
                if result and "module_2_disease_detection" in result:
                    mod2 = result["module_2_disease_detection"]
                    
                    st.success("Analysis Complete")
                    st.metric("Detected Issue", mod2.get("detected_issue", "Unknown"))
                    
                    c1, c2 = st.columns(2)
                    c1.metric("Severity", mod2.get("severity", "-"))
                    c2.metric("Confidence", mod2.get("confidence", "-"))
                    
                    if "module_7_chat_response" in result:
                        st.info(f"**Agri-Bot Remarks:** {result['module_7_chat_response']}")
                else:
                    st.error("Failed to analyze image.")

if __name__ == "__main__":
    main()
