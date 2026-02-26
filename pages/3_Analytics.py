"""
pages/analytics.py
------------------
Farm analytics page:
- Yield trends, resource savings, and carbon tracker visualizations.
"""

from __future__ import annotations

import os
from typing import Optional

import plotly.express as px
import requests
import streamlit as st
from utils import render_sidebar_chatbot, apply_custom_styles
from database import get_analytics_data


API_BASE_URL = os.getenv("AGRIADVISOR_API_BASE_URL", "http://localhost:8000")


def _translate_label(en: str, kn: str, hi: str) -> str:
    lang = st.session_state.get("language", "en")
    if lang == "kn":
        return kn
    if lang == "hi":
        return hi
    return en



def get_historical_data(crop: str):
    """
    Simulate historical data based on crop type to show "Wow" factor.
    """
    # Default (Stable Baseline)
    data = {
        "seasons": ["Kharif 2023", "Rabi 2023", "Kharif 2024", "Rabi 2024"],
        "yield_t_ha": [4.2, 4.0, 4.8, 4.9],
        "water_saving_pct": [10, 14, 20, 24],
        "co2_saved_kg": [35, 47, 52, 60]
    }
    
    c = crop.lower()
    
    if "paddy" in c:
        # High water usage context, moderate yield growth
        data["yield_t_ha"] = [5.5, 5.8, 6.2, 6.5] 
        data["water_saving_pct"] = [5, 12, 18, 25] # Starts low, improving
        
    elif "ragi" in c or "millet" in c:
        # The star performer! Huge savings, rapid growth
        data["yield_t_ha"] = [1.5, 1.8, 2.2, 2.8] # Lower tonnage but high growth
        data["water_saving_pct"] = [20, 35, 45, 60] # Massive savings
        
    elif "sugarcane" in c:
        # Very high water consumption traditionally
        data["yield_t_ha"] = [80, 85, 95, 110] # Tons per acre usually, scaled here
        data["water_saving_pct"] = [2, 5, 12, 18] # Harder to save water
        
    return data


# ... (Imports)
from llm_orchestrator import LLMOrchestrator, FarmerContext

# ... (Helper functions range)

def main() -> None:
    st.set_page_config(page_title="AgriAdvisor – Analytics AI", page_icon="📊", layout="wide", initial_sidebar_state="expanded")
    apply_custom_styles()
    render_sidebar_chatbot()
    
    # Retrieve Stored Data
    # Retrieve Stored Data
    target_crop = st.session_state.get('shared_crop', 'All Crops')
    district = st.session_state.get('shared_district', 'Mandya')
    
    st.title(f"Analytics for {target_crop}")
    st.caption(f"Showing AI-driven insights for **{target_crop}** in **{district}**")
           
    # ---------------------------------------------------------
    # MODULE 5: AI YIELD PREDICTION
    # ---------------------------------------------------------
    col_mod5, col_anim5 = st.columns([4, 1])
    with col_mod5:
        st.markdown("#### 🧠 AI Yield Forecast (Module 5)")
    with col_anim5:
        from utils import render_lottie_animation
        render_lottie_animation("https://assets10.lottiefiles.com/packages/lf20_qp1q7mct.json", height=80)
    
    if st.button("Run AI Yield Analysis", type="primary"):
        with st.spinner("AI analyzing soil, weather, and crop factors..."):
            try:
                orch = LLMOrchestrator()
                # Context tailored for yield analysis
                ctx = FarmerContext(
                    crop_type=target_crop,
                    location=district,
                    symptoms_or_image_description=f"Analyze yield potential for {target_crop} in {district} considering current weather trends.",
                    budget_per_acre_inr=10000.0
                )
                report = orch.generate_advice(ctx)
                mod5 = report.module_5_yield_analytics
                
                # Display AI Metrics
                acol1, acol2, acol3 = st.columns(3)
                acol1.metric("Expected Yield", mod5.expected_yield, delta=mod5.yield_change)
                acol2.metric("Key Factor", mod5.key_factor)
                acol3.info(f"**AI Insight:** {report.module_7_chat_response}")
                
            except Exception as e:
                st.error(f"AI Prediction Failed: {e}")

    st.divider()

    # ---------------------------------------------------------
    # HISTORICAL DATA (Charts)
    # ---------------------------------------------------------
    
    # Generate AGR-DIS-CRO-001
    dis_code = district[:3].upper()
    crop_code = target_crop.split()[0][:3].upper() # Take first word, first 3 chars
    farm_id = f"AGR-{dis_code}-{crop_code}-001"
    
    st.text_input("Farm ID", value=farm_id, disabled=True)
    
    # 3. Fetch Dynamic Data
    data = get_historical_data(target_crop)
    
    # Conditional water usage logic as per prompt
    if target_crop == "Sugarcane":
        st.info("💡 High Water Intensity: Sugarcane requires ~2,000mm of water annually. Our AI suggests Drip Irrigation to save 15%.")
    elif target_crop in ["Ragi", "Millet", "Paddy (Rice)"]:
        st.success("💡 Water Efficiency: This crop is responding well to improved soil moisture tracking.")

    seasons = data["seasons"]
    fig_yield = px.line(
        x=seasons,
        y=data["yield_t_ha"],
        markers=True,
        labels={"x": "Season", "y": "Yield (t/ha)"},
        title=_translate_label("Yield trend", "ಉತ್ಪಾದನೆ ಪ್ರವೃತ್ತಿ", "उपज रुझान"),
    )
    # Professional Theme: Primary Green for Yield
    fig_yield.update_traces(line_color="#2E7D32", line_width=4)

    fig_resources = px.bar(
        x=seasons,
        y=data["water_saving_pct"],
        labels={"x": "Season", "y": "Water saving (%)"},
        title=_translate_label("Water saving over seasons", "ಋತುಗಳಲ್ಲಿ ನೀರು ಉಳಿವು", "मौसमों में पानी की बचत"),
    )
    # Professional Theme: Accent Blue for Water
    fig_resources.update_traces(marker_color="#2979FF")

    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(fig_yield, use_container_width=True)
    with col2:
        st.plotly_chart(fig_resources, use_container_width=True)

    st.subheader(_translate_label("Carbon savings", "ಕಾರ್ಬನ್ ಉಳಿವು", "कार्बन बचत"))
    fig_co2 = px.bar(
        x=seasons,
        y=data["co2_saved_kg"],
        labels={"x": "Season", "y": "CO₂ saved (kg)"},
    )
    # Professional Theme: Secondary Gold/Amber for Carbon Credits/Savings
    fig_co2.update_traces(marker_color="#FFB300")
    st.plotly_chart(fig_co2, use_container_width=True)

if __name__ == "__main__":
    main()

