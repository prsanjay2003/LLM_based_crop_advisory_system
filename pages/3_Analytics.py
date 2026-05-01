"""pages/analytics.py - Farm analytics with fixed chart layouts"""
from __future__ import annotations

import os
import sys
from pathlib import Path
from dotenv import load_dotenv
load_dotenv()

root_path = str(Path(__file__).resolve().parent.parent)
if root_path not in sys.path:
    sys.path.append(root_path)

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from utils import render_sidebar_chatbot, apply_custom_styles, render_hero_banner

def _translate_label(en: str, kn: str, hi: str) -> str:
    lang = st.session_state.get("language", "en")
    if lang == "kn": return kn
    if lang == "hi": return hi
    return en

def get_historical_data(crop: str):
    """Simulate historical data based on crop type."""
    data = {
        "seasons": ["Kharif 2023", "Rabi 2023", "Kharif 2024", "Rabi 2024"],
        "yield_t_ha": [4.2, 4.0, 4.8, 4.9],
        "water_saving_pct": [10, 14, 20, 24],
        "co2_saved_kg": [35, 47, 52, 60]
    }
    
    c = crop.lower()
    
    if "paddy" in c:
        data["yield_t_ha"] = [5.5, 5.8, 6.2, 6.5] 
        data["water_saving_pct"] = [5, 12, 18, 25]
    elif "ragi" in c or "millet" in c:
        data["yield_t_ha"] = [1.5, 1.8, 2.2, 2.8]
        data["water_saving_pct"] = [20, 35, 45, 60]
    elif "sugarcane" in c:
        data["yield_t_ha"] = [80, 85, 95, 110]
        data["water_saving_pct"] = [2, 5, 12, 18]
        
    return data

def main() -> None:
    st.set_page_config(page_title="Farm Analytics", page_icon="", layout="wide", initial_sidebar_state="expanded")
    
    from utils import _configure_genai, init_shared_state
    init_shared_state()
    _configure_genai()
    apply_custom_styles()
    
    target_crop = st.session_state.get('shared_crop', 'All Crops')
    district = st.session_state.get('shared_district', 'Mandya')
    
    render_hero_banner(
        _translate_label(f"Analytics: {target_crop}", f"{target_crop} ವಿಶ್ಲೇಷಣೆ", f"{target_crop} विश्लेषण"),
        _translate_label(f"AI-driven insights for {district}", f"{district} ಗಾಗಿ AI ಒಳನೋಟಗಳು", f"{district} के लिए AI अंतर्दृष्टि"),
        height="160px"
    )
    
    render_sidebar_chatbot()
    
    dis_code = district[:3].upper()
    crop_code = target_crop.split()[0][:3].upper()
    farm_id = f"AGR-{dis_code}-{crop_code}-001"
    
    st.text_input("Farm ID", value=farm_id, disabled=True)
    
    # KPIs
    st.markdown("###  Core Performance Metrics")
    data = get_historical_data(target_crop)
    avg_yield = sum(data["yield_t_ha"]) / len(data["yield_t_ha"])
    max_saving = max(data["water_saving_pct"])
    total_co2 = sum(data["co2_saved_kg"])
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Avg. Yield", f"{avg_yield:.1f} t/ha", "+12% YoY")
    with col2:
        st.metric("Peak Water Efficiency", f"{max_saving}%", "Max Savings")
    with col3:
        st.metric("Total Carbon Offset", f"{total_co2} kg", "Certified")
    
    st.markdown("---")
    
    # Charts with fixed sizing
    st.markdown("###  Seasonal Trends")
    
    seasons = data["seasons"]
    
    # Yield chart
    fig_yield = go.Figure()
    fig_yield.add_trace(go.Scatter(
        x=seasons, y=data["yield_t_ha"],
        mode='lines+markers',
        name='Yield',
        line=dict(color='#88b04b', width=3),
        marker=dict(size=8, color='#88b04b')
    ))
    fig_yield.update_layout(
        title="Yield Trajectory",
        xaxis_title="Season",
        yaxis_title="Yield (t/ha)",
        template="plotly_white",
        height=350,
        margin=dict(l=40, r=40, t=50, b=40)
    )
    
    # Water savings chart
    fig_water = go.Figure()
    fig_water.add_trace(go.Bar(
        x=seasons, y=data["water_saving_pct"],
        name='Water Saving',
        marker_color='#7a3028',
        opacity=0.8
    ))
    fig_water.update_layout(
        title="Water Conservation",
        xaxis_title="Season",
        yaxis_title="Water Saving (%)",
        template="plotly_white",
        height=350,
        margin=dict(l=40, r=40, t=50, b=40)
    )
    
    chart_col1, chart_col2 = st.columns(2)
    with chart_col1:
        st.plotly_chart(fig_yield, use_container_width=True, config={'responsive': True})
    with chart_col2:
        st.plotly_chart(fig_water, use_container_width=True, config={'responsive': True})
    
    # Carbon chart
    st.markdown("###  Environmental Impact")
    fig_co2 = go.Figure()
    fig_co2.add_trace(go.Scatter(
        x=seasons, y=data["co2_saved_kg"],
        mode='lines',
        name='CO2 Saved',
        fill='tozeroy',
        line=dict(color='#88b04b', width=2),
        fillcolor='rgba(136, 176, 75, 0.2)'
    ))
    fig_co2.update_layout(
        title="Carbon Offset Trajectory",
        xaxis_title="Season",
        yaxis_title="CO2 Saved (kg)",
        template="plotly_white",
        height=350,
        margin=dict(l=40, r=40, t=50, b=40)
    )
    st.plotly_chart(fig_co2, use_container_width=True, config={'responsive': True})
    
    from utils import render_footer
    render_footer()

if __name__ == "__main__":
    main()
