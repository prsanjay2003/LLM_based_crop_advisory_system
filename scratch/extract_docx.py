
import zipfile
import xml.etree.ElementTree as ET
import os

def extract_text(docx_path):
    try:
        with zipfile.ZipFile(docx_path, 'r') as zip_ref:
            xml_content = zip_ref.read('word/document.xml')
            tree = ET.fromstring(xml_content)
            
            # Namespace for Word XML
            ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
            
            # Find all text nodes
            texts = tree.findall('.//w:t', ns)
            return "".join([t.text for t in texts if t.text])
    except Exception as e:
        return f"Error: {e}"

path = r'C:\Users\SANJAY\OneDrive\Desktop\research_final.docx'
if os.path.exists(path):
    text = extract_text(path)
    print(text[:2000]) # Print first 2000 chars
else:
    print(f"File not found: {path}")
