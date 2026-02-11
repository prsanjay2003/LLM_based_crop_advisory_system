import os

# Base directory
base_dir = r"c:\Users\SANJAY\OneDrive\Desktop\agri-sanjay"

mapping = {
    'pages/2__Crop_Doctor.py': 'pages/2_📸_Crop_Doctor.py',
    'pages/3__Impact_Analytics.py': 'pages/3_📊_Impact_Analytics.py',
    'pages/4__Farmer_Community.py': 'pages/4_🤝_Farmer_Community.py',
    'pages/5__Market_Prices.py': 'pages/5_💰_Market_Prices.py',
    'pages/6__3D_Terrain_Map.py': 'pages/6_🗺️_3D_Terrain_Map.py'
}

for src, dst in mapping.items():
    src_path = os.path.join(base_dir, src.replace('/', os.sep))
    dst_path = os.path.join(base_dir, dst.replace('/', os.sep))
    if os.path.exists(src_path):
        os.rename(src_path, dst_path)
        print(f"Renamed {src} to {dst}")
    else:
        print(f"Source {src} not found at {src_path}")
