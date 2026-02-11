"""
pages/map_3d.py
---------------
Advanced 3D Geospatial Digital Twin of the Farm (Module 1).
Uses PyDeck to visualize crop health, moisture zones, and risk factors in 3D.
"""

import streamlit as st
import pydeck as pdk
import pandas as pd
import numpy as np
from utils import apply_custom_styles

def main():
    st.set_page_config(page_title="Agri-Bot: Digital Twin", page_icon="🗺️", layout="wide")
    apply_custom_styles()
    
    st.markdown("### 🗺️ AI Digital Twin (3D Map)")
    st.caption("Module 1: Advanced Geospatial Control Center")
    
    # 1. Retrieve Global Coordinates
    # Default to Bengaluru if no data found
    target_lat = st.session_state.get('shared_lat', 12.9716)
    target_lon = st.session_state.get('shared_lon', 77.5946)
    target_name = st.session_state.get('shared_district', 'Bengaluru')

    st.header(f"3D Terrain: {target_name}")
    
    col1, col2 = st.columns([1, 4])
    
    with col1:
        st.subheader("Map Controls")
        
        # Sticky Input: Location Name
        if "map_location" not in st.session_state:
            st.session_state.map_location = st.session_state.get('shared_district', 'Mandya')
        
        # Sync location name if district changed
        if st.session_state.get('shared_district') != st.session_state.get('last_shared_district_map'):
            st.session_state.map_location = st.session_state.get('shared_district', 'Mandya')
            st.session_state.last_shared_district_map = st.session_state.get('shared_district')
            
        location = st.text_input("Region Name", key="map_location")
        
        # Display coord info (readonly roughly)
        st.metric("Latitude", f"{target_lat:.4f}")
        st.metric("Longitude", f"{target_lon:.4f}")
        
        st.info("The map automatically flies to your selected Home District.")
        
    with col2:
        st.markdown(f"**Viewing 3D Terrain for: {st.session_state.get('shared_district', 'Unknown')}**")
        
        # Generate dummy data around the point for visualization
        df = pd.DataFrame(
             np.random.randn(100, 2) / 50 + [target_lat, target_lon],
             columns=['lat', 'lon']
        )
        df['elevation'] = np.random.randint(10, 80, size=100) # Simulated crop height/density
        
        # Render a 3D Terrain Map
        st.pydeck_chart(pdk.Deck(
            map_style='mapbox://styles/mapbox/satellite-v9',
            initial_view_state=pdk.ViewState(
                latitude=target_lat,
                longitude=target_lon,
                zoom=11,
                pitch=50, # 3D Angle
                bearing=10,
            ),
            layers=[
                pdk.Layer(
                   'HexagonLayer',
                   data=df,
                   get_position=['lon', 'lat'],
                   elevation_scale=10,
                   elevation_range=[0, 100],
                   extruded=True,
                   pickable=True,
                   auto_highlight=True,
                   get_fill_color=[16, 185, 129, 200], # Primary Green
                )
            ],
            tooltip={"text": "Crop Density Index: {elevationValue}"}
        ))

if __name__ == "__main__":
    main()
