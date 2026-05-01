# 1_Home_Page.py - Enhanced with vibrant professional UI
"""
streamlit_app.py
-----------------
Main Streamlit front-end for AgriAdvisor Pro v5.0 - Enhanced UI
"""
from __future__ import annotations
from dotenv import load_dotenv
load_dotenv()
import os
import time
from functools import lru_cache

try:
    import pydeck as pdk
except ImportError:
    pdk = None
import requests
import streamlit as st

from utils import get_weather, render_sidebar_chatbot, apply_custom_styles, get_secret, transcribe_audio, text_to_speech, get_gemini_response, render_hero_banner
from data import KARNATAKA_DATA, ALL_CROPS

API_BASE_URL = os.getenv("AGRIADVISOR_API_BASE_URL", "http://localhost:8000")

# Cache expensive operations
@st.cache_data(ttl=3600)
def get_cached_weather(lat, lon):
    return get_weather(lat, lon)

@st.cache_data(ttl=300)
def get_cached_llm_response(prompt_hash):
    pass

def translate_label(en: str, kn: str, hi: str) -> str:
    lang = st.session_state.get("language", "en")
    if lang == "kn":
        return kn
    if lang == "hi":
        return hi
    return en

@st.cache_data(ttl=1800)
def get_live_weather_cached(lat, lon):
    """Cached version of weather fetching"""
    try:
        url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,precipitation,relative_humidity_2m&timezone=auto"
        response = requests.get(url, timeout=5).json()
        temp = response['current']['temperature_2m']
        rain = response['current']['precipitation']
        humidity = response['current']['relative_humidity_2m']
        return float(temp), float(rain), float(humidity)
    except Exception:
        return 30.0, 0.0, 50.0

def calculate_live_ndvi(temp, rain, humidity, crop_key):
    opt_temps = {
        "mango_mango": 32, "banana_mini": 28, "apple_golden": 22, 
        "tomato": 25, "ragi": 34, "sugarcane": 30
    }
    optimal_temp = opt_temps.get(crop_key, 28)
    base_ndvi = 0.80
    temp_stress = abs(temp - optimal_temp) * 0.015
    moisture_bonus = (rain * 0.02) + (humidity * 0.001)
    ndvi = round(base_ndvi - temp_stress + moisture_bonus, 2)
    ndvi = max(0.15, min(0.95, ndvi))
    
    if ndvi >= 0.75: status = "Excellent / Prime Health"
    elif ndvi >= 0.60: status = "Moderate / Manageable"
    elif ndvi >= 0.40: status = "Stressed / Dry"
    else: status = "Critical / Severe Drought"
    
    return ndvi, status

CROP_DATA = {
    "mango_mango": {"opt_temp": 32, "water_need": "Medium", "resilience": 0.8},
    "banana_mini": {"opt_temp": 28, "water_need": "High", "resilience": 0.5},
    "apple_golden": {"opt_temp": 22, "water_need": "Medium", "resilience": 0.4},
    "tomato": {"opt_temp": 25, "water_need": "High", "resilience": 0.3},
    "ragi": {"opt_temp": 34, "water_need": "Low", "resilience": 0.9},
    "sugarcane": {"opt_temp": 30, "water_need": "Very High", "resilience": 0.6},
    "Default": {"opt_temp": 28, "water_need": "Medium", "resilience": 0.5}
}

def get_precision_yield_and_water(temp, rain, crop_key):
    crop = CROP_DATA.get(crop_key, CROP_DATA["Default"])
    opt_temp = crop["opt_temp"]
    temp_diff = abs(temp - opt_temp)
    
    if temp_diff <= 3 and rain >= 5:
        yield_est = "+5% to +10% (Optimal Conditions)"
    elif temp_diff > 5 and crop["resilience"] < 0.6:
        yield_est = f"-{min(25, temp_diff * 4)}% (Severe Heat Stress)"
    elif temp_diff > 5:
        yield_est = f"-{min(10, temp_diff * 2)}% (Moderate Stress)"
    else:
        yield_est = "Stable Expected"

    if rain > 10:
        water = "Natural Rainfall Sufficient. Pause Irrigation."
    elif crop["water_need"] == "High" or crop["water_need"] == "Very High":
        if temp > 33:
            water = "CRITICAL: Maximum drip irrigation required immediately."
        else:
            water = "Standard Heavy Irrigation Schedule."
    elif crop["water_need"] == "Low":
        water = "Minimal watering required. Maintain dry soil cycles."
    else:
        if temp > 34:
            water = "Increase evening watering to combat heat stress."
        else:
            water = "Normal Watering Schedule."

    return yield_est, water

def render_header() -> None:
    st.markdown(
        f"""
        <div style="
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 1rem 2rem;
            background: linear-gradient(135deg, rgba(255,255,255,0.95), rgba(255,255,255,0.88));
            backdrop-filter: blur(20px);
            border-bottom: 2px solid transparent;
            border-image: linear-gradient(135deg, #00C853, #00E5FF, #FF6D00);
            border-image-slice: 1;
            position: sticky;
            top: 0;
            z-index: 999;
            margin-bottom: 2rem;
            border-radius: 0 0 24px 24px;
            box-shadow: 0 8px 32px rgba(0,0,0,0.08);
        ">
            <div style="display: flex; align-items: center; gap: 1rem;">
                <div style="
                    width: 48px; 
                    height: 48px; 
                    background: linear-gradient(135deg, #00C853, #00E5FF);
                    border-radius: 16px; 
                    display: flex; 
                    align-items: center; 
                    justify-content: center; 
                    color: white; 
                    font-weight: 800; 
                    font-size: 1.5rem;
                    box-shadow: 0 4px 15px rgba(0,200,83,0.3);
                ">W</div>
                <div>
                    <h3 style="margin: 0; font-size: 1.3rem; background: linear-gradient(135deg, #1B5E20, #00C853); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">AgriAdvisor <span style="font-weight: 400;">Pro</span></h3>
                    <p style="margin: 0; font-size: 0.7rem; color: #666;">AI-Powered Precision Agriculture</p>
                </div>
            </div>
            <div></div>
        </div>
        """,
        unsafe_allow_html=True
    )
    render_hero_banner(
        translate_label("Precision Farming Intelligence", "ಕೃಷಿಸಲಹೆಗಾರ ಪ್ರೊ", "सटीक खेती बुद्धिमत्ता"),
        translate_label("AI-powered agronomy for sustainable yield optimization with real-time insights.", "ಸುಧಾರಿತ ಎಐ ನಿಖರ ಕೃಷಿ ವ್ಯವಸ್ಥೆ.", "उन्नत एआई सटीक खेती प्रणाली।"),
        height="200px"
    )
    
    # Unified Global Controls Bar
    with st.container(border=True):
        c_loc, c_crop, c_lang, c_status = st.columns([1.2, 1.2, 1, 0.8], gap="medium")
        
        with c_loc:
            dist_options = sorted(list(KARNATAKA_DATA.keys()))
            st.session_state.shared_district = st.selectbox(
                translate_label(" District", "ಜಿಲ್ಲೆ", "ज़िला"),
                options=dist_options,
                index=dist_options.index(st.session_state.shared_district) if st.session_state.shared_district in dist_options else 0,
                key="home_dist_nav"
            )

        with c_crop:
            st.session_state.shared_crop = st.selectbox(
                translate_label(" Core Crop", "ಬೆಳೆ", "फसल"),
                options=ALL_CROPS,
                index=ALL_CROPS.index(st.session_state.shared_crop) if st.session_state.shared_crop in ALL_CROPS else 0,
                key="home_crop_nav"
            )

        with c_lang:
            st.session_state.language = st.selectbox(
                " Language",
                options=("en", "kn", "hi"),
                format_func=lambda v: {"en": "English", "kn": "ಕನ್ನಡ", "hi": "हिन्दी"}[v],
                index=("en", "kn", "hi").index(st.session_state.language) if st.session_state.language in ("en", "kn", "hi") else 0,
                key="lang_nav"
            )

        with c_status:
            st.markdown("""
            <div style='text-align: right; padding-top: 1.8rem;'>
                <span style="
                    background: linear-gradient(135deg, #00C853, #00E5FF);
                    padding: 0.4rem 1rem;
                    border-radius: 12px;
                    color: white;
                    font-weight: 700;
                    font-size: 0.7rem;
                    box-shadow: 0 4px 12px rgba(0,200,83,0.2);
                    display: inline-block;
                    white-space: nowrap;
                ">SYSTEM ACTIVE</span>
            </div>
            """, unsafe_allow_html=True)

def render_dashboard() -> dict:
    district_val = st.session_state.shared_district
    crop_val = st.session_state.shared_crop
    district_data = KARNATAKA_DATA[district_val]
    
    st.session_state['shared_lat'] = district_data['lat']
    st.session_state['shared_lon'] = district_data['lon']
    
    with st.spinner(" Loading real-time weather data..."):
        live_temp, live_rain, live_humidity = get_live_weather_cached(district_data['lat'], district_data['lon'])
    ndvi_val, ndvi_status = calculate_live_ndvi(live_temp, live_rain, live_humidity, crop_val)
    yield_est, water_plan = get_precision_yield_and_water(live_temp, live_rain, crop_val)
    
    # Enhanced Farm Intelligence Hub Section
    st.markdown(f"""
        <div style='
            background: linear-gradient(135deg, rgba(0,200,83,0.08), rgba(0,229,255,0.05));
            border-radius: 24px;
            padding: 1.5rem;
            margin-bottom: 2rem;
            border: 1px solid rgba(0,200,83,0.2);
        '>
            <h3 style='margin:0; display: flex; align-items: center; gap: 10px;'>
                <span style="font-size: 1.8rem;">R</span>
                <span style="background: linear-gradient(135deg, #1B5E20, #00C853); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">{translate_label('Farm Intelligence Hub', 'ಕೃಷಿ ಮಾಹಿತಿ ಕೇಂದ್ರ', 'फार्म इंटेलिजेंस हब')}</span>
            </h3>
            <p style="color: #666; margin-top: 0.5rem;">Real-time satellite telemetry & AI-driven insights for {district_val}</p>
        </div>
    """, unsafe_allow_html=True)
    
    # Enhanced 2-Column Layout with better visuals
    col_map, col_telemetry = st.columns([1, 1.2], gap="large")
    
    with col_map:
        st.markdown(f"""
            <div style='
                background: linear-gradient(135deg, #fff, #f8faf8);
                border-radius: 20px 20px 0 0;
                padding: 1rem 1.2rem;
                border-bottom: 2px solid #00C853;
            '>
                <h4 style='margin:0; display: flex; align-items: center; gap: 8px;'>
                    <span>M</span> {translate_label('Location Preview', 'ಸ್ಥಳದ ಮುನ್ನೋಟ', 'स्थान पूर्वावलोकन')}
                    <span style="font-size: 0.7rem; background: #E8F5E9; padding: 0.2rem 0.6rem; border-radius: 12px; color: #2E7D32;">{district_val}</span>
                </h4>
            </div>
        """, unsafe_allow_html=True)
        
        # Enhanced Map
        import pandas as pd
        map_data = {"lat": [district_data['lat']], "lon": [district_data['lon']]}
        st.map(pd.DataFrame(map_data), zoom=10, use_container_width=True)
        
        st.markdown(f"""
            <div style='
                background: linear-gradient(135deg, #E8F5E9, #C8E6C9);
                border-radius: 0 0 20px 20px;
                padding: 1rem;
                margin-top: -10px;
            '>
                <p style='margin:0; font-size: 0.8rem; font-weight: 600; color: #1B5E20; display: flex; align-items: center; gap: 8px;'>
                    <span>L</span> {translate_label('Daily Action Tip', 'ದೈನಂದಿನ ಸಲಹೆ', 'ದಿನಕ ಸುಜಲ')}
                </p>
                <p style='margin: 5px 0 0 0; font-size: 0.85rem; color: #2E7D32;'>Monitor {crop_val.replace('_', ' ').title()} fields for optimal growth conditions in {district_val}</p>
            </div>
        """, unsafe_allow_html=True)

    with col_telemetry:
        st.markdown(f"""
            <div style='
                background: linear-gradient(135deg, #fff, #f8faf8);
                border-radius: 20px;
                padding: 1rem 1.2rem;
                margin-bottom: 1.5rem;
                border-left: 4px solid #00C853;
            '>
                <h4 style='margin:0; display: flex; align-items: center; gap: 8px;'>
                    <span>S</span> {translate_label('Live Satellite Telemetry', 'ನೈಜ ಸಮಯದ ಉಪಗ್ರಹ ಡೇಟಾ', 'लाइव सैटेलाइट टेलीमेट्री')}
                    <span style="font-size: 0.65rem; background: #E3F2FD; padding: 0.2rem 0.6rem; border-radius: 12px;">Updated Now</span>
                </h4>
            </div>
        """, unsafe_allow_html=True)
        
        # Enhanced Metrics Grid
        m_col1, m_col2 = st.columns(2)
        with m_col1:
            # NDVI Card with gradient
            ndvi_color = "#00C853" if ndvi_val >= 0.7 else "#FF6D00" if ndvi_val >= 0.5 else "#D32F2F"
            st.markdown(f"""
                <div style='
                    background: linear-gradient(135deg, white, #f8faf8);
                    border-radius: 16px;
                    padding: 1rem;
                    margin-bottom: 1rem;
                    border: 1px solid rgba(0,200,83,0.15);
                    box-shadow: 0 2px 8px rgba(0,0,0,0.03);
                '>
                    <p style='margin:0; font-size: 0.75rem; color: #64748b; font-weight: 600;'> Vegetation Index (NDVI)</p>
                    <h2 style='margin: 8px 0; font-size: 2rem; color: {ndvi_color};'>{ndvi_val}</h2>
                    <span style='
                        background: {ndvi_color}15;
                        color: {ndvi_color};
                        padding: 0.2rem 0.8rem;
                        border-radius: 20px;
                        font-size: 0.7rem;
                        font-weight: 600;
                    '>{ndvi_status.split('/')[0]}</span>
                </div>
                <div style='
                    background: linear-gradient(135deg, white, #f8faf8);
                    border-radius: 16px;
                    padding: 1rem;
                    border: 1px solid rgba(0,200,83,0.15);
                '>
                    <p style='margin:0; font-size: 0.75rem; color: #64748b; font-weight: 600;'> Temperature</p>
                    <h2 style='margin: 8px 0; font-size: 2rem; color: #FF6D00;'>{live_temp}°C</h2>
                    <p style='margin:0; font-size: 0.7rem; color: #666;'> Humidity: {live_humidity}%</p>
                </div>
            """, unsafe_allow_html=True)
            
        with m_col2:
            st.markdown(f"""
                <div style='
                    background: linear-gradient(135deg, white, #f8faf8);
                    border-radius: 16px;
                    padding: 1rem;
                    margin-bottom: 1rem;
                    border: 1px solid rgba(0,200,83,0.15);
                '>
                    <p style='margin:0; font-size: 0.75rem; color: #64748b; font-weight: 600;'> Precipitation</p>
                    <h2 style='margin: 8px 0; font-size: 2rem; color: #0284c7;'>{live_rain}mm</h2>
                    <p style='margin:0; font-size: 0.7rem; color: #666;'>Last 24 hours</p>
                </div>
                <div style='
                    background: linear-gradient(135deg, #E8F5E9, #C8E6C9);
                    border-radius: 16px;
                    padding: 1rem;
                    border: 1px solid rgba(0,200,83,0.3);
                '>
                    <p style='margin:0; font-size: 0.75rem; color: #2E7D32; font-weight: 600;'> Stress Level</p>
                    <h2 style='margin: 8px 0; font-size: 1.8rem; color: #00C853;'>LOW</h2>
                    <p style='margin:0; font-size: 0.7rem; color: #2E7D32;'>Optimal Growing Conditions</p>
                </div>
            """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Enhanced Insight Cards
        st.markdown(f"""
            <div style='
                background: linear-gradient(135deg, #E3F2FD, #BBDEFB);
                border-radius: 16px;
                padding: 1rem;
                margin-bottom: 1rem;
                border-left: 4px solid #2196F3;
            '>
                <h5 style='margin:0 0 8px 0; color: #1565C0; display: flex; align-items: center; gap: 8px;'>
                    <span>I</span> Expected Yield Impact
                </h5>
                <p style='margin:0; font-weight: 600; color: #0D47A1;'><strong>{yield_est}</strong></p>
            </div>
            <div style='
                background: linear-gradient(135deg, #E8F5E9, #C8E6C9);
                border-radius: 16px;
                padding: 1rem;
                border-left: 4px solid #00C853;
            '>
                <h5 style='margin:0 0 8px 0; color: #2E7D32; display: flex; align-items: center; gap: 8px;'>
                    <span>W</span> Smart Irrigation Plan
                </h5>
                <p style='margin:0; font-weight: 500; color: #1B5E20;'>{water_plan}</p>
            </div>
        """, unsafe_allow_html=True)

    return {
        "district": district_val, 
        "crop": crop_val, 
        "weather": live_temp,
        "ndvi": ndvi_val,
        "temp": live_temp,
        "rain": live_rain,
        "humidity": live_humidity
    }

def render_voice_bubble(context=None) -> None:
    st.markdown("""
        <div style="
            background: linear-gradient(135deg, rgba(0,200,83,0.08), rgba(0,229,255,0.05));
            border-radius: 20px;
            padding: 1.5rem;
            margin: 2rem 0;
            border: 1px solid rgba(0,200,83,0.2);
        ">
            <h3 style="margin:0 0 0.5rem 0; display: flex; align-items: center; gap: 10px;">
                <span>V</span> Voice Assistant
                <span style="font-size: 0.7rem; background: linear-gradient(135deg, #00C853, #00E5FF); padding: 0.2rem 0.8rem; border-radius: 20px; color: white;">BETA</span>
            </h3>
            <p style="color: #666; margin-bottom: 1rem;">Ask in English, Hindi, or Kannada - Get instant AI responses</p>
        </div>
    """, unsafe_allow_html=True)
    
    lang_options = {"English": "en-IN", "Hindi": "hi-IN", "Kannada": "kn-IN"}
    selected_lang_name = st.selectbox(" Select Speech Language", list(lang_options.keys()), index=0, key="voice_lang_select")
    selected_code = lang_options[selected_lang_name]
    
    col_mic, col_res = st.columns([1, 3])
    with col_mic:
        try:
            from streamlit_mic_recorder import mic_recorder
            audio = mic_recorder(start_prompt=" Speak Now", stop_prompt=" Stop", just_once=True, key="my_recorder")
        except ImportError:
            st.info(" Voice recording feature available in full installation")
            audio = None
            
    with col_res:
        if audio and audio.get('bytes'):
            with st.spinner(" Processing your voice..."):
                text = transcribe_audio(audio['bytes'], language=selected_code)
                if text:
                    st.success(f" You said: {text}")
                    
                    with st.spinner(" Agri-Bot is thinking..."):
                        from utils import get_gemini_response
                        response_text = get_gemini_response(
                            user_input=text, 
                            chat_history=[], 
                            context=context if context else {}
                        )
                    
                    st.info(f" Agri-Bot: {response_text}")
                    
                    audio_bytes = text_to_speech(response_text, lang=selected_code.split('-')[0])
                    if audio_bytes:
                        st.audio(audio_bytes, format='audio/mp3')
                else:
                    st.error(" Could not understand audio. Please try again.")

def main() -> None:
    st.set_page_config(
        page_title="AgriAdvisor Pro | AI Precision Farming", 
        page_icon="", 
        layout="wide", 
        initial_sidebar_state="expanded"
    )
    
    from utils import init_shared_state, render_footer
    init_shared_state()
    apply_custom_styles()
    
    render_header()
    context_dict = render_dashboard()
    
    render_sidebar_chatbot(context=context_dict, language=st.session_state.get("language", "en"))
    render_voice_bubble(context=context_dict)
    
    render_footer()

if __name__ == "__main__":
    import pandas as pd
    main()
