import os
from dotenv import load_dotenv

load_dotenv()
import requests
import streamlit as st

# Mapping for local district names to OpenWeatherMap city names
CITY_MAPPING = {
    "Bengaluru Rural": "Bengaluru",
    "Tumakuru": "Tumkur",
    "Shivamogga": "Shimoga",
    "Ballari": "Bellary",
    "Kalaburagi": "Gulbarga",
    "Raichur": "Raichur",
    "Mandya": "Mandya",
    "Hassan": "Hassan",
    "Kolar": "Kolar",
    "Mysuru": "Mysore",
    "Belagavi": "Belgaum",
    "Vijayapura": "Bijapur"
}

# Karnataka APMC Data
KARNATAKA_MARKETS = {
    "Bengaluru Rural": ["Devanahalli APMC", "Doddaballapura APMC", "Hoskote APMC"],
    "Tumakuru": ["Tumakuru APMC", "Gubbi APMC", "Tiptur APMC", "Kunigal APMC"],
    "Shivamogga": ["Shivamogga Main Market", "Bhadravathers APMC", "Sagar APMC"],
    "Ballari": ["Ballari APMC", "Hospet APMC", "Sandur APMC"],
    "Kalaburagi": ["Kalaburagi APMC", "Sedam APMC", "Chittapur APMC"],
    "Raichur": ["Raichur APMC", "Sindhanur APMC", "Manvi APMC"],
    "Mandya": ["Mandya APMC", "Maddur APMC", "Malavalli APMC", "Pandavapura APMC"],
    "Hassan": ["Hassan APMC", "Arisikere APMC", "Channarayapatna APMC"],
    "Kolar": ["Kolar APMC", "Malur APMC", "Mulbagal APMC", "Bangarapet APMC"],
    "Mysuru": ["Mysuru Bandipalya APMC", "Nanjangud APMC", "Hunsur APMC"],
    "Belagavi": ["Belagavi APMC", "Gokak APMC", "Athani APMC"],
    "Vijayapura": ["Vijayapura APMC", "Indi APMC", "Basavana Bagewadi APMC"]
}

def get_markets(district_name):
    """
    Get list of APMC markets for a given district.
    """
    return KARNATAKA_MARKETS.get(district_name, ["Main APMC", "Local Market"])

def get_secret(key):
    """
    Safely retrieve a secret from st.secrets or os.getenv.
    Prioritizes os.getenv (local .env) to avoid StreamlitSecretNotFoundError locally.
    """
    # 1. Try Environment Variable (Local)
    value = os.getenv(key)
    if value:
        return value
    
    # 2. Try Streamlit Secrets (Cloud) - with safety check
    try:
        # Accessing st.secrets can raise an error if no secrets.toml exists
        if key in st.secrets:
            return st.secrets[key]
    except Exception:
        pass
        
    return None

def get_weather(lat, lon):
    """
    Fetch live weather data from OpenWeatherMap using Lat/Lon.
    This fixes location accuracy issues.
    """
    api_key = get_secret("OPENWEATHER_API_KEY")
    
    # Validation
    if not api_key:
        return None 

    base_url = "https://api.openweathermap.org/data/2.5/weather"
    params = {
        "lat": lat,
        "lon": lon,
        "appid": api_key,
        "units": "metric"
    }
    
    try:
        print(f"DEBUG: Fetching weather for {lat}, {lon} -> {base_url}?lat={lat}&lon={lon}&appid=***")
        resp = requests.get(base_url, params=params, timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            
            # Extract rain (last 3h or 1h) - defaulting to 0 if not present
            rain_data = data.get("rain", {})
            rain_last_3h = rain_data.get("3h", rain_data.get("1h", 0))
            
            return {
                "temp": round(data["main"]["temp"]),
                "humidity": data["main"]["humidity"],
                "clouds": data["clouds"]["all"],
                "rain_last_3h": rain_last_3h,
                "description": data["weather"][0]["description"].capitalize(),
                "icon": data["weather"][0]["icon"],
                "name": data.get("name", "Unknown"),
                "location_found": data.get("name", "Unknown Location")
            }
    except Exception as e:
        print(f"Weather API Error: {e}")
        
    return None

def calculate_ndvi(crop, temp, humidity, rain):
    """
    Calculate NDVI based on agronomic logic.
    Weighted formulas for realistic sensitivity.
    """
    ndvi = 0.75  # Base (Healthy)

    # 1. Heat Penalty (e.g., 35C -> -0.10)
    if temp > 30:
        penalty = (temp - 30) * 0.02
        ndvi -= penalty

    # 2. Dryness Penalty
    # Ragi/Groundnut are drought resistant, so they skip this
    is_drought_resistant = any(c in crop.lower() for c in ["ragi", "groundnut", "millet"])
    
    if humidity < 40 and rain == 0 and not is_drought_resistant:
        ndvi -= 0.10

    # 3. Rain Bonus
    if rain > 2:
        ndvi += 0.05

    # 4. Crop Specific Logic
    # Water lovers suffer more in dry conditions
    if any(c in crop.lower() for c in ["paddy", "sugarcane"]) and rain == 0:
        ndvi -= 0.05

    # 5. Ideal condition boost
    if 24 <= temp <= 30 and humidity > 60:
         ndvi += 0.05

    return round(max(0.3, min(0.9, ndvi)), 2)


def get_agri_insights(crop, temp, humidity, rain, ndvi_value):
    """
    Generate scientific insights based on Rule Matrix.
    """
    # 1. Yield Outlook Logic
    yield_val = "Stable"
    if ndvi_value > 0.75:
        yield_val = "+12% (Excellent Growth)"
    elif ndvi_value < 0.60:
        yield_val = "-15% (Heat/Water Stress)"
    else:
        yield_val = "Normal"

    # 2. Water Saving Logic
    # Logic: (Humidity - 30) / 2
    # Base calculation
    saving_pct = int((humidity - 30) / 2)
    
    # Cap between -50% and +50% for realism
    saving_pct = max(-50, min(50, saving_pct))
    
    if saving_pct >= 0:
        water_saving = f"+{saving_pct}%"
    else:
        water_saving = f"{saving_pct}%" # Returns "-20%"

    # Override for Rain
    if rain > 5:
        water_saving = "100% (Raining)"

    # 3. Fertilizer Logic
    fert_saving = "Optimal Time"
    
    if rain > 10:
        fert_saving = "WAIT (Washout Risk)"
    elif temp > 32:
        fert_saving = "Avoid (Burn Risk)"
    elif humidity < 40 and rain == 0:
        fert_saving = "Wait (Too Dry)"

    return {
        "water": water_saving,
        "yield": yield_val,
        "fertilizer": fert_saving
    }


def get_working_model(api_key):
    """
    Dynamically find a working model from the user's API key.
    Prioritizes gemini-1.5-flash and gemini-pro.
    """
    import google.generativeai as genai
    
    genai.configure(api_key=api_key)
    
    preferred_models = ['gemini-1.5-flash', 'gemini-pro', 'gemini-1.5-pro']
    available_models = []
    
    print("Checking available Gemini models...")
    try:
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                model_name = m.name.replace('models/', '')
                available_models.append(model_name)
                print(f"- Found: {model_name}")
                
        # Check for preferred models first
        for model in preferred_models:
            if model in available_models:
                print(f"Selected Preferred Model: {model}")
                return model
                
        # Fallback to first available
        if available_models:
            print(f"Fallback to first available: {available_models[0]}")
            return available_models[0]
            
    except Exception as e:
        print(f"Error listing models: {e}")
        
    return 'gemini-1.5-flash' # Ultimate fallback

def get_gemini_vision_response(image_bytes, prompt):
    """
    Get response from Gemini. Returns mock advice if no key found.
    """
    import google.generativeai as genai
    import json
    
    # Support both key names
    api_key = get_secret("GEMINI_API_KEY") or get_secret("GOOGLE_API_KEY")
    
    if not api_key:
        # DEMO RESPONSE
        return json.dumps({
            "Diagnosis": "Leaf Blast (Demo)",
            "Cause": "Fungal infection caused by Magnaporthe oryzae, often due to high nitrogen and humidity.",
            "Organic Treatment": "Spray Neem oil (3%) or pseudomonas fluorescens.",
            "Chemical Treatment": "Apply Tricyclazole 75 WP or Isoprothiolane 40 EC."
        })
        
    genai.configure(api_key=api_key)
    # Use smart model selector
    model_name = get_working_model(api_key)
    model = genai.GenerativeModel(model_name)
    
    image_parts = [{"mime_type": "image/jpeg", "data": image_bytes}]
    
    try:
        response = model.generate_content([prompt, image_parts[0]])
        return response.text
    except Exception:
        return json.dumps({"error": "AI Service unavailable in demo mode"})



def get_market_data(location, crop):
    """
    Fetch market data. 
    In a real scenario, this would hit data.gov.in (requires API key) or scrape Agmarknet.
    Here we implement a 'Smart Simulator' that generates realistic prices based on crop and volatility.
    """
    import random
    from datetime import datetime
    
    # Base prices for Karnataka crops (approximate)
    base_prices = {
        "paddy": 28.50,
        "ragi": 35.00,
        "groundnut": 65.00,
        "cotton": 62.00,
        "sugarcane": 3.00, # per kg (3000 per ton)
        "tomato": 15.00
    }
    
    base = base_prices.get(crop.lower(), 25.00)
    
    # Seasonality factor (Randomized day-to-day fluctuation)
    # Use date as seed to make it stable for the day but changing daily
    today_seed = datetime.now().strftime("%Y%m%d")
    random.seed(f"{today_seed}-{location}-{crop}")
    
    fluctuation = random.uniform(-0.15, 0.15) # +/- 15% volatility
    price = base * (1 + fluctuation)
    
    # Transport cost estimation
    dist_map = {"Bengaluru": 2.0, "Mandya": 2.5, "Raichur": 4.0}
    transport = dist_map.get(location.split()[0], 3.0)
    
    return {
        "crop": crop,
        "location": location,
        "apmc_price_inr_per_kg": round(price, 2),
        "recommended_market": f"{location} APMC",
        "transport_cost_inr_per_kg": transport
    }

def get_agri_bot_response(history, user_input, context=None, language="en"):
    """
    Chatbot response. Returns mock chat if no key.
    Accepts 'context' and 'language' to customize the persona.
    """
    # Greeting override
    if user_input.strip().lower() in ["hi", "hello", "namaste"]:
        return "How can I help you?"

    api_key = get_secret("GEMINI_API_KEY") or get_secret("GOOGLE_API_KEY")

    if not api_key:
        return "I am currently in Demo Mode because no Gemini API Key was found. I can tell you that for most crops, maintaining soil organic carbon is key! (Add an API key to chat for real!)"

    from langchain_google_genai import ChatGoogleGenerativeAI
    from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
    
    
    # Direct usage of google.generativeai to avoid LangChain model version issues
    import google.generativeai as genai
    
    genai.configure(api_key=api_key)
    # Use smart model selector
    model_name = get_working_model(api_key)
    model = genai.GenerativeModel(model_name)
    
    # Powerful System Prompt for Agricultural Assistant
    lang_instruction = {
        "en": "Reply in simple English.",
        "kn": "Reply in Kannada (ಕನ್ನಡ) only.",
        "hi": "Reply in Hindi (हिंदी) only."
    }.get(language, "Reply in English.")

    system_instruction = f"""
    You are “AI Agri-Bot”, a farmer-focused chatbot.

    Fixed Context (never change):
    {context if context else "Location: Rural India, Crop: General Farming"}

    Your task:
    - Give a practical farming answer
    - Suggest only ONE best action
    - Warn if farmer is about to make a mistake

    Rules:
    - Simple English (or {lang_instruction})
    - Max 4 lines
    - No scientific terms
    - Supportive tone

    Output:
    Final Answer:
    """
    
    # Construct chat history for the GenerativeModel
    chat = model.start_chat(history=[])
    
    # Send system instruction as the first user message to prime context (Gemini Pro doesn't separate system prompt strictly in URL)
    # But for 'gemini-1.5-flash' we could set system_instruction. For pro, we prepend it.
    
    full_prompt = f"{system_instruction}\n\nUser Question: {user_input}"
    
    try:
        response = chat.send_message(full_prompt)
        return response.text
    except Exception as e:
        print(f"Error with Gemini API: {e}")
        return f"Error: {str(e)} \n\n(Check console for available models)"

def render_sidebar_navigation():
    """Renders the custom navigation links in the sidebar."""
    # Professional Sorted Navigation
    st.page_link("1_🏠_Home_Dashboard.py", label="Home Dashboard", icon="🏠")
    st.page_link("pages/2_📸_Crop_Doctor.py", label="AI Crop Doctor", icon="📸")
    st.page_link("pages/3_📊_Impact_Analytics.py", label="Impact Analytics", icon="📊")
    st.page_link("pages/4_🤝_Farmer_Forum.py", label="Farmer Forum", icon="🤝")
    st.page_link("pages/5_💰_Market_Prices.py", label="Market Strategist", icon="💰")
    st.page_link("pages/6_🗺️_3D_Terrain_View.py", label="3D Terrain View", icon="🗺️")
    st.markdown("<div style='height: 10px'></div>", unsafe_allow_html=True)

def render_sidebar_chatbot(context=None, language="en"):
    """
    Render the AI Agri-Bot and Navigation in the sidebar.
    """
    with st.sidebar:
        # 1. Navigation First
        render_sidebar_navigation()
        
        st.markdown("<hr style='margin: 1rem 0; opacity: 0.1;'>", unsafe_allow_html=True)
        
        # 2. Chatbot Second
        # Blue circle icon + text
        st.markdown("<h3 style='margin-bottom: 0.5rem;'><span style='color: #1a73e8;'>●</span> AI Agri-Bot</h3>", unsafe_allow_html=True)
        
        # Initialize chat history
        if "messages" not in st.session_state:
            st.session_state.messages = []

        # Display chat messages from history on app rerun
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        # React to user input
        if prompt := st.chat_input("Ask about farming..."):
            # Display user message in chat message container
            st.chat_message("user").markdown(prompt)
            # Add user message to chat history
            st.session_state.messages.append({"role": "user", "content": prompt})
            
            with st.spinner("Thinking..."):
                response = get_agri_bot_response(st.session_state.messages[:-1], prompt, context=context, language=language)
            
            # Display assistant response in chat message container
            with st.chat_message("assistant"):
                st.markdown(response)
            # Add assistant response to chat history
            st.session_state.messages.append({"role": "assistant", "content": response})

def apply_custom_styles():
    """
    Inject global 'Professional Agri-Tech' Design System.
    Features: Deep Earthy Tones, Clean Glassmorphism, and Modern Typography.
    """
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@300;400;500;600;700&family=Poppins:wght@300;400;500;600&display=swap');

        :root {
            /* Professional Agri-Tech Palette */
            --primary: #2C5F2D;       /* Deep Forest Green */
            --primary-light: #4CAB5A; /* Vibrant Leaf Green */
            --secondary: #D4A373;     /* Earthy Sand/Gold */
            --accent: #2563EB;        /* Tech Blue for interactions */
            
            --bg-color: #F8F9FA;      /* Ultra Light Grey/White */
            --bg-gradient: linear-gradient(135deg, #F8F9FA 0%, #E8F5E9 100%); /* Subtle Green Tint */
            
            --text-dark: #1E293B;
            --text-gray: #64748B;
            
            --glass: rgba(255, 255, 255, 0.90);
            --glass-border: rgba(255, 255, 255, 0.5);
            --shadow-sm: 0 2px 4px rgba(0,0,0,0.02), 0 1px 2px rgba(0,0,0,0.03);
            --shadow-md: 0 8px 16px -4px rgba(0,0,0,0.05);
            --shadow-lg: 0 12px 32px -8px rgba(44, 95, 45, 0.15); /* Greenish shadow */
        }

        /* ----- BASE LAYOUT ----- */
        .stApp {
            background: var(--bg-gradient);
            background-attachment: fixed;
            font-family: 'Poppins', sans-serif;
            color: var(--text-dark);
        }
        
        /* ----- TYPOGRAPHY ----- */
        h1, h2, h3, h4, .stMetricLabel {
            font-family: 'Montserrat', sans-serif !important;
        }

        h1 {
            color: #1e293b;
            font-weight: 800 !important;
            letter-spacing: -1px;
        }
        
        h2, h3 {
            color: #1e293b;
            font-weight: 700 !important;
        }

        /* ----- FULL WIDTH LAYOUT ----- */
        .stApp {
            max-width: 100% !important;
        }
        
        div.block-container {
            max-width: 100% !important;
            padding: 3.5rem 6rem !important; /* Spacious but focused */
        }

        /* Responsive Mobile Padding */
        @media (max-width: 768px) {
            div.block-container {
                padding: 1.5rem 1.2rem !important;
            }
        }

        /* Global Vertical Spacing between elements */
        div.stVerticalBlock {
            gap: 1.5rem !important;
        }

        /* Global Horizontal Spacing between columns */
        div[data-testid="stHorizontalBlock"] {
            gap: 2rem !important;
        }

        div[data-testid="stMarkdownContainer"] p {
            font-size: 1.05rem;
            line-height: 1.7;
            color: var(--text-dark);
        }

        /* ----- SIDEBAR ----- */
        section[data-testid="stSidebar"] {
            background-color: #ffffff;
            border-right: 1px solid #e2e8f0;
            box-shadow: 2px 0 12px rgba(0,0,0,0.03);
        }
        
        section[data-testid="stSidebar"] div[data-testid="stVerticalBlock"] {
            gap: 0.5rem !important; /* Tighter in sidebar */
        }

        section[data-testid="stSidebar"] .stMarkdown h3 {
            color: #1a73e8;
            border-bottom: none;
            padding: 1.2rem 0 0.5rem 0;
            font-size: 1.15rem;
            font-weight: 700 !important;
        }

        /* ----- NAVIGATION LINKS ----- */
        div[data-testid="stSidebarNav"] { display: none; }
        
        /* Specific Page Link Styling */
        section[data-testid="stSidebar"] .stPageLink a {
            color: #44546a !important;
            font-weight: 500 !important;
            border-radius: 12px !important;
            padding: 12px 16px !important;
            margin: 4px 0 !important;
            border: 1px solid transparent !important;
            background: transparent !important;
            font-size: 0.95rem !important;
            display: flex !important;
            align-items: center !important;
            transition: all 0.2s ease;
        }
        
        section[data-testid="stSidebar"] .stPageLink a:hover {
            background-color: #f8fafc !important;
            border-color: #f1f5f9 !important;
            color: var(--primary) !important;
        }

        /* ----- CARDS & CONTAINERS ----- */
        div[data-testid="stExpander"], div[data-testid="stForm"], .ag-card {
            background: #ffffff !important;
            border: 1px solid #e2e8f0;
            border-radius: 20px !important;
            box-shadow: var(--shadow-sm);
            transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
            padding: 2.2rem !important;
            margin-bottom: 2rem !important;
        }

        div[data-testid="stExpander"]:hover, .ag-card:hover {
            transform: translateY(-8px);
            box-shadow: var(--shadow-lg);
            border-color: var(--primary-light);
        }

        /* ----- METRICS ----- */
        div[data-testid="stMetric"] {
            background: #ffffff !important;
            padding: 1.6rem !important;
            border-radius: 20px !important;
            border: 1px solid #f1f5f9 !important;
            box-shadow: 0 4px 6px -1px rgba(0,0,0,0.03) !important;
            transition: all 0.3s ease;
        }

        div[data-testid="stMetricValue"] {
            font-size: 2.4rem !important;
            font-weight: 700 !important;
            color: #1e293b !important;
        }
        
        div[data-testid="stMetricLabel"] {
            font-size: 0.95rem !important;
            color: #64748b !important;
            font-weight: 600 !important;
            margin-bottom: 8px !important;
        }

        /* ----- BUTTONS ----- */
        .stButton button {
            background: #ff4b4b !important;
            color: white !important;
            border: none !important;
            padding: 0.8rem 2.8rem !important;
            border-radius: 14px !important;
            font-weight: 700 !important;
            box-shadow: 0 6px 16px rgba(255, 75, 75, 0.2);
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            width: auto !important;
        }
        
        .stButton button:hover {
            background: #ff3333 !important;
            transform: translateY(-3px);
            box-shadow: 0 8px 20px rgba(255, 75, 75, 0.3);
        }
        
        .stButton button:active {
            transform: translateY(0);
        }

        /* ----- INPUT FIELDS ----- */
        .stTextInput input, .stSelectbox div[data-baseweb="select"], .stNumberInput input {
            background-color: #ffffff !important;
            border: 1px solid #e2e8f0 !important;
            border-radius: 10px !important;
            color: var(--text-dark) !important;
        }
        
        .stTextInput input:focus, .stSelectbox div[data-baseweb="select"]:hover {
            border-color: var(--primary) !important;
            box-shadow: 0 0 0 3px rgba(44, 95, 45, 0.1) !important;
        }

        /* ----- GLOBAL ANIMATIONS ----- */
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        .animate-fade-in {
            animation: fadeIn 0.6s ease-out;
        }
        
        /* Sidebar Header and Border Styling */
        section[data-testid="stSidebar"] {
            background-color: #ffffff !important;
            border-right: 1px solid #e2e8f0 !important;
        }

        /* HIDE DEFAULT STREAMLIT ELEMENTS */
        [data-testid="stSidebarNav"] {display: none;}
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        </style>
        """,
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
# Voice & Audio Helpers
# ---------------------------------------------------------------------------

def transcribe_audio(audio_bytes, language='en-IN'):
    """
    Transcribe audio bytes (WebM/WAV) to text.
    Uses pydub to convert input to WAV before sending to Google Speech Recognition.
    """
    import speech_recognition as sr
    import io
    import os
    from pydub import AudioSegment
    
    # Force FFmpeg Paths for Windows
    ffmpeg_path = r"C:\ffmpeg\bin\ffmpeg.exe"
    ffprobe_path = r"C:\ffmpeg\bin\ffprobe.exe"
    
    AudioSegment.converter = ffmpeg_path
    AudioSegment.ffmpeg = ffmpeg_path
    AudioSegment.ffprobe = ffprobe_path
    
    # Add to system PATH just in case
    if os.path.exists(r"C:\ffmpeg\bin"):
        os.environ["PATH"] += os.pathsep + r"C:\ffmpeg\bin"
    
    print(f"DEBUG: Received audio bytes: {len(audio_bytes)}")
    
    try:
        # 1. Load audio segments
        audio_segment = AudioSegment.from_file(io.BytesIO(audio_bytes))
        
        # 2. Convert to WAV (required for SpeechRecognition)
        wav_io = io.BytesIO()
        audio_segment.export(wav_io, format="wav")
        wav_io.seek(0)
        
        # 3. Recognize
        r = sr.Recognizer()
        with sr.AudioFile(wav_io) as source:
            # Calibrate for ambient noise
            r.adjust_for_ambient_noise(source, duration=0.5)
            audio_data = r.record(source)
            text = r.recognize_google(audio_data, language=language)
            return text
            
    except Exception as e:
        print(f"Transcription Error ({language}): {e}")
        return None

def text_to_speech(text, lang='en'):
    """
    Convert text to audio bytes using gTTS.
    """
    from gtts import gTTS
    import io
    
    try:
        # Generate speech
        tts = gTTS(text=text, lang=lang)
        
        # Save to memory
        fp = io.BytesIO()
        tts.write_to_fp(fp)
        return fp.getvalue()
    except Exception as e:
        print(f"TTS Error: {e}")
        return None

