# fine_tune_mistral.py
# Recommended: Run this on Google Colab with T4/A100 GPU

import os
import torch
from datasets import load_dataset
from unsloth import FastLanguageModel
from trl import SFTTrainer
from transformers import TrainingArguments, EarlyStoppingCallback
from transformers import TrainingArguments

# 1. Configuration
model_name = "unsloth/mistral-7b-v0.3-bnb-4bit" # 4-bit quantization for low memory
max_seq_length = 2048
dataset_file = "train_data.jsonl"

# 2. Load Model & Tokenizer
model, tokenizer = FastLanguageModel.from_pretrained(
    model_name = model_name,
    max_seq_length = max_seq_length,
    load_in_4bit = True,
)

# 3. Add LoRA Adapters
model = FastLanguageModel.get_peft_model(
    model,
    r = 16, 
    target_modules = ["q_proj", "k_proj", "v_proj", "o_proj",
                      "gate_proj", "up_proj", "down_proj",],
    lora_alpha = 16,
    lora_dropout = 0.05, # Added dropout to prevent overfitting (reaching 99.9% too fast)
    bias = "none",
)

# 4. Prepare Dataset
def format_prompts(examples):
    instructions = examples["instruction"]
    inputs       = examples["input"]
    outputs      = examples["output"]
    texts = []
    for instruction, input_text, output in zip(instructions, inputs, outputs):
        # Alpaca style format
        text = f"### Instruction:\n{instruction}\n\n### Input:\n{input_text}\n\n### Response:\n{output}"
        texts.append(text)
    return { "text" : texts, }

# 4. Prepare Dataset (with Train/Test Split)
dataset = load_dataset("json", data_files=dataset_file, split="train")
dataset = dataset.train_test_split(test_size=0.1) # 10% for validation to track "95% in epoch"
train_dataset = dataset["train"].map(format_prompts, batched=True)
val_dataset = dataset["test"].map(format_prompts, batched=True)

# 5. Trainer Setup
trainer = SFTTrainer(
    model = model,
    train_dataset = train_dataset,
    eval_dataset = val_dataset,
    dataset_text_field = "text",
    max_seq_length = max_seq_length,
    args = TrainingArguments(
        per_device_train_batch_size = 2,
        gradient_accumulation_steps = 4,
        warmup_steps = 5,
        max_steps = 200, # Increased steps for callback to have room
        learning_rate = 1e-4,
        fp16 = not torch.cuda.is_bf16_supported(),
        bf16 = torch.cuda.is_bf16_supported(),
        logging_steps = 1,
        eval_strategy = "steps",
        eval_steps = 20,
        load_best_model_at_end = True, # Required for Early Stopping
        metric_for_best_model = "eval_loss",
        output_dir = "outputs",
        optim = "adamw_8bit",
    ),
    callbacks = [EarlyStoppingCallback(early_stopping_patience = 3)],
)

# 6. Train
print("Starting training...")
trainer.train()

# 7. Save Model
print("Saving model...")
model.save_pretrained("agri_mistral_lora")
tokenizer.save_pretrained("agri_mistral_lora")

print("Fine-tuning complete! Model saved to 'agri_mistral_lora'")
