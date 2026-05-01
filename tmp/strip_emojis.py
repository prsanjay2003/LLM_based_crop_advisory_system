import os
import re
import sys
import subprocess

def install_and_import(package):
    try:
        import emoji
        return emoji
    except ImportError:
        print(f"Installing {package}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        import emoji
        return emoji

emoji = install_and_import('emoji')

def remove_emojis_from_string(text):
    return emoji.replace_emoji(text, replace='')

def process_directory(directory):
    extensions = {'.py', '.js', '.jsx', '.ts', '.tsx', '.html', '.css', '.md', '.json', '.txt'}
    for root, dirs, files in os.walk(directory):
        # Skip hidden and environment directories
        dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ['node_modules', '__pycache__', 'venv', 'env', 'tmp']]
        
        for file in files:
            ext = os.path.splitext(file)[1].lower()
            if ext in extensions:
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    cleaned_content = remove_emojis_from_string(content)
                    
                    if content != cleaned_content:
                        with open(file_path, 'w', encoding='utf-8') as f:
                            f.write(cleaned_content)
                        print(f"Removed emojis from: {file_path}")
                except Exception as e:
                    pass

if __name__ == "__main__":
    import sys
    target_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    print(f"Scanning directory: {target_dir}")
    process_directory(target_dir)
    print("Done stripping emojis.")
