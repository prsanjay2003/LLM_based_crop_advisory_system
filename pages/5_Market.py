"""pages/market.py - Market Strategist with fixed layout"""
from __future__ import annotations

import os
import sys
from pathlib import Path

root_path = str(Path(__file__).resolve().parent.parent)
if root_path not in sys.path:
    sys.path.append(root_path)

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from utils import render_sidebar_chatbot, apply_custom_styles, render_hero_banner
from data import KARNATAKA_DATA, ALL_CROPS

MARKET_DATA = {
    "Mandya": ["Mandya APMC", "Maddur APMC", "Pandavapura APMC"],
    "Tumakuru": ["Tumakuru APMC", "Tiptur APMC", "Gubbi APMC"],
    "Raichur": ["Raichur APMC", "Sindhanur APMC", "Manvi APMC"],
    "Belagavi": ["Belagavi APMC", "Gokak APMC", "Athani APMC"],
    "Ballari": ["Ballari APMC", "Hospet APMC", "Sandur APMC"],
    "Default": ["Main APMC", "Local Market"]
}

CROP_STANDARDS = {
    "mango_mango": {"yield": 5000, "cost": 30000, "price": 80},
    "apple_fuji": {"yield": 8000, "cost": 60000, "price": 120},
    "tomato": {"yield": 15000, "cost": 45000, "price": 20},
    "banana_yellow": {"yield": 12000, "cost": 25000, "price": 15},
    "potato_yellow": {"yield": 10000, "cost": 20000, "price": 25},
}

def get_std_for_crop(crop_name: str):
    base_name = crop_name.split(' (')[0] if ' (' in crop_name else crop_name
    return CROP_STANDARDS.get(base_name, {"yield": 2000, "cost": 10000, "price": 10})

def main() -> None:
    st.set_page_config(page_title="Market Strategist", page_icon="", layout="wide", initial_sidebar_state="expanded")
    from utils import init_shared_state
    init_shared_state()
    apply_custom_styles()
    render_sidebar_chatbot()
    
    if "market_show_results" not in st.session_state:
        st.session_state.market_show_results = False

    render_hero_banner(
        " Market Intelligence",
        "Strategic profitability analysis for your farm",
        height="160px"
    )

    col_input, col_results = st.columns([1, 1.2])

    with col_input:
        with st.container(border=True):
            st.markdown("#### Financial Parameters")
            
            districts = sorted(list(KARNATAKA_DATA.keys()))
            selected_district = st.selectbox(
                " District", 
                options=districts, 
                index=districts.index(st.session_state.shared_district) if st.session_state.shared_district in districts else 0,
                key="market_district"
            )
            st.session_state.shared_district = selected_district
            
            selected_crop = st.selectbox(
                " Crop", 
                options=ALL_CROPS, 
                index=ALL_CROPS.index(st.session_state.shared_crop) if st.session_state.shared_crop in ALL_CROPS else 0,
                key="market_crop"
            )
            st.session_state.shared_crop = selected_crop
            
            valid_markets = MARKET_DATA.get(selected_district, MARKET_DATA["Default"])
            selected_market = st.selectbox(" Target Market", options=valid_markets, key="market_selector")
            
            std = get_std_for_crop(selected_crop)
            yield_kg = st.number_input("Estimated Yield (kg/acre)", value=std["yield"], step=100, key="market_yield")
            total_cost = st.number_input("Total Cost per acre (₹)", value=std["cost"], step=500, key="market_cost")
            
            if st.button("Calculate Financials", use_container_width=True, type="primary"):
                st.session_state.market_show_results = True

    with col_results:
        with st.container(border=True):
            if st.session_state.market_show_results:
                std = get_std_for_crop(st.session_state.shared_crop)
                market_price = std["price"]
                revenue = yield_kg * market_price
                profit = revenue - total_cost
                roi = (profit / total_cost * 100) if total_cost > 0 else 0
                
                # Metrics Row
                m1, m2, m3 = st.columns(3)
                with m1:
                    st.metric("Revenue", f"₹{int(revenue):,}")
                with m2:
                    st.metric("Profit", f"₹{int(profit):,}", f"{roi:.1f}% ROI")
                with m3:
                    st.metric("Market Price", f"₹{market_price}/kg")
                
                # Profit Breakdown Chart
                if profit > 0:
                    fig = go.Figure(data=[go.Pie(
                        labels=['Cost', 'Profit'],
                        values=[total_cost, profit],
                        hole=0.6,
                        marker_colors=['#e2e8f0', '#88b04b']
                    )])
                    fig.update_layout(
                        title="Profit Breakdown",
                        height=350,
                        margin=dict(l=20, r=20, t=50, b=20),
                        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
                    )
                    st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})
                
                # Dynamic Market Advice
                if roi >= 20:
                    st.success(f"Favorable conditions in {selected_market}. Good time to sell.")
                elif roi >= 10:
                    st.info(f"Moderate margins in {selected_market}. Consider negotiating.")
                else:
                    st.warning(f"Tight margins. Consider alternative markets or storage.")
            else:
                # User-friendly empty state
                st.markdown("<div style='text-align: center; padding: 3rem 1rem;'>", unsafe_allow_html=True)
                st.markdown("### Ready for Analysis")
                st.markdown("Enter your parameters and click **Calculate** to see your profit projections.")
                st.markdown("</div>", unsafe_allow_html=True)

    from utils import render_footer
    render_footer()

if __name__ == "__main__":
    main()