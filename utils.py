# utils.py - Enhanced with vibrant styling
import os
import base64
import requests
from dotenv import load_dotenv
load_dotenv()
import streamlit as st
import io
import threading

def _get_genai():
    import google.generativeai as genai
    api_key = get_secret("GEMINI_API_KEY")
    if api_key:
        genai.configure(api_key=api_key)
    return genai

@st.cache_data
def get_base64_of_bin_file(bin_file):
    if not os.path.exists(bin_file):
        return ""
    with open(bin_file, 'rb') as f:
        data = f.read()
    return base64.b64encode(data).decode()

def init_shared_state():
    if "shared_district" not in st.session_state:
        st.session_state.shared_district = "Mandya"
    if "shared_crop" not in st.session_state:
        st.session_state.shared_crop = "mango_mango"
    if "shared_village" not in st.session_state:
        st.session_state.shared_village = "Kyathsandra"
    if "language" not in st.session_state:
        st.session_state.language = "en"
    if "theme" not in st.session_state:
        st.session_state.theme = "auto"

def _configure_genai():
    import google.generativeai as genai
    api_key = get_secret("GEMINI_API_KEY")
    
    if api_key:
        genai.configure(api_key=api_key)
        # Log to terminal for user verification
        print(f"--- [AI INIT] Gemini configured with key: {api_key[:8]}... ---")
    else:
        print("--- [AI INIT] WARNING: No API key found! ---")

CITY_MAPPING = {
    "Bengaluru Rural": "Bengaluru", "Tumakuru": "Tumkur", "Shivamogga": "Shimoga",
    "Ballari": "Bellary", "Kalaburagi": "Gulbarga", "Raichur": "Raichur",
    "Mandya": "Mandya", "Hassan": "Hassan", "Kolar": "Kolar",
    "Mysuru": "Mysore", "Belagavi": "Belgaum", "Vijayapura": "Bijapur"
}

KARNATAKA_MARKETS = {
    "Bengaluru Rural": ["Devanahalli APMC", "Doddaballapura APMC", "Hoskote APMC"],
    "Tumakuru": ["Tumakuru APMC", "Gubbi APMC", "Tiptur APMC"],
    "Mandya": ["Mandya APMC", "Maddur APMC", "Malavalli APMC"],
}

def get_markets(district_name):
    return KARNATAKA_MARKETS.get(district_name, ["Main APMC", "Local Market"])

def get_secret(key):
    value = os.getenv(key)
    if value:
        return value
    try:
        if key in st.secrets:
            return st.secrets[key]
    except Exception:
        pass
    return None

_weather_cache = {}

def get_weather(lat, lon):
    import time
    cache_key = f"{lat:.3f}_{lon:.3f}"
    now = time.time()
    
    if cache_key in _weather_cache:
        c_data, c_time = _weather_cache[cache_key]
        if now - c_time < 1200:
            return c_data

    api_key = get_secret("OPENWEATHER_API_KEY")
    if not api_key:
        return None

    base_url = "https://api.openweathermap.org/data/2.5/weather"
    params = {"lat": lat, "lon": lon, "appid": api_key, "units": "metric"}
    
    try:
        resp = requests.get(base_url, params=params, timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            rain_data = data.get("rain", {})
            rain_last_3h = rain_data.get("3h", rain_data.get("1h", 0))
            
            res = {
                "temp": round(data["main"]["temp"]),
                "humidity": data["main"]["humidity"],
                "clouds": data["clouds"]["all"],
                "rain_last_3h": rain_last_3h,
                "description": data["weather"][0]["description"].capitalize(),
                "icon": data["weather"][0]["icon"],
                "name": data.get("name", "Unknown"),
                "location_found": data.get("name", "Unknown Location")
            }
            _weather_cache[cache_key] = (res, time.time())
            return res
    except Exception as e:
        print(f"Weather API Error: {e}")
    return None

def get_gemini_response(user_input, chat_history, context=None):
    if context is None:
        context = {}
    
    _configure_genai()
    import google.generativeai as genai

    try:
        system_prompt = f"""
        You are 'Agri-Bot', an expert agronomist for Indian farmers.
        Current context: District: {context.get('district', 'Unknown')}, Crop: {context.get('crop', 'Unknown')}.
        Provide practical, localized farming advice concisely.
        """
        
        messages = [{'role': 'user', 'parts': [system_prompt]}]
        for msg in chat_history:
            role = 'user' if msg['role'] == 'user' else 'model'
            messages.append({'role': role, 'parts': [msg['content']]})
        messages.append({'role': 'user', 'parts': [user_input]})

        # Smart model fallback system
        models_to_try = ['gemini-flash-latest', 'gemini-2.0-flash', 'gemini-pro-latest']
        last_error = None

        for model_name in models_to_try:
            try:
                model = genai.GenerativeModel(model_name)
                response = model.generate_content(messages)
                return response.text
            except Exception as e:
                last_error = e
                print(f"--- [RETRY] Model {model_name} failed: {e} ---")
                continue
        
        if last_error:
            raise last_error
            
    except Exception as e:
        err_str = str(e).lower()
        print(f"--- [DEBUG] Gemini API Error: {e} ---") # Log full error to terminal
        if "429" in err_str:
            return f"Too many requests (429). Please wait a moment. [Full Error: {e}]"
        if "401" in err_str or "403" in err_str:
            return f"API Key issue (401/403). Please check your key. [Full Error: {e}]"
        return f"Error: {e}"

def get_gemini_vision_response(image_bytes, prompt):
    """
    Generate a response from Gemini Vision model.
    """
    _configure_genai()
    import google.generativeai as genai
    try:
        # Try prioritized models
        models_to_try = ['gemini-flash-latest', 'gemini-2.0-flash', 'gemini-pro-latest']
        model = None
        for m_name in models_to_try:
            try:
                model = genai.GenerativeModel(m_name)
                break
            except Exception:
                continue
        
        if not model:
            return "Error: AI Vision model not available."

        # Pass image data as parts
        image_parts = [
            {
                "mime_type": "image/jpeg",
                "data": image_bytes
            }
        ]
        
        response = model.generate_content([prompt, image_parts[0]])
        return response.text
    except Exception as e:
        return f"Vision Error: {e}"

def transcribe_audio(audio_bytes, language="en-IN"):
    """
    Transcribe audio bytes to text using Google Speech Recognition.
    """
    try:
        import speech_recognition as sr
        from pydub import AudioSegment
        
        # Load audio data
        audio_segment = AudioSegment.from_file(io.BytesIO(audio_bytes))
        
        # Convert to WAV for SpeechRecognition
        wav_io = io.BytesIO()
        audio_segment.export(wav_io, format="wav")
        wav_io.seek(0)
        
        r = sr.Recognizer()
        with sr.AudioFile(wav_io) as source:
            audio_data = r.record(source)
            text = r.recognize_google(audio_data, language=language)
            return text
    except ImportError:
        return "Error: Speech recognition libraries not installed."
    except Exception as e:
        print(f"Transcription error: {e}")
        return None

def text_to_speech(text, lang="en"):
    """
    Convert text to speech bytes using gTTS.
    """
    try:
        from gtts import gTTS
        tts = gTTS(text=text, lang=lang)
        fp = io.BytesIO()
        tts.write_to_fp(fp)
        return fp.getvalue()
    except ImportError:
        print("Error: gTTS library not installed.")
        return None
    except Exception as e:
        print(f"TTS error: {e}")
        return None

def render_sidebar_chatbot(context=None, language="en"):
    with st.sidebar:
        st.markdown("""
            <div style="
                background: linear-gradient(135deg, #00C853, #00E5FF);
                padding: 1rem;
                border-radius: 16px;
                margin-bottom: 1rem;
                text-align: center;
            ">
                <h3 style="margin:0; color: white;">AI Agri-Bot</h3>
                <p style="margin:0.5rem 0 0 0; font-size: 0.75rem; color: rgba(255,255,255,0.9);">Your 24/7 Farming Assistant</p>
            </div>
        """, unsafe_allow_html=True)
        
        if "messages" not in st.session_state:
            st.session_state.messages = []

        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        if prompt := st.chat_input("Ask about farming..."):
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)

            current_context = {
                "district": st.session_state.get('shared_district', 'Karnataka'),
                "village": st.session_state.get('shared_village', 'Unknown'),
                "crop": st.session_state.get('shared_crop', 'General')
            }

            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    response = get_gemini_response(prompt, st.session_state.messages[:-1], current_context)
                    st.markdown(response)
                    
            st.session_state.messages.append({"role": "assistant", "content": response})

def apply_custom_styles():
    bg_img = get_base64_of_bin_file("background image_compressed.jpg")
    if not bg_img:
        bg_img = get_base64_of_bin_file("background image.jpeg")
    if not bg_img:
        bg_img = get_base64_of_bin_file("background.jpg")
    if not bg_img:
        bg_img = ""
    
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=Poppins:wght@400;500;600;700&display=swap');
        
        :root {{
            --primary: #00C853;
            --primary-dark: #009624;
            --primary-light: #69F0AE;
            --secondary: #FF6D00;
            --secondary-dark: #E65100;
            --accent: #00E5FF;
            --accent-dark: #00B8D4;
            --bg-canvas: #f5f7f5;
            --glass-bg: rgba(255, 255, 255, 0.92);
            --glass-border: rgba(0, 200, 83, 0.25);
            --text-title: #0f172a;
            --text-body: #334155;
        }}

        /* Main App Container */
        .main .block-container {{
            padding-top: 0.5rem !important;
            padding-bottom: 1rem !important;
            max-width: 1400px !important;
        }}

        /* Animated Background */
        .stApp {{
            background: linear-gradient(135deg, #f5f7f5 0%, #e8f0e8 100%);
        }}
        
        /* Enhanced Cards */
        .dashboard-card, .ag-card, .control-card {{
            background: var(--glass-bg);
            backdrop-filter: blur(10px);
            border: 1px solid var(--glass-border);
            border-radius: 20px;
            padding: 1.2rem;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.08);
            margin-bottom: 1rem;
            transition: all 0.3s ease;
        }}
        
        .dashboard-card:hover {{
            transform: translateY(-2px);
            box-shadow: 0 12px 40px rgba(0, 200, 83, 0.15);
            border-color: var(--primary);
        }}

        /* Metric Cards */
        .metric-card {{
            background: white;
            border-radius: 16px;
            padding: 1rem;
            text-align: center;
            border: 1px solid rgba(0,200,83,0.15);
            transition: all 0.3s ease;
            box-shadow: 0 2px 8px rgba(0,0,0,0.03);
        }}
        
        .metric-card:hover {{
            transform: translateY(-2px);
            box-shadow: 0 8px 20px rgba(0,200,83,0.12);
        }}

        /* Badges */
        .badge-success {{
            background: linear-gradient(135deg, #E8F5E9, #C8E6C9);
            color: #1B5E20;
            padding: 0.3rem 1rem;
            border-radius: 20px;
            font-size: 0.7rem;
            font-weight: 600;
        }}
        
        .badge-warning {{
            background: linear-gradient(135deg, #FFF3E0, #FFE0B2);
            color: #E65100;
            padding: 0.3rem 1rem;
            border-radius: 20px;
            font-size: 0.7rem;
            font-weight: 600;
        }}

        /* Insight Cards */
        .insight-card {{
            background: white;
            border-radius: 16px;
            padding: 1rem;
            margin: 0.5rem 0;
            transition: all 0.3s ease;
        }}
        
        .insight-card:hover {{
            transform: translateX(4px);
        }}

        .primary-border {{
            border-left: 4px solid var(--primary);
            background: linear-gradient(135deg, white, #f8faf8);
        }}

        .secondary-border {{
            border-left: 4px solid var(--secondary);
            background: linear-gradient(135deg, white, #f8faf8);
        }}

        /* Button Styling */
        .stButton > button {{
            background: linear-gradient(135deg, var(--primary), var(--accent)) !important;
            color: white !important;
            border-radius: 12px !important;
            font-weight: 600 !important;
            border: none !important;
            transition: all 0.3s ease !important;
        }}
        
        .stButton > button:hover {{
            transform: translateY(-2px);
            box-shadow: 0 4px 15px rgba(0,200,83,0.4);
        }}

        /* Select Box Styling */
        .stSelectbox > div > div {{
            background: white;
            border-radius: 12px;
            border: 1px solid rgba(0,200,83,0.2);
        }}
        
        .stSelectbox > div > div:hover {{
            border-color: var(--primary);
        }}

        /* Chat Input */
        .stChatInput > div > div > input {{
            border-radius: 30px;
            border: 1px solid rgba(0,200,83,0.3);
            padding: 0.8rem 1.2rem;
        }}
        
        .stChatInput > div > div > input:focus {{
            border-color: var(--primary);
            box-shadow: 0 0 0 2px rgba(0,200,83,0.2);
        }}

        /* Chat Messages */
        [data-testid="stChatMessage"] {{
            background: white;
            border-radius: 16px;
            padding: 0.8rem;
            margin: 0.5rem 0;
            border: 1px solid rgba(0,200,83,0.1);
        }}
        
        [data-testid="stChatMessage"][data-testid="user"] {{
            background: linear-gradient(135deg, #E8F5E9, #C8E6C9);
        }}

        /* Metrics Row */
        [data-testid="column"] {{
            gap: 0.8rem;
        }}

        /* Hide default Streamlit elements */
        header {{ visibility: hidden !important; }}
        #MainMenu {{ visibility: hidden !important; }}
        footer {{ visibility: hidden !important; }}
        
        /* Responsive Design */
        @media (max-width: 768px) {{
            .main .block-container {{
                padding-left: 0.8rem !important;
                padding-right: 0.8rem !important;
            }}
            .dashboard-card, .ag-card {{
                padding: 0.8rem !important;
            }}
            h1 {{ font-size: 1.6rem !important; }}
            h2 {{ font-size: 1.3rem !important; }}
            h3 {{ font-size: 1.1rem !important; }}
        }}

        /* Custom Scrollbar */
        ::-webkit-scrollbar {{
            width: 8px;
            height: 8px;
        }}
        ::-webkit-scrollbar-track {{
            background: #f1f1f1;
            border-radius: 10px;
        }}
        ::-webkit-scrollbar-thumb {{
            background: linear-gradient(135deg, var(--primary), var(--accent));
            border-radius: 10px;
        }}
        ::-webkit-scrollbar-thumb:hover {{
            background: var(--primary-dark);
        }}

        /* Loading Spinner */
        .stSpinner > div {{
            border-color: var(--primary) !important;
        }}
        
        /* Success/Warning/Error Messages */
        .stAlert {{
            border-radius: 12px;
            border-left: 4px solid;
        }}
        
        .stAlert[data-baseweb="notification"] {{
            background: white;
        }}
        
        /* Tabs Styling */
        .stTabs [data-baseweb="tab-list"] {{
            gap: 1rem;
            background: transparent;
        }}
        
        .stTabs [data-baseweb="tab"] {{
            border-radius: 12px;
            padding: 0.5rem 1rem;
            background: white;
            border: 1px solid rgba(0,200,83,0.2);
        }}
        
        .stTabs [aria-selected="true"] {{
            background: linear-gradient(135deg, var(--primary), var(--accent));
            color: white;
            border: none;
        }}
        
        /* Expander Styling */
        .streamlit-expanderHeader {{
            background: white;
            border-radius: 12px;
            border: 1px solid rgba(0,200,83,0.2);
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )

@st.cache_data(ttl=3600)
def fetch_lottie_url(url: str):
    try:
        resp = requests.get(url, timeout=5)
        if resp.ok:
            return resp.json()
    except Exception:
        pass
    return None

def render_lottie_animation(lottie_url="", height=200):
    try:
        from streamlit_lottie import st_lottie
        animation_json = fetch_lottie_url(lottie_url) if lottie_url else None
        if animation_json:
            st_lottie(animation_json, height=height, key=lottie_url)
            return
    except Exception:
        pass
    
    st.markdown(f"""
    <div style="display: flex; align-items: center; justify-content: center; height: {height}px; background: linear-gradient(135deg, rgba(0,200,83,0.1), rgba(0,229,255,0.05)); border-radius: 16px;">
        <span style="font-size: {height // 2}px;">W</span>
    </div>
    """, unsafe_allow_html=True)

@st.cache_data
def calculate_ndvi(crop, temp, hum, rain):
    base = 0.65
    if rain > 5.0: base += 0.12
    if temp > 34: base -= 0.18
    status = "Excellent" if base > 0.72 else ("Good" if base > 0.52 else "Monitoring")
    return round(base, 2), status

def get_agri_insights(crop, temp, hum, rain, ndvi):
    return {
        "water_saving": f"Irrigation adjustment: {15 if rain > 2 else 0}% optimization potential",
        "fert_advice": "Target: Organic NPK + Calcium for fruit setting",
        "yield_estimate": f"{9.2 if ndvi > 0.62 else 6.8} Metric Tons/Ha",
        "risk_level": "Low" if ndvi > 0.55 else "Medium-Action Required"
    }

def get_market_data(location, crop):
    import random
    base_p = 2200 if "Mango" in crop else 1900
    res = {
        "apmc_price_inr_per_kg": (base_p + random.randint(-150, 450)) / 100,
        "trend": "Upward" if random.random() > 0.4 else "Stable",
        "arrival_status": "Heavy" if random.random() > 0.6 else "Moderate"
    }
    return res

def render_footer():
    st.markdown("---") # Simple separator instead of the heavy footer

def render_metric_card(label, value, delta=None, icon="", color="primary"):
    color_val = "var(--primary)" if color == "primary" else "var(--secondary)"
    
    st.markdown(f"""
        <div class='metric-card' style='text-align: center;'>
            <div style='font-size: 2rem;'>{icon}</div>
            <p style='margin:0; font-size: 0.7rem; color: #64748b; text-transform: uppercase; letter-spacing: 0.5px;'>{label}</p>
            <h3 style='margin: 8px 0; font-size: 1.6rem; background: linear-gradient(135deg, {color_val}, {color_val}CC); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>{value}</h3>
            {f"<p style='margin:0; font-size: 0.7rem; color: #00C853;'>{delta}</p>" if delta else ""}
        </div>
    """, unsafe_allow_html=True)

def render_hero_banner(title: str, subtitle: str, height: str = "280px"):
    st.markdown(
        f'''
        <div style="
            width: 100%;
            min-height: {height};
            border-radius: 28px;
            margin-bottom: 2rem;
            padding: 2rem 2.5rem;
            background: linear-gradient(135deg, rgba(0,200,83,0.12), rgba(0,229,255,0.08));
            backdrop-filter: blur(12px);
            border: 1px solid rgba(0,200,83,0.2);
            position: relative;
            overflow: hidden;
        ">
            <div style="position: absolute; top: -50%; right: -10%; width: 300px; height: 300px; background: radial-gradient(circle, rgba(0,200,83,0.15), transparent); border-radius: 50%;"></div>
            <div style="position: absolute; bottom: -30%; left: -5%; width: 200px; height: 200px; background: radial-gradient(circle, rgba(0,229,255,0.1), transparent); border-radius: 50%;"></div>
            <h1 style="
                font-size: 2.8rem;
                font-weight: 800;
                margin: 0;
                background: linear-gradient(135deg, #1B5E20, #00C853, #00E5FF);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                position: relative;
            ">{title}</h1>
            <p style="
                font-size: 1rem;
                color: #475569;
                margin-top: 1rem;
                max-width: 600px;
                line-height: 1.5;
                position: relative;
            ">{subtitle}</p>
        </div>
        ''',
        unsafe_allow_html=True
    )
