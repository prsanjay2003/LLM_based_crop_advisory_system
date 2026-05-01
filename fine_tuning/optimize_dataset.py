import os
import tarfile
from PIL import Image
from tqdm import tqdm
from io import BytesIO
import concurrent.futures

# ==========================================
#  MEMORY-OPTIMIZED DATASET COMPRESSION
# ==========================================
SOURCE_DIR = r"D:\Datasets\train"  # Your 19GB folder
OUTPUT_FILE = r"D:\agri_dataset_optimized.tar"
MAX_DIM = 512       # Preserve plenty of spatial info (2x resolution)
WEBP_QUALITY = 90   # High quality to avoid artifacts
NUM_WORKERS = 4     # Reduced workers for stability
BATCH_SIZE = 100    # Process images in smaller batches to save RAM

def process_single(img_path, rel_path):
    """Processes one image and returns (tar_path, bytes) or (None, None)."""
    try:
        with Image.open(img_path) as img:
            # 1. Resize if needed
            ratio = MAX_DIM / max(img.size)
            if ratio < 1.0:
                new_size = (int(img.size[0] * ratio), int(img.size[1] * ratio))
                img = img.resize(new_size, Image.LANCZOS)
            
            # 2. RGB only
            if img.mode in ("RGBA", "P"):
                img = img.convert("RGB")
            
            # 3. WebP Bytes
            buf = BytesIO()
            img.save(buf, format="WEBP", quality=WEBP_QUALITY)
            
            # 4. Target path (.webp)
            tar_path = os.path.splitext(rel_path)[0] + ".webp"
            return tar_path, buf.getvalue()
    except Exception:
        return None, None

def compress_dataset():
    print(f" Optimized Compression: {SOURCE_DIR} -> {OUTPUT_FILE}")
    
    # 1. Gather all files
    all_files = []
    for root, _, files in os.walk(SOURCE_DIR):
        for f in files:
            if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')):
                full_path = os.path.join(root, f)
                rel_path = os.path.relpath(full_path, SOURCE_DIR)
                all_files.append((full_path, rel_path))
    
    print(f" Found {len(all_files)} images. Processing in batches of {BATCH_SIZE}...")

    # 2. Stream into Tar
    with tarfile.open(OUTPUT_FILE, "w") as tar:
        with concurrent.futures.ProcessPoolExecutor(max_workers=NUM_WORKERS) as executor:
            # Process in chunks to keep memory usage low
            for i in range(0, len(all_files), BATCH_SIZE):
                batch = all_files[i : i + BATCH_SIZE]
                
                # Submit batch
                futures = [executor.submit(process_single, f[0], f[1]) for f in batch]
                
                # Collect and add to tar immediately
                for future in concurrent.futures.as_completed(futures):
                    tar_path, data = future.result()
                    if data:
                        info = tarfile.TarInfo(name=tar_path)
                        info.size = len(data)
                        tar.addfile(info, BytesIO(data))
                
                if i % (BATCH_SIZE * 5) == 0:
                    print(f"   Progress: {i}/{len(all_files)} images archived...")

    print(f"\n All Done! Dataset saved: {OUTPUT_FILE}")
    size_gb = os.path.getsize(OUTPUT_FILE) / (1024**3)
    print(f" Optimized Size: {size_gb:.2f} GB")

if __name__ == "__main__":
    compress_dataset()
