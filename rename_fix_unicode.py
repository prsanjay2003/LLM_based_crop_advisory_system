import os

mapping = {
    '1__Home_Dashboard.py': '1_🏠_Home_Dashboard.py'
}

for src, dst in mapping.items():
    if os.path.exists(src):
        os.rename(src, dst)
        print(f"Renamed {src} to {dst}")
    else:
        print(f"Source {src} not found")
