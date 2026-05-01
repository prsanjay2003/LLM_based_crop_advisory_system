"""pages/advisor.py - Photo-based AI Advisor with Fixed Layout"""
from __future__ import annotations

import io
import os
from dotenv import load_dotenv
load_dotenv()
import json
import re
import sys
import streamlit as st
import google.generativeai as genai
from PIL import Image
from pathlib import Path

root_path = str(Path(__file__).resolve().parent.parent)
if root_path not in sys.path:
    sys.path.append(root_path)

from utils import render_sidebar_chatbot, apply_custom_styles, render_hero_banner
from data import ALL_CROPS, KARNATAKA_DATA

if "GEMINI_API_KEY" in st.secrets:
    genai.configure(api_key=st.secrets["GEMINI_API_KEY"])
elif os.getenv("GEMINI_API_KEY"):
    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

def _translate_label(en: str, kn: str, hi: str) -> str:
    lang = st.session_state.get("language", "en")
    if lang == "kn": return kn
    if lang == "hi": return hi
    return en

@st.cache_data(ttl=600)
def _get_diagnosis_cached(image_bytes: bytes):
    """Hidden cached processor for bytes to prevent unnecessary API calls"""
    import google.generativeai as genai
    from PIL import Image
    import io
    
    try:
        img = Image.open(io.BytesIO(image_bytes))
        if img.mode != 'RGB': img = img.convert('RGB')
        img.thumbnail((768, 768)) # Optimized size for Gemini
        
        prompt = """
        Analyze this agricultural image. Identify crop, health status, and provide advice.
        Response MUST be valid JSON:
        {
            "Primary ID": "Common name",
            "Issue": "Healthy / [Specific disease]",
            "Severity": "None/Low/Medium/High",
            "Confidence": "XX%",
            "Remarks": "Actionable advice for the farmer"
        }
        """
        
        try:
            model = genai.GenerativeModel('gemini-flash-latest')
            response = model.generate_content([prompt, img])
        except Exception:
            try:
                model = genai.GenerativeModel('gemini-1.5-flash')
                response = model.generate_content([prompt, img])
            except Exception as e:
                return {"Error": f"AI Link Critical Error: {str(e)}"}
            
        text = response.text
        match = re.search(r'\{.*\}', text, re.DOTALL)
        if match:
            return json.loads(match.group(0))
        return {"Error": "AI response was not in expected format."}
    except Exception as e:
        return {"Error": str(e)}

def get_real_ai_diagnosis(image):
    """Public wrapper that handles hashing and caching"""
    import io
    img_byte_arr = io.BytesIO()
    image.save(img_byte_arr, format='JPEG', quality=85)
    return _get_diagnosis_cached(img_byte_arr.getvalue())

def main() -> None:
    st.set_page_config(
        page_title="AI Crop Advisor", 
        page_icon="", 
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    from utils import init_shared_state
    init_shared_state()
    apply_custom_styles()
    
    render_hero_banner(
        _translate_label("AI Crop Advisor", "ಕೃಷಿ ಸಲಹೆಗಾರ", "AI फसल सलाहकार"),
        _translate_label("Powered by Google Gemini Vision AI", "Google Gemini AI ನಿಂದ ಚಾಲಿತ", "Google Gemini AI द्वारा संचालित"),
        height="140px"
    )
    
    render_sidebar_chatbot()

    # Main content area with proper spacing
    st.markdown("---")
    
    # Two column layout with better proportions
    col_left, col_right = st.columns([0.9, 1.1], gap="large")
    
    # ==================== LEFT COLUMN ====================
    with col_left:
        st.markdown("<h3 style='margin-top: 0; margin-bottom: 1.5rem;'>Analysis Configuration</h3>", unsafe_allow_html=True)
        
        # Crop Selection Card
        with st.container(border=True):
            st.markdown("#### Crop Information")
            
            crop = st.selectbox(
                "Select Target Crop", 
                options=ALL_CROPS, 
                index=ALL_CROPS.index(st.session_state.shared_crop) if st.session_state.shared_crop in ALL_CROPS else 0,
                key="adv_crop_select"
            )
            st.session_state.shared_crop = crop
            
            dist_options = sorted(list(KARNATAKA_DATA.keys()))
            district = st.selectbox(
                "Select Location", 
                options=dist_options, 
                index=dist_options.index(st.session_state.shared_district) if st.session_state.shared_district in dist_options else 0,
                key="adv_dist_select"
            )
            st.session_state.shared_district = district
        
        # Image Upload Card
        with st.container(border=True):
            st.markdown("#### Image Upload")
            
            uploaded_file = st.file_uploader(
                "Upload a photo of your crop or fruit",
                type=["jpg", "png", "jpeg"]
            )
            
            if uploaded_file:
                # Display uploaded image with caption
                st.markdown('<div class="image-preview-container">', unsafe_allow_html=True)
                st.image(uploaded_file, caption=" Uploaded Image", use_container_width=True)
                st.markdown('</div>', unsafe_allow_html=True)
        
        # Analyze Button
        st.markdown('<div class="action-button-container" style="margin-top: 2rem;">', unsafe_allow_html=True)
        analyze_clicked = st.button(
            "Analyze with AI", 
            use_container_width=True, 
            type="primary"
        )
        st.markdown('</div>', unsafe_allow_html=True)
    
    # ==================== RIGHT COLUMN ====================
    with col_right:
        st.markdown("###  Analysis Results")
        
        if analyze_clicked and uploaded_file:
            with st.spinner(" AI is analyzing your image..."):
                image_obj = Image.open(uploaded_file)
                result = get_real_ai_diagnosis(image_obj)
                
                if "Error" in result:
                    st.error(f" {result['Error']}")
                else:
                    # Crop Name Header
                    crop_name = result.get('Primary ID', 'Crop Analysis')
                    st.markdown(f'<div class="result-header"><h2> {crop_name}</h2></div>', unsafe_allow_html=True)
                    
                    # Metrics Row - Using 3 columns for metrics
                    col_metric1, col_metric2, col_metric3 = st.columns(3)
                    
                    with col_metric1:
                        issue = result.get('Issue', 'N/A')
                        issue_color = "#dcfce7" if "healthy" in issue.lower() else "#fee2e2"
                        issue_text_color = "#166534" if "healthy" in issue.lower() else "#991b1b"
                        st.markdown(f'''
                            <div class="metric-card-result">
                                <p class="metric-label">Diagnosis</p>
                                <p class="metric-value" style="color: {issue_text_color}; background: {issue_color}; display: inline-block; padding: 4px 12px; border-radius: 20px; font-size: 0.9rem;">{issue}</p>
                            </div>
                        ''', unsafe_allow_html=True)
                    
                    with col_metric2:
                        severity = result.get('Severity', 'N/A')
                        severity_color = {
                            "None": "#dcfce7", "Low": "#fef9c3", 
                            "Medium": "#fed7aa", "High": "#fee2e2"
                        }.get(severity, "#f3f4f6")
                        st.markdown(f'''
                            <div class="metric-card-result">
                                <p class="metric-label">Severity</p>
                                <p class="metric-value" style="background: {severity_color}; display: inline-block; padding: 4px 12px; border-radius: 20px; font-size: 0.9rem;">{severity}</p>
                            </div>
                        ''', unsafe_allow_html=True)
                    
                    with col_metric3:
                        confidence = result.get('Confidence', 'N/A')
                        st.markdown(f'''
                            <div class="metric-card-result">
                                <p class="metric-label">Confidence</p>
                                <p class="metric-value" style="font-size: 1.4rem; font-weight: 700;">{confidence}</p>
                            </div>
                        ''', unsafe_allow_html=True)
                    
                    # Recommendation Section
                    st.markdown('<div class="recommendation-card">', unsafe_allow_html=True)
                    st.markdown("####  AI Recommendation")
                    remarks = result.get('Remarks', 'No detailed remarks available.')
                    st.markdown(f'<p style="line-height: 1.6; font-size: 1rem;">{remarks}</p>', unsafe_allow_html=True)
                    st.markdown('</div>', unsafe_allow_html=True)
                    
                    # Additional Info
                    with st.expander(" About this analysis"):
                        st.markdown("""
                        **How it works:**
                        - The AI analyzes visual patterns in your uploaded image
                        - It identifies crop type, potential diseases, and overall health
                        - Recommendations are based on agricultural best practices
                        
                        **Note:** For critical cases, always consult with a local agricultural officer.
                        """)
                        
        elif analyze_clicked and not uploaded_file:
            st.warning(" Please upload an image before analyzing.")
        else:
            # Empty state
            st.markdown('''
                <div class="empty-state">
                    <div class="empty-state-icon"></div>
                    <h3>Ready for Analysis</h3>
                    <p>Upload a clear photo of your crop or fruit on the left panel,<br>then click "Analyze with AI" to get instant diagnostics.</p>
                    <p style="font-size: 0.85rem; color: #888;">Supported: Leaf images, fruit photos, plant disease symptoms</p>
                </div>
            ''', unsafe_allow_html=True)
    
    # Custom CSS for Advisor Page
    st.markdown("""
    <style>
    /* Config Cards */
    .config-card {
        background: var(--glass-bg);
        border: 1px solid var(--glass-border);
        border-radius: 20px;
        padding: 1.5rem;
        margin-bottom: 1.5rem;
        backdrop-filter: blur(10px);
    }
    
    .config-card h4 {
        margin-top: 0;
        margin-bottom: 1.2rem;
        color: var(--text-title);
        font-weight: 600;
    }
    
    /* Image Preview */
    .image-preview-container {
        margin-top: 1rem;
        border-radius: 16px;
        overflow: hidden;
        border: 1px solid var(--glass-border);
        max-height: 450px;
        display: flex;
        align-items: center;
        justify-content: center;
        background: rgba(0,0,0,0.02);
    }
    
    .image-preview-container img {
        object-fit: contain;
        max-height: 450px;
        width: 100% !important;
    }
    
    /* Result Header */
    .result-header {
        margin-bottom: 1.5rem;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid var(--primary);
        display: inline-block;
    }
    
    .result-header h2 {
        margin: 0;
        font-size: 1.8rem;
    }
    
    /* Metric Cards for Results */
    .metric-card-result {
        background: white;
        border-radius: 16px;
        padding: 1rem;
        text-align: center;
        border: 1px solid #e2e8f0;
        box-shadow: 0 2px 8px rgba(0,0,0,0.04);
    }
    
    .metric-label {
        font-size: 0.7rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #64748b;
        margin-bottom: 0.5rem;
        font-weight: 600;
    }
    
    .metric-value {
        margin: 0;
        font-weight: 700;
    }
    
    /* Recommendation Card */
    .recommendation-card {
        background: linear-gradient(135deg, #f0f9f0 0%, #ffffff 100%);
        border-left: 4px solid var(--primary);
        border-radius: 16px;
        padding: 1.5rem;
        margin-top: 1.5rem;
    }
    
    .recommendation-card h4 {
        margin-top: 0;
        margin-bottom: 0.8rem;
        color: var(--primary-dark);
    }
    
    /* Empty State */
    .empty-state {
        text-align: center;
        padding: 3rem 2rem;
        background: var(--glass-bg);
        border-radius: 20px;
        border: 1px dashed var(--glass-border);
    }
    
    .empty-state-icon {
        font-size: 4rem;
        margin-bottom: 1rem;
        opacity: 0.6;
    }
    
    .empty-state h3 {
        margin-bottom: 0.5rem;
        color: var(--text-title);
    }
    
    .empty-state p {
        color: var(--text-body);
        opacity: 0.7;
    }
    
    /* Action Button */
    .action-button-container {
        margin-top: 0.5rem;
    }
    
    /* Fix for Streamlit elements */
    .stSelectbox label, .stFileUploader label {
        font-weight: 600 !important;
        margin-bottom: 0.5rem !important;
    }
    
    [data-testid="stFileUploader"] {
        padding: 0.5rem !important;
    }
    
    /* Responsive adjustments */
    @media (max-width: 768px) {
        .config-card {
            padding: 1rem;
        }
        .result-header h2 {
            font-size: 1.4rem;
        }
        .metric-card-result {
            padding: 0.8rem;
        }
        .recommendation-card {
            padding: 1rem;
        }
        .empty-state {
            padding: 2rem 1rem;
        }
        .empty-state-icon {
            font-size: 3rem;
        }
    }
    </style>
    """, unsafe_allow_html=True)
    
    from utils import render_footer
    render_footer()

if __name__ == "__main__":
    main()
