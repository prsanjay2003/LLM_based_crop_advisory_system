"""
streamlit_app.py
-----------------
Main Streamlit front-end for AgriAdvisor Pro v4.0

Goals:
- 100% Python, mobile-first responsive layout (Streamlit + CSS hacks).
- Dark/Light theme toggle (in addition to Streamlit theme).
- Multi-language UI (English / Kannada / Hindi).
- PWA-friendly structure (within Streamlit constraints) with offline messaging.
- Entry point for multi-page app: dashboard + advisor + market + analytics + community.

This file focuses on layout, UX, and wiring to backend APIs (to be implemented in api/main.py).
"""

from __future__ import annotations
from dotenv import load_dotenv
load_dotenv()
import os
os.environ["TF_USE_LEGACY_KERAS"] = "1"  # Fix for Keras 3 compatibility with Transformers

import os
from dataclasses import dataclass
from typing import Optional

try:
    import pydeck as pdk
except ImportError:  # pragma: no cover
    pdk = None  # type: ignore
import requests
import streamlit as st

from utils import get_weather, render_sidebar_chatbot, apply_custom_styles, get_secret, get_market_data, transcribe_audio, text_to_speech, get_agri_bot_response
from data import KARNATAKA_DATA, ALL_CROPS

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------


API_BASE_URL = os.getenv("AGRIADVISOR_API_BASE_URL", "http://localhost:8000")


@dataclass
class UIConfig:
    min_width: int = 320
    max_width: int = 1440
    default_language: str = "en"
    supported_languages: tuple[str, ...] = ("en", "kn", "hi")


UI = UIConfig()


# ---------------------------------------------------------------------------
# Theming, localization helpers
# ---------------------------------------------------------------------------


def init_session_state() -> None:
    if "theme" not in st.session_state:
        st.session_state.theme = "auto"  # auto | light | dark
    if "language" not in st.session_state:
        st.session_state.language = UI.default_language


def apply_responsive_layout() -> None:
    """Inject custom CSS for mobile-first, PWA-like behavior."""
    apply_custom_styles()
    


def translate_label(en: str, kn: str, hi: str) -> str:
    lang = st.session_state.get("language", "en")
    if lang == "kn":
        return kn
    if lang == "hi":
        return hi
    return en


# ---------------------------------------------------------------------------
# Backend API helpers (to be backed by FastAPI)
# ---------------------------------------------------------------------------


def fetch_health() -> Optional[dict]:
    try:
        resp = requests.get(f"{API_BASE_URL}/health", timeout=3)
        if resp.ok:
            return resp.json()
    except Exception:
        return None
    return None


def fetch_ndvi_summary(location: str, lat: float, lon: float) -> Optional[dict]:
    """Placeholder for NDVI + forecast API with coordinates."""
    try:
        resp = requests.get(
            f"{API_BASE_URL}/ndvi-summary",
            params={"location": location, "lat": lat, "lon": lon},
            timeout=5,
        )
        if resp.ok:
            return resp.json()
    except Exception:
        return None
    return None


# ---------------------------------------------------------------------------
# UI sections
# ---------------------------------------------------------------------------



def render_header() -> None:
    # --- HEADER ROW (Aligned Left, Inputs & Deploy Right) ---
    c_title, c_anim, c_lang, c_dep = st.columns([3, 1, 1, 1])
    
    with c_title:
        st.markdown(
            """
            <div style='text-align: left; padding-top: 0.5rem;' class='animate-fade-in'>
                <h2 style='font-size: 2.2rem; margin-bottom: 0px;'>🌾 AgriAdvisor Pro</h2>
                <p style='font-size: 1rem; font-weight: 500; margin-top: -5px; opacity: 0.8;'>
                    Advanced AI Precision Farming System
                </p>
            </div>
            """, 
            unsafe_allow_html=True
        )
    
    with c_anim:
        # 3D Welcome Animation
        from utils import render_lottie_animation
        render_lottie_animation("https://assets5.lottiefiles.com/packages/lf20_5njp3vgg.json", height=100)

    with c_lang:
        st.markdown("<div style='height: 25px'></div>", unsafe_allow_html=True)
        # Language switcher
        lang = st.selectbox(
            "Language",
            options=UI.supported_languages,
            format_func=lambda v: {"en": "English", "kn": "ಕನ್ನಡ", "hi": "हिन्दी"}[v],
            index=UI.supported_languages.index(st.session_state.get("language", UI.default_language)),
            label_visibility="collapsed",
            key="lang_select_top"
        )
        st.session_state.language = lang

    with c_dep:
        st.markdown("<div style='height: 25px'></div>", unsafe_allow_html=True)
        st.button("Deploy", key="deploy_btn_global", use_container_width=True)

    st.markdown("<hr style='margin: 0.5rem 0 1.5rem 0; opacity: 0.1;'>", unsafe_allow_html=True)
        
    # Sidebar Navigation is now handled globally via render_sidebar_chatbot() 
    # called in main()
    pass


def render_dashboard() -> None:
    st.markdown("### 🏡 Farm Overview")
    
    # --- MAIN INPUT CARD ---
    with st.container():
        st.markdown("<div class='ag-card'>", unsafe_allow_html=True)
        col_loc, col_crop = st.columns(2)
        with col_loc:
            from data import KARNATAKA_DATA, ALL_CROPS
            
            # 1. District Selection
            dist_options = sorted(list(KARNATAKA_DATA.keys()))
            def_dist_index = dist_options.index("Mandya") if "Mandya" in dist_options else 0
            
            selected_district = st.selectbox(
                translate_label("Select District", "ಜಿಲ್ಲೆ ಆರಿಸಿ", "ज़िला चुनें"),
                options=dist_options,
                index=def_dist_index,
                key="dist_select_main"
            )
            district_data = KARNATAKA_DATA[selected_district]
            
            # 2. Village Selection
            selected_village = st.selectbox(
                translate_label("Select Village", "ಗ್ರಾಮ ಆರಿಸಿ", "गाँव चुनें"),
                options=sorted(district_data['villages']),
            )
            
        with col_crop:
            # 3. Crop Selection
            def_crop_index = ALL_CROPS.index("Paddy (Rice)") if "Paddy (Rice)" in ALL_CROPS else 0
            selected_crop = st.selectbox(
                translate_label("Select Main Crop", "ಮುಖ್ಯ ಬೆಳೆ", "मुख्य फसल"),
                options=ALL_CROPS,
                index=def_crop_index
            )
            
            # Save to Global Session State
            st.session_state['shared_district'] = selected_district
            st.session_state['shared_crop'] = selected_crop
            
            # Ensure we fetch the Lat/Lon from the dictionary and save it too
            if selected_district in KARNATAKA_DATA:
                st.session_state['shared_lat'] = KARNATAKA_DATA[selected_district]['lat']
                st.session_state['shared_lon'] = KARNATAKA_DATA[selected_district]['lon']

        st.markdown("</div>", unsafe_allow_html=True)

    # --- MAP & WEATHER ---
    col_map, col_details = st.columns([1.5, 1])
    
    with col_map:
        st.markdown(f"**📍 {translate_label('Live Farm Map', 'ತೋಟದ ನಕ್ಷೆ', 'खेत का नक्शा')}**")
        import pandas as pd
        map_df = pd.DataFrame({'lat': [district_data['lat']], 'lon': [district_data['lon']]})
        st.map(map_df, zoom=10)
        
    with col_details:
         # NDVI Card
        from utils import calculate_ndvi, get_weather, get_agri_insights
        weather_data = get_weather(district_data['lat'], district_data['lon'])
        
        # Defaults
        cur_temp = 30
        cur_hum = 50
        cur_rain = 0
        if weather_data:
            cur_temp = weather_data['temp']
            cur_hum = weather_data['humidity']
            cur_rain = weather_data.get('rain_last_3h', 0)
        
        calc_ndvi = calculate_ndvi(selected_crop, cur_temp, cur_hum, cur_rain)
        
        st.metric(
            label="Vegetation Health (NDVI)",
            value=f"{calc_ndvi}",
            delta="Healthy" if calc_ndvi > 0.6 else "Needs Attention"
        )
        
        # Micro Weather Card
        st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
        st.markdown(f"**⛅ {translate_label('Micro-Weather', 'ಹವಾಮಾನ', 'मौसम')}**")
        
        w_col1, w_col2 = st.columns(2)
        w_col1.metric("Temp", f"{cur_temp}°C")
        w_col2.metric("Rain", f"{cur_rain}mm")
        
        st.caption(f"Condition: {weather_data.get('description', 'Clear') if weather_data else 'Clear'}")

    # --- INSIGHTS ---
    st.divider()
    
    # Header with Animation
    col_i_h, col_i_a = st.columns([4, 1])
    with col_i_h:
        st.markdown(f"### 💡 {translate_label('Daily AI Insights', 'AI ಸಲಹೆಗಳು', 'AI सुझाव')}")
    with col_i_a:
        from utils import render_lottie_animation
        # Lightbulb / Idea Animation
        render_lottie_animation("https://assets4.lottiefiles.com/packages/lf20_w51pcehl.json", height=60)
    
    insights = get_agri_insights(selected_crop, cur_temp, cur_hum, cur_rain, calc_ndvi)
    
    i1, i2, i3 = st.columns(3)
    i1.metric("Yield Forecast", insights['yield'], delta="AI Prediction")
    i2.metric("Water Plan", insights['water'], delta_color="off")
    i3.metric("Nutrient Plan", insights['fertilizer'], delta_color="off")
    
    return f"Location: {selected_district}, Crop: {selected_crop}, Weather: {cur_temp}C"

def render_voice_bubble(context=None) -> None:
    from streamlit_mic_recorder import mic_recorder
    
    # Floating Action Button Style for Voice
    st.markdown("---")
    
    # Centered Voice Interactions
    col_v = st.columns([1, 4, 1])
    with col_v[1]:
        st.markdown(
            f"""
            <div style='text-align: center; background: #ffffff; padding: 1.5rem; border-radius: 20px; border: 1px solid #e2e8f0; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05);'>
                <h3 style='margin:0; color: #2C5F2D;'>🎙️ {translate_label('Ask AI Agri-Bot', 'ಕೃಷಿ-ಬಾಟ್ ಕೇಳಿ', 'AI कृषि-बॉट से पूछें')}</h3>
                <p style='color:#64748b; font-size:0.9rem;'>Speak in Kannada, Hindi or English</p>
            </div>
            """, 
            unsafe_allow_html=True
        )
        
        # Language Selector for Recognition
        lang_options = {"English": "en-IN", "Hindi": "hi-IN", "Kannada": "kn-IN"}
        selected_lang_name = st.selectbox("Speech Language", list(lang_options.keys()), index=0, key="voice_lang_select")
        selected_code = lang_options[selected_lang_name]

        c_mic, c_res = st.columns([1, 3])
        with c_mic:
            st.markdown("<br>", unsafe_allow_html=True)
            audio = mic_recorder(start_prompt="🔴 Tap to Speak", stop_prompt="⬛ Stop", just_once=True, key="my_recorder")
            
        with c_res:
            if audio and audio['bytes']:
                if len(audio['bytes']) < 100:
                    st.error("Audio was too short. Please speak closer to the mic.")
                else:
                    st.info("Processing Voice...")
                    text = transcribe_audio(audio['bytes'], language=selected_code)
                    if text:
                        st.toast(f"Heard: {text}")
                        st.success(f"You: {text}")
                        with st.spinner("AI Generating Response..."):
                            lang = st.session_state.get("language", "en")
                            response_text = get_agri_bot_response([], text, context=context, language=lang)
                        
                        if response_text:
                            st.markdown(f"**Agri-Bot:** {response_text}")
                            tts_lang = lang if lang in ['en', 'kn', 'hi'] else 'en'
                            audio_bytes = text_to_speech(response_text, lang=tts_lang)
                            if audio_bytes:
                                st.audio(audio_bytes, format="audio/mp3", autoplay=True)
                    else:
                        st.error("Audio was silent or unclear. Please check your mic and try again.")

def render_status_bar():
    pass # Deprecated in V3 for cleaner look

# ... (Main function follows)

def main() -> None:
    st.set_page_config(page_title="AgriAdvisor Pro", page_icon="🌾", layout="wide", initial_sidebar_state="expanded")
    init_session_state()
    apply_responsive_layout()
    
    render_header()
    context_str = render_dashboard()
    
    lang = st.session_state.get("language", "en")
    render_sidebar_chatbot(context=context_str, language=lang)
    render_voice_bubble(context=context_str)

if __name__ == "__main__":
    main()
