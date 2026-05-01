# download_models.py
import os
from huggingface_hub import snapshot_download
from dotenv import load_dotenv

load_dotenv()

def download_model(model_id, local_dir):
    print(f"Downloading {model_id} to {local_dir}...")
    snapshot_download(
        repo_id=model_id,
        local_dir=local_dir,
        ignore_patterns=["*.pth", "*.pt"], # Skip large non-converted weights if needed
        token=os.getenv("HF_TOKEN")
    )
    print("Done!")

if __name__ == "__main__":
    # Mistral 7B v0.3 (Instruct)
    # Note: This requires about 15GB of disk space
    os.makedirs("models/mistral-7b", exist_ok=True)
    download_model("mistralai/Mistral-7B-v0.3", "models/mistral-7b")
