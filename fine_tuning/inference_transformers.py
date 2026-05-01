# inference_transformers.py
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel

# 1. Configuration
base_model_name = "unsloth/mistral-7b-v0.3-bnb-4bit" # Base model
lora_adapter_path = "fine_tuning/agri_mistral_lora" # Your extracted folder

print("Loading model and adapters (this may take a few minutes)...")

# 2. Load Tokenizer
tokenizer = AutoTokenizer.from_pretrained(base_model_name)

# 3. Load Base Model (4-bit)
# Note: Requires BitsAndBytes and a GPU
try:
    model = AutoModelForCausalLM.from_pretrained(
        base_model_name,
        load_in_4bit=True,
        device_map="auto",
        trust_remote_code=True
    )

    # 4. Load LoRA Adapters
    model = PeftModel.from_pretrained(model, lora_adapter_path)
    model.eval()
    print("Model loaded successfully!")
except Exception as e:
    print(f"Error loading model: {e}")
    print("\nTip: Local inference requires an NVIDIA GPU and 'bitsandbytes' installed.")
    exit()

def ask_agri_bot(question):
    instruction = "You are an intelligent agricultural advisory assistant designed to help farmers with crop management, disease detection, fertilizer usage, irrigation planning, and sustainable farming practices. Analyze the farmer's question and provide accurate agricultural advice."
    
    prompt = f"### Instruction:\n{instruction}\n\n### Input:\n{question}\n\n### Response:\n"
    
    device = "cuda" if torch.cuda.is_available() else "cpu"
    inputs = tokenizer(prompt, return_tensors="pt").to(device)
    
    with torch.no_grad():
        outputs = model.generate(
            **inputs, 
            max_new_tokens=256,
            temperature=0.7,
            top_p=0.9,
            do_sample=True,
            pad_token_id=tokenizer.eos_token_id
        )
    
    response = tokenizer.decode(outputs[0], skip_special_tokens=True)
    
    # Extract only the response part
    if "### Response:" in response:
        return response.split("### Response:")[-1].strip()
    return response

if __name__ == "__main__":
    q = "My Rice plants are turning yellow and growing slowly. What should I do?"
    print(f"\nQuestion: {q}")
    print("-" * 50)
    print(ask_agri_bot(q))
