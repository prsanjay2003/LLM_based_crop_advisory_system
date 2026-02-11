import os

def fix_sidebar():
    base_dir = r"c:\Users\SANJAY\OneDrive\Desktop\agri-sanjay"
    
    # Mapping for files in root
    root_mapping = {
        'streamlit_app.py': '1_🏠_Home_Dashboard.py',
        'dashboard.py': '1_🏠_Home_Dashboard.py'
    }
    
    # Mapping for files in pages folder
    pages_mapping = {
        'advisor.py': '2_📸_Crop_Doctor.py',
        'analytics.py': '3_📊_Impact_Analytics.py',
        'community.py': '4_🤝_Farmer_Forum.py',
        'market.py': '5_💰_Market_Prices.py',
        'map_3d.py': '6_🗺️_3D_Terrain_View.py',
        # Handle existing renamed files if any to match requested new naming
        '2_📸_Crop_Doctor.py': '2_📸_Crop_Doctor.py',
        '3_📊_Impact_Analytics.py': '3_📊_Impact_Analytics.py',
        '4_🤝_Farmer_Community.py': '4_🤝_Farmer_Forum.py',
        '5_💰_Market_Prices.py': '5_💰_Market_Prices.py',
        '6_🗺️_3D_Terrain_Map.py': '6_🗺️_3D_Terrain_View.py'
    }

    # Process Root
    for src, dst in root_mapping.items():
        src_path = os.path.join(base_dir, src)
        dst_path = os.path.join(base_dir, dst)
        if os.path.exists(src_path) and src != dst:
            try:
                os.rename(src_path, dst_path)
                print(f"✅ Renamed {src} to {dst}")
            except Exception as e:
                print(f"❌ Error renaming {src}: {e}")

    # Process Pages
    pages_dir = os.path.join(base_dir, "pages")
    if os.path.exists(pages_dir):
        for src, dst in pages_mapping.items():
            src_path = os.path.join(pages_dir, src)
            dst_path = os.path.join(pages_dir, dst)
            if os.path.exists(src_path) and src != dst:
                try:
                    os.rename(src_path, dst_path)
                    print(f"✅ Renamed {src} to {dst}")
                except Exception as e:
                    print(f"❌ Error renaming {src}: {e}")
            elif not os.path.exists(src_path):
                # Only warn if it's not the already-correct name
                if not os.path.exists(os.path.join(pages_dir, dst)):
                    print(f"⚠️ Warning: {src} not found")

if __name__ == "__main__":
    fix_sidebar()
