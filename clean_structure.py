import os
import shutil

BASE_DIR = r"c:\Users\SANJAY\OneDrive\Desktop\agri-sanjay"
PAGES_DIR = os.path.join(BASE_DIR, "pages")

def clean_and_sort():
    if not os.path.exists(PAGES_DIR):
        os.makedirs(PAGES_DIR)

    # 1. Ensure Root File
    # If 1_Home_Dashboard.py exists and 1_Home_Page.py doesn't, rename it.
    # Otherwise just delete the Dashboard one.
    src_dashboard = os.path.join(BASE_DIR, "1_Home_Dashboard.py")
    target_home = os.path.join(BASE_DIR, "1_Home_Page.py")
    
    if os.path.exists(src_dashboard):
        if not os.path.exists(target_home):
            os.rename(src_dashboard, target_home)
            print(f"Renamed {src_dashboard} to {target_home}")
        else:
            os.remove(src_dashboard)
            print(f"Deleted {src_dashboard}")

    # 2. Process Pages
    # Map of target names in pages/ to potential source locations (root or pages/)
    page_renames = {
        "2_Advisor.py": ["pages/2_Advisor.py", "pages/advisor.py", "advisor.py", "pages/2_📸_Crop_Doctor.py"],
        "3_Analytics.py": ["pages/3_Analytics.py", "pages/analytics.py", "analytics.py", "pages/3_📊_Impact_Analytics.py"],
        "4_Community.py": ["pages/4_Community.py", "pages/community.py", "community.py", "pages/4_🤝_Farmer_Forum.py"],
        "5_Market.py": ["pages/5_Market.py", "pages/market.py", "market.py", "pages/5_💰_Market_Prices.py"],
    }

    for target, sources in page_renames.items():
        target_path = os.path.join(PAGES_DIR, target)
        if os.path.exists(target_path):
            print(f"Target {target_path} already exists.")
            # Still check other sources in case they are newer? No, let's just keep it.
        else:
            for source in sources:
                full_source = os.path.join(BASE_DIR, source)
                if os.path.exists(full_source):
                    os.rename(full_source, target_path)
                    print(f"Moved/Renamed {full_source} to {target_path}")
                    break

    # 3. Remove 6_ if it exists to keep it exactly 1-5 as requested
    unwanted = os.path.join(PAGES_DIR, "6_🗺️_3D_Terrain_View.py")
    if os.path.exists(unwanted):
        os.remove(unwanted)
        print(f"Removed {unwanted}")

if __name__ == "__main__":
    clean_and_sort()
