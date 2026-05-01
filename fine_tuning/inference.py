# inference.py
from unsloth import FastLanguageModel
import torch

# 1. Config
model_name = "unsloth/mistral-7b-v0.3-bnb-4bit" # Base model
lora_path = "fine_tuning/agri_mistral_lora" # Your extracted folder

# 2. Load Model & Tokenizer
model, tokenizer = FastLanguageModel.from_pretrained(
    model_name = lora_path, # Load the fine-tuned version
    max_seq_length = 2048,
    load_in_4bit = True,
)
FastLanguageModel.for_inference(model)

def ask_agri_bot(question):
    instruction = "You are an intelligent agricultural advisory assistant designed to help farmers with crop management, disease detection, fertilizer usage, irrigation planning, and sustainable farming practices. Analyze the farmer's question and provide accurate agricultural advice."
    
    prompt = f"### Instruction:\n{instruction}\n\n### Input:\n{question}\n\n### Response:\n"
    
    inputs = tokenizer([prompt], return_tensors = "pt").to("cuda")
    outputs = model.generate(**inputs, max_new_tokens = 256)
    response = tokenizer.batch_decode(outputs)[0]
    
    # Extract only the response part
    return response.split("### Response:\n")[-1].replace("</s>", "").strip()

if __name__ == "__main__":
    q = "My Rice plants are turning yellow and growing slowly. What should I do?"
    print(f"Question: {q}\n")
    print("-" * 30)
    print(ask_agri_bot(q))
