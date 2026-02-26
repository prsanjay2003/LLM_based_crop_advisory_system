import os

def rename_files():
    # Mapping of target name to potential source names (to handle different states)
    renames = [
        ("1_Home_Page.py", ["1_🏠_Home_Dashboard.py", "1_Home_Dashboard.py", "streamlit_app.py", "app.py"]),
        ("pages/2_Advisor.py", ["pages/2_📸_Crop_Doctor.py", "pages/advisor.py"]),
        ("pages/3_Analytics.py", ["pages/3_📊_Impact_Analytics.py", "pages/analytics.py"]),
        ("pages/4_Community.py", ["pages/4_🤝_Farmer_Forum.py", "pages/community.py"]),
        ("pages/5_Market.py", ["pages/5_💰_Market_Prices.py", "pages/market.py"]),
    ]

    print("Checking and renaming files...")
    
    for target, sources in renames:
        if os.path.exists(target):
            print(f"Target '{target}' already exists. Skipping.")
            continue
            
        renamed = False
        for source in sources:
            if os.path.exists(source):
                try:
                    os.rename(source, target)
                    print(f"Successfully renamed: '{source}' -> '{target}'")
                    renamed = True
                    break
                except Exception as e:
                    print(f"Error renaming '{source}' to '{target}': {e}")
        
        if not renamed:
            print(f"Could not find any source file for '{target}'. Checked: {sources}")

if __name__ == "__main__":
    rename_files()
