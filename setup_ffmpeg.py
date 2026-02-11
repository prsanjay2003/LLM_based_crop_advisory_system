
import os
import io
import zipfile
import requests
import shutil

# Config
FFMPEG_URL = "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip"
DEST_DIR = os.path.join(os.getcwd(), "bin")

def download_and_setup_ffmpeg():
    if not os.path.exists(DEST_DIR):
        os.makedirs(DEST_DIR)

    ffmpeg_exe = os.path.join(DEST_DIR, "ffmpeg.exe")
    if os.path.exists(ffmpeg_exe):
        print(f"FFmpeg already exists at {ffmpeg_exe}")
        return

    print(f"Downloading FFmpeg from {FFMPEG_URL}...")
    try:
        response = requests.get(FFMPEG_URL)
        response.raise_for_status()
        
        print("Extracting...")
        with zipfile.ZipFile(io.BytesIO(response.content)) as z:
            # Find the ffmpeg.exe in the zip (it's usually in a subfolder)
            for file_info in z.infolist():
                if file_info.filename.endswith("bin/ffmpeg.exe"):
                    file_info.filename = "ffmpeg.exe" # Flatten path
                    z.extract(file_info, DEST_DIR)
                    print(f"Extracted ffmpeg.exe to {DEST_DIR}")
                    return
        
        print("Could not find ffmpeg.exe in the zip file.")
            
    except Exception as e:
        print(f"Error setting up FFmpeg: {e}")

if __name__ == "__main__":
    download_and_setup_ffmpeg()
