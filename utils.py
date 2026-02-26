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

def render_sidebar_chatbot(context=None, language="en"):
    """
    Render beautiful 3D navigation + AI Agri-Bot in the sidebar.
    Single-click navigation with stunning card design.
    """
    with st.sidebar:
        # ── 3D Navigation CSS ──
        st.markdown("""
        <style>
        /* Sidebar background with subtle gradient */
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #f8fdf8 0%, #eef7ee 50%, #e8f5e9 100%) !important;
        }
        
        /* Hide default nav */
        [data-testid="stSidebarNav"] { display: none !important; }
        
        /* 3D Navigation Card Container */
        .nav-header {
            text-align: center;
            padding: 1.2rem 0 0.8rem 0;
        }
        .nav-header h2 {
            font-size: 1.4rem;
            font-weight: 700;
            background: linear-gradient(135deg, #1B5E20 0%, #4CAF50 50%, #2E7D32 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin: 0;
            letter-spacing: -0.5px;
        }
        .nav-header p {
            font-size: 0.75rem;
            color: #78909C;
            margin: 4px 0 0 0;
            letter-spacing: 2px;
            text-transform: uppercase;
        }
        
        /* 3D Nav Buttons */
        section[data-testid="stSidebar"] div[data-testid="stVerticalBlock"] > div:has(> div > button[kind="secondary"]) button {
            background: linear-gradient(145deg, #ffffff 0%, #f5f5f5 100%) !important;
            color: #2E7D32 !important;
            border: 1px solid rgba(46, 125, 50, 0.15) !important;
            border-radius: 14px !important;
            padding: 0.7rem 1rem !important;
            font-weight: 600 !important;
            font-size: 0.95rem !important;
            text-align: left !important;
            width: 100% !important;
            box-shadow: 
                0 4px 6px rgba(46, 125, 50, 0.08),
                0 2px 4px rgba(0, 0, 0, 0.04),
                inset 0 1px 0 rgba(255, 255, 255, 0.9) !important;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
            margin-bottom: 2px !important;
        }
        section[data-testid="stSidebar"] div[data-testid="stVerticalBlock"] > div:has(> div > button[kind="secondary"]) button:hover {
            background: linear-gradient(145deg, #E8F5E9 0%, #C8E6C9 100%) !important;
            transform: translateY(-2px) scale(1.01) !important;
            box-shadow: 
                0 8px 16px rgba(46, 125, 50, 0.15),
                0 4px 8px rgba(0, 0, 0, 0.06),
                inset 0 1px 0 rgba(255, 255, 255, 1) !important;
            border-color: rgba(46, 125, 50, 0.3) !important;
        }
        section[data-testid="stSidebar"] div[data-testid="stVerticalBlock"] > div:has(> div > button[kind="secondary"]) button:active {
            transform: translateY(1px) scale(0.99) !important;
            box-shadow: 
                0 2px 4px rgba(46, 125, 50, 0.1),
                inset 0 2px 4px rgba(0, 0, 0, 0.05) !important;
        }
        
        /* Chatbot section styling */
        .chat-header {
            text-align: center;
            padding: 0.5rem 0;
        }
        .chat-header h3 {
            font-size: 1rem;
            font-weight: 600;
            color: #37474F;
            margin: 0;
        }
        .chat-header .dot {
            display: inline-block;
            width: 8px;
            height: 8px;
            background: #4CAF50;
            border-radius: 50%;
            margin-right: 6px;
            box-shadow: 0 0 6px rgba(76, 175, 80, 0.5);
            animation: pulse-dot 2s infinite;
        }
        @keyframes pulse-dot {
            0%, 100% { box-shadow: 0 0 6px rgba(76, 175, 80, 0.5); }
            50% { box-shadow: 0 0 12px rgba(76, 175, 80, 0.8); }
        }
        </style>
        """, unsafe_allow_html=True)

        # ── Header ──
        st.markdown("""
        <div class="nav-header">
            <h2>🌾 AgriAdvisor</h2>
            <p>Navigation</p>
        </div>
        """, unsafe_allow_html=True)
        
        # ── Navigation Buttons ── (single click = navigate)
        if st.button("🏠  Home Dashboard", key="nav_home", use_container_width=True):
            st.switch_page("1_Home_Page.py")
            
        if st.button("📸  AI Advisor", key="nav_advisor", use_container_width=True):
            st.switch_page("pages/2_Advisor.py")
            
        if st.button("📊  Analytics", key="nav_analytics", use_container_width=True):
            st.switch_page("pages/3_Analytics.py")
            
        if st.button("👥  Community Q&A", key="nav_community", use_container_width=True):
            st.switch_page("pages/4_Community.py")
            
        if st.button("📈  Market Strategist", key="nav_market", use_container_width=True):
            st.switch_page("pages/5_Market.py")

        st.markdown("<br>", unsafe_allow_html=True)
        st.divider()
        
        # ── Chatbot Section ──
        st.markdown("""
        <div class="chat-header">
            <h3><span class="dot"></span> AI Agri-Bot</h3>
        </div>
        """, unsafe_allow_html=True)
        
        # Initialize chat history
        if "messages" not in st.session_state:
            st.session_state.messages = []

        # Display chat messages
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        # React to user input
        if prompt := st.chat_input("Ask about farming..."):
            st.chat_message("user").markdown(prompt)
            st.session_state.messages.append({"role": "user", "content": prompt})
            
            with st.spinner("Thinking..."):
                response = get_agri_bot_response(st.session_state.messages[:-1], prompt, context=context, language=language)
            
            with st.chat_message("assistant"):
                st.markdown(response)
            st.session_state.messages.append({"role": "assistant", "content": response})

def apply_custom_styles():
    """Applies premium green farming theme with 3D effects to ALL pages."""
    st.markdown(
        """
        <style>
        /* =========================================
           🌾 AGRIADVISOR PRO — GREEN FARMING THEME
           ========================================= */
        
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
        
        :root {
            --emerald-50: #ecfdf5;
            --emerald-100: #d1fae5;
            --emerald-200: #a7f3d0;
            --emerald-300: #6ee7b7;
            --emerald-400: #34d399;
            --emerald-500: #10b981;
            --emerald-600: #059669;
            --emerald-700: #047857;
            --emerald-800: #065f46;
            --emerald-900: #064e3b;
            --forest: #1B5E20;
            --leaf: #2E7D32;
            --grass: #4CAF50;
            --lime: #8BC34A;
            --gold: #F9A825;
            --soil: #5D4037;
            --sky: #E3F2FD;
            --text-dark: #1a2e1a;
            --text-mid: #37474F;
            --text-light: #78909C;
            --card-bg: rgba(255, 255, 255, 0.92);
            --shadow-3d: 0 8px 32px rgba(27, 94, 32, 0.12);
            --shadow-hover: 0 12px 40px rgba(27, 94, 32, 0.2);
        }
        
        /* ── Global Font & Background ── */
        html, body, [class*="css"] {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
        }
        
        .main .block-container {
            background: linear-gradient(135deg, #f0fdf4 0%, #ecfdf5 30%, #f0f9ff 70%, #fefce8 100%) !important;
            padding-top: 1rem !important;
        }
        
        /* ── Animated top border ── */
        .main::before {
            content: '';
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            height: 3px;
            background: linear-gradient(90deg, #1B5E20, #4CAF50, #8BC34A, #F9A825, #4CAF50, #1B5E20);
            background-size: 300% 100%;
            animation: gradient-flow 6s ease infinite;
            z-index: 9999;
        }
        @keyframes gradient-flow {
            0% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
        }
        
        /* ── Force Sidebar Always Visible ── */
        section[data-testid="stSidebar"] {
            width: 21rem !important;
            min-width: 21rem !important;
            transform: none !important;
            position: relative !important;
            z-index: 999 !important;
        }
        section[data-testid="stSidebar"] > div {
            width: 21rem !important;
            padding-top: 0.5rem !important;
        }
        button[data-testid="stSidebarCollapseButton"],
        [data-testid="collapsedControl"] {
            display: block !important;
            visibility: visible !important;
        }
        [data-testid="stSidebarNav"] { display: none !important; }
        
        /* ── 3D Metric Cards ── */
        div[data-testid="stMetric"] {
            background: var(--card-bg) !important;
            backdrop-filter: blur(10px) !important;
            padding: 1.2rem !important;
            border-radius: 16px !important;
            border: 1px solid rgba(46, 125, 50, 0.1) !important;
            box-shadow: 
                0 4px 16px rgba(27, 94, 32, 0.08),
                0 2px 4px rgba(0, 0, 0, 0.04),
                inset 0 1px 0 rgba(255, 255, 255, 0.8) !important;
            transition: all 0.35s cubic-bezier(0.4, 0, 0.2, 1) !important;
        }
        div[data-testid="stMetric"]:hover {
            transform: translateY(-4px) !important;
            box-shadow: var(--shadow-hover) !important;
            border-color: rgba(46, 125, 50, 0.25) !important;
        }
        div[data-testid="stMetric"] [data-testid="stMetricLabel"] {
            color: var(--text-mid) !important;
            font-weight: 500 !important;
        }
        div[data-testid="stMetric"] [data-testid="stMetricValue"] {
            color: var(--forest) !important;
            font-weight: 700 !important;
        }
        
        /* ── 3D Buttons (Main Content Only) ── */
        .main .stButton button {
            background: linear-gradient(135deg, #1B5E20 0%, #2E7D32 40%, #4CAF50 100%) !important;
            color: white !important;
            border: none !important;
            border-radius: 12px !important;
            font-weight: 600 !important;
            padding: 0.6rem 1.5rem !important;
            font-size: 0.9rem !important;
            letter-spacing: 0.3px !important;
            box-shadow: 
                0 4px 12px rgba(27, 94, 32, 0.25),
                0 2px 4px rgba(0, 0, 0, 0.1),
                inset 0 1px 0 rgba(255, 255, 255, 0.15) !important;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
        }
        .main .stButton button:hover {
            transform: translateY(-2px) scale(1.02) !important;
            box-shadow: 
                0 8px 24px rgba(27, 94, 32, 0.35),
                0 4px 8px rgba(0, 0, 0, 0.12),
                inset 0 1px 0 rgba(255, 255, 255, 0.2) !important;
        }
        .main .stButton button:active {
            transform: translateY(1px) !important;
        }
        
        /* ── 3D Cards / Containers ── */
        .ag-card, [data-testid="stExpander"] {
            background: var(--card-bg) !important;
            border-radius: 16px !important;
            border: 1px solid rgba(46, 125, 50, 0.08) !important;
            box-shadow: var(--shadow-3d) !important;
            transition: all 0.3s ease !important;
        }
        [data-testid="stExpander"]:hover {
            box-shadow: var(--shadow-hover) !important;
        }
        
        /* ── Selectbox / Input Styling ── */
        .stSelectbox > div > div,
        .stTextInput > div > div > input,
        .stNumberInput > div > div > input,
        .stTextArea textarea {
            border-radius: 10px !important;
            border: 1.5px solid rgba(46, 125, 50, 0.2) !important;
            transition: all 0.25s ease !important;
        }
        .stSelectbox > div > div:focus-within,
        .stTextInput > div > div > input:focus,
        .stTextArea textarea:focus {
            border-color: var(--grass) !important;
            box-shadow: 0 0 0 3px rgba(76, 175, 80, 0.15) !important;
        }
        
        /* ── Tabs Styling ── */
        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
        }
        .stTabs [data-baseweb="tab"] {
            background: var(--card-bg) !important;
            border-radius: 10px !important;
            padding: 8px 16px !important;
            border: 1px solid rgba(46, 125, 50, 0.1) !important;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04) !important;
        }
        .stTabs [aria-selected="true"] {
            background: linear-gradient(135deg, var(--emerald-50), var(--emerald-100)) !important;
            border-color: var(--grass) !important;
        }
        
        /* ── Divider ── */
        hr {
            border-color: rgba(46, 125, 50, 0.1) !important;
        }
        
        /* ── Chat Messages ── */
        .stChatMessage { background: transparent !important; }
        div[data-testid="stChatMessageContent"] {
            background: var(--card-bg) !important;
            border-radius: 14px !important;
            border: 1px solid rgba(46, 125, 50, 0.1) !important;
            padding: 1rem !important;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05) !important;
        }
        
        /* ── Plotly Charts Container ── */
        [data-testid="stPlotlyChart"] {
            background: var(--card-bg) !important;
            border-radius: 16px !important;
            padding: 0.5rem !important;
            box-shadow: 0 4px 16px rgba(27, 94, 32, 0.08) !important;
            border: 1px solid rgba(46, 125, 50, 0.08) !important;
        }
        
        /* ── Headers ── */
        h1, h2, h3 {
            color: var(--forest) !important;
        }
        h1 {
            font-weight: 800 !important;
            letter-spacing: -0.5px !important;
        }
        
        /* ── Info/Success/Warning/Error Boxes ── */
        [data-testid="stAlert"] {
            border-radius: 12px !important;
            border-left-width: 4px !important;
        }
        
        /* ── Fade-in animation ── */
        .animate-fade-in {
            animation: fadeIn 0.6s ease-out;
        }
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        /* ── Hide Streamlit Branding ── */
        [data-testid="stToolbar"] { visibility: hidden !important; }
        [data-testid="stDecoration"] { display: none !important; }
        #MainMenu { visibility: hidden !important; }
        footer { visibility: hidden !important; }
        </style>
        """,
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
# Caching Decorators for Performance
# ---------------------------------------------------------------------------

@st.cache_data(ttl=3600)
def fetch_lottie_url(url: str):
    """Fetch lottie json with caching."""
    try:
        resp = requests.get(url, timeout=5)
        if resp.ok:
            return resp.json()
    except Exception as e:
        print(f"Lottie Fetch Error: {e}")
    return None

def render_lottie_animation(lottie_url="", height=200):
    """
    Render animated farming icon. Falls back to CSS animation if Lottie fails.
    """
    # Try Lottie first
    try:
        from streamlit_lottie import st_lottie
        animation_json = fetch_lottie_url(lottie_url) if lottie_url else None
        if animation_json:
            st_lottie(animation_json, height=height, key=lottie_url)
            return
    except Exception:
        pass
    
    # Beautiful CSS emoji animation fallback
    # Choose icon based on context
    if "market" in lottie_url.lower() or "tthn44" in lottie_url:
        emoji, label = "📈", "Market"
    elif "analyt" in lottie_url.lower() or "qp1q7m" in lottie_url:
        emoji, label = "📊", "Analytics"
    elif "advisor" in lottie_url.lower() or "kuhijl" in lottie_url:
        emoji, label = "🌱", "AI Vision"
    elif "w51pce" in lottie_url:
        emoji, label = "🎙️", "Voice"
    else:
        emoji, label = "🌾", "AgriAdvisor"
    
    st.markdown(f"""
    <div style="
        display: flex;
        align-items: center;
        justify-content: center;
        height: {height}px;
        background: linear-gradient(135deg, rgba(27,94,32,0.06) 0%, rgba(76,175,80,0.08) 50%, rgba(139,195,74,0.06) 100%);
        border-radius: 16px;
        border: 1px solid rgba(46,125,50,0.1);
        overflow: hidden;
        position: relative;
    ">
        <div style="
            font-size: {height // 2}px;
            animation: float-icon 3s ease-in-out infinite;
            filter: drop-shadow(0 4px 8px rgba(27,94,32,0.2));
        ">{emoji}</div>
        <style>
            @keyframes float-icon {{
                0%, 100% {{ transform: translateY(0px) scale(1); }}
                50% {{ transform: translateY(-8px) scale(1.05); }}
            }}
        </style>
    </div>
    """, unsafe_allow_html=True)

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

