"""
pages/market.py
---------------
Upgraded Market Strategist with Village selection, Smart Standards, and Visual Financial Analysis.
"""

from __future__ import annotations

import streamlit as st
import pandas as pd
import plotly.express as px
from utils import render_sidebar_chatbot, apply_custom_styles
from data import KARNATAKA_DATA, ALL_CROPS

# 1. District -> Markets
MARKET_DATA = {
    "Bagalkote": ["Badami APMC", "Bagalkote APMC", "Mudhol APMC"],
    "Bengaluru Urban": ["Yeshwanthpur APMC", "Binny Mill APMC", "KR Market"],
    "Bengaluru Rural": ["Doddaballapura APMC", "Devanahalli APMC", "Hosakote APMC"],
    "Belagavi": ["Belagavi APMC", "Gokak APMC", "Athani APMC"],
    "Ballari": ["Ballari APMC", "Hospet APMC", "Sandur APMC"],
    "Bidar": ["Bidar APMC", "Bhalki APMC", "Basavakalyan APMC"],
    "Chamarajanagara": ["Chamarajanagara APMC", "Gundlupet APMC"],
    "Chikkaballapura": ["Chikkaballapura APMC", "Chintamani APMC", "Gowribidanur APMC"],
    "Chikkamagaluru": ["Chikkamagaluru APMC", "Kadur APMC", "Tarikere APMC"],
    "Chitradurga": ["Chitradurga APMC", "Hiriyur APMC", "Challakere APMC"],
    "Dakshina Kannada": ["Mangaluru APMC", "Puttur APMC", "Bantwal APMC"],
    "Davanagere": ["Davanagere APMC", "Harihara APMC", "Honnali APMC"],
    "Dharwad": ["Hubballi APMC", "Dharwad APMC", "Kalghatgi APMC"],
    "Gadag": ["Gadag APMC", "Ron APMC", "Naragund APMC"],
    "Hassan": ["Hassan APMC", "Arsikere APMC", "Channarayapatna APMC"],
    "Haveri": ["Haveri APMC", "Ranebennur APMC", "Byadgi APMC"],
    "Kalaburagi": ["Kalaburagi APMC", "Sedam APMC", "Chittapur APMC"],
    "Kodagu": ["Madikeri APMC", "Gonikoppal APMC", "Somwarpet APMC"],
    "Kolar": ["Kolar APMC", "Malur APMC", "Bangarapet APMC"],
    "Koppal": ["Koppal APMC", "Gangavathi APMC", "Kushtagi APMC"],
    "Mandya": ["Mandya APMC", "Maddur APMC", "Pandavapura APMC"],
    "Mysuru": ["Mysuru (Bandipalya) APMC", "Nanjangud APMC", "Hunsur APMC"],
    "Raichur": ["Raichur APMC", "Sindhanur APMC", "Manvi APMC"],
    "Ramanagara": ["Ramanagara APMC", "Channapatna APMC", "Magadi APMC"],
    "Shivamogga": ["Shivamogga APMC", "Bhadravathi APMC", "Sagara APMC"],
    "Tumakuru": ["Tumakuru APMC", "Tiptur APMC", "Gubbi APMC", "Sira APMC"],
    "Udupi": ["Udupi APMC", "Kundapura APMC", "Karkala APMC"],
    "Uttara Kannada": ["Sirsi APMC", "Karwar APMC", "Kumta APMC"],
    "Vijayapura": ["Vijayapura APMC", "Indi APMC", "Basavana Bagewadi APMC"],
    "Yadgir": ["Yadgir APMC", "Shahapur APMC", "Shorapur APMC"]
}

# 2. District -> Villages (Dummy Data for Demo)
VILLAGE_DATA = {
    "Tumakuru": ["Kyathsandra", "Hirehalli", "Urdigere"],
    "Mandya": ["Kestur", "Basaralu", "Shivalli"],
    "Raichur": ["Yeragera", "Gillesugur", "Matmari"],
    "Bidar": ["Janwada", "Kamthana", "Chidri"],
    # Add a fallback for others
    "Default": ["Village A", "Village B", "Village C"]
}

# 3. Crop -> Smart Yield/Cost Estimates
CROP_STANDARDS = {
    "Tomato": {"yield": 15000, "cost": 45000, "price": 15}, 
    "Paddy": {"yield": 2500, "cost": 15000, "price": 22},
    "Sugarcane": {"yield": 45000, "cost": 35000, "price": 3},
    "Ragi": {"yield": 1200, "cost": 8000, "price": 28},
    "Arecanut": {"yield": 800, "cost": 40000, "price": 450},
    "Cotton": {"yield": 1000, "cost": 18000, "price": 60},
    "Coffee": {"yield": 600, "cost": 30000, "price": 200},
    "Maize": {"yield": 3000, "cost": 12000, "price": 18},
    "Potato": {"yield": 10000, "cost": 25000, "price": 12}
}

def get_std_for_crop(crop_name: str):
    """Helper to extract standard data from full crop name like 'Paddy (Rice)'"""
    base_name = crop_name.split(' (')[0] if ' (' in crop_name else crop_name
    return CROP_STANDARDS.get(base_name, {"yield": 2000, "cost": 10000, "price": 10})

def update_estimates():
    """Callback to update yield and cost when crop selection changes."""
    std = get_std_for_crop(st.session_state.market_selected_crop)
    st.session_state.market_yield = std["yield"]
    st.session_state.market_cost = std["cost"]

def main() -> None:
    st.set_page_config(page_title="AgriAdvisor – Market Strategist", page_icon="📈", layout="wide", initial_sidebar_state="expanded")
    apply_custom_styles()
    render_sidebar_chatbot()
    
    if "market_show_results" not in st.session_state:
        st.session_state.market_show_results = False

    # Retrieve Global Data
    global_district = st.session_state.get('shared_district', 'Mandya')
    global_crop = st.session_state.get('shared_crop', 'Paddy (Rice)')

    # Initialize State
    if "market_district" not in st.session_state:
        st.session_state.market_district = st.session_state.get('shared_district', list(MARKET_DATA.keys())[0])
    
    if "market_selected_crop" not in st.session_state:
        st.session_state.market_selected_crop = st.session_state.get('shared_crop', ALL_CROPS[0])

    if "market_yield" not in st.session_state or "market_cost" not in st.session_state:
        std = get_std_for_crop(st.session_state.market_selected_crop)
        st.session_state.market_yield = std["yield"]
        st.session_state.market_cost = std["cost"]

    col_title, col_anim, col_logo = st.columns([3, 1, 1])
    with col_title:
        st.markdown("# 📈 Market Strategist")
        st.caption("Advanced Profit Intelligence & Market Mapping for Karnataka Farmers")
    
    with col_anim:
        from utils import render_lottie_animation
        # Financial Growth / Coin Stacks
        render_lottie_animation("https://assets10.lottiefiles.com/packages/lf20_tthn44.json", height=80)

    col_input, col_results = st.columns([1, 1.5])

    with col_input:
        st.markdown("<div class='ag-card'>", unsafe_allow_html=True)
        st.subheader("Analysis Parameters")
        
        # 1. District
        district = st.selectbox("Select District", options=list(MARKET_DATA.keys()), key="market_district")
        
        # 2. Village
        villages = VILLAGE_DATA.get(district, VILLAGE_DATA["Default"])
        village = st.selectbox("Select Village", options=villages, key="market_village")
        
        # 3. Crop
        st.selectbox("Main Crop", options=ALL_CROPS, key="market_selected_crop", on_change=update_estimates)
        
        # 4. Market
        if "market_selected_market" not in st.session_state:
            st.session_state.market_selected_market = MARKET_DATA.get(district, ["Generic APMC"])[0]
            
        valid_markets = MARKET_DATA.get(district, ["Generic APMC"])
        selected_market = st.selectbox("Select Nearby Market", options=valid_markets, key="market_selected_market")
        
        # 5. Yield
        yield_kg = st.number_input("Estimated Yield (kg/acre)", step=100, key="market_yield")
        
        # 6. Cost
        total_cost = st.number_input("Total Cost per acre (₹)", step=500, key="market_cost")
        
        if st.button("Calculate Financials", use_container_width=True, type="primary"):
            st.session_state.market_show_results = True
        st.markdown("</div>", unsafe_allow_html=True)

    with col_results:
        if st.session_state.market_show_results:
            std = get_std_for_crop(st.session_state.market_selected_crop)
            market_price = std["price"]
            revenue = yield_kg * market_price
            profit = revenue - total_cost
            
            # ROI
            roi = (profit / total_cost * 100) if total_cost > 0 else 0
            
            # --- DIAGRAM (Plotly Bar Chart) ---
            df_chart = pd.DataFrame({
                "Category": ["Total Cost", "Est. Revenue", "Net Profit"],
                "Amount (₹)": [total_cost, revenue, profit]
            })
            
            fig = px.bar(
                df_chart, 
                x="Category", 
                y="Amount (₹)", 
                color="Category",
                # Professional Theme Mapping
                color_discrete_map={
                    "Total Cost": "#C62828",   # Deep Expense Red
                    "Est. Revenue": "#1565C0", # Trusty Revenue Blue
                    "Net Profit": "#2E7D32"    # Profit Green
                },
                title=f"Financial Overview: {st.session_state.market_selected_crop} in {village}"
            )
            
            # Update layout for better aesthetics
            fig.update_layout(
                showlegend=False,
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(family="Poppins", size=14)
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Metric Row
            m_col1, m_col2, m_col3 = st.columns(3)
            m_col1.metric("Est. Revenue", f"₹{int(revenue):,}")
            m_col2.metric("Net Profit", f"₹{int(profit):,}", delta=f"{roi:.1f}% ROI")
            m_col3.metric("Market Price", f"₹{market_price}/kg")
            
            st.divider()
            
            # Advice
            if roi >= 50:
                st.success(f"🚀 **Excellent Opportunity!** Your estimated profit in {village} is exceptionally high. Recommended to proceed with selling at {selected_market}.")
            elif roi >= 20:
                st.info(f"✅ **Healthy Margin.** Your ROI of {roi:.1f}% is solid. It's a favorable time to bring your produce to market.")
            elif roi > 0:
                st.warning(f"⚠️ **Tight Margins.** Profitability is low ({roi:.1f}%). Check if {selected_market} offers better rates for premium grade produce.")
            else:
                st.error(f"🛑 **Loss Alert.** Current cost estimates exceed revenue. Consult the AI Agri-Bot for cost-reduction strategies or wait for price improvements.")
        else:
            st.info("📊 **Ready for Analysis?** Fill in your farm details on the left and click 'Calculate Financials' to view your interactive profit diagram.")

if __name__ == "__main__":
    main()
