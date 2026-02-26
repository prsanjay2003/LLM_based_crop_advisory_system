
import glob
import subprocess
import sys
import os
import shutil

# Find dashboard file
files = glob.glob('1_*.py')
target = "1_Home_Page.py" if os.path.exists("1_Home_Page.py") else None

if not target and files:
    # Look for anything starting with 1_
    for f in files:
        if "Home" in f:
            target = f
            break
    if not target:
        target = files[0]

if not target:
    print("Error: Could not find any dashboard file.")
    sys.exit(1)

print(f"Target file: {target}")

# Try to find streamlit in PATH
streamlit_cmd = shutil.which("streamlit")
cmd = []

if streamlit_cmd:
    print(f"Using streamlit from PATH: {streamlit_cmd}")
    cmd = [streamlit_cmd, "run", target]
else:
    print("Streamlit not found in PATH. Trying python -m streamlit.")
    cmd = [sys.executable, "-m", "streamlit", "run", target]

print(f"Executing: {cmd}")
try:
    subprocess.run(cmd, check=True)
except subprocess.CalledProcessError as e:
    print(f"Error running command: {e}")
    sys.exit(1)
except Exception as e:
    print(f"Unexpected error: {e}")
    sys.exit(1)
