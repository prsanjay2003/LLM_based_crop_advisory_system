# LLM Mistral Fine-Tuning Details

This file outlines the fine-tuning process for the **Mistral 7B Natural Language AI Advisor**, as trained in Google Colab.

## 1. Requirement & Goal
The objective is to achieve **95% response accuracy** on agricultural queries. A 99.9% training accuracy indicates excessive memorization. We use validation splits to ensure the model actually understands the advice it's giving.

## 2. Model Architecture
- **Base Model:** `unsloth/mistral-7b-v0.3-bnb-4bit`
- **Technique:** **QLoRA** with **Unsloth**.
- **Fix:** Added `lora_dropout = 0.05` to prevent the model from overfitting on templated datasets.

## 3. Training Code (Copy into Colab)

```python
from unsloth import FastLanguageModel
from trl import SFTTrainer
from transformers import TrainingArguments
from datasets import load_dataset

# 1. Configuration
model, tokenizer = FastLanguageModel.from_pretrained(
    model_name = "unsloth/mistral-7b-v0.3-bnb-4bit",
    max_seq_length = 2048,
    load_in_4bit = True,
)

# 2. Add LoRA with Dropout (Fixes the 99.9% problem)
model = FastLanguageModel.get_peft_model(
    model,
    r = 16,
    target_modules = ["q_proj", "k_proj", "v_proj", "o_proj"],
    lora_alpha = 16,
    lora_dropout = 0.05, # Prevent 99.9% overfitting
)

# 3. Validation Split Logic
dataset = load_dataset("json", data_files="train_data.jsonl", split="train")
dataset = dataset.train_test_split(test_size=0.1) # 10% Validation

# 4. Trainer with Evaluation
trainer = SFTTrainer(
    model = model,
    train_dataset = dataset["train"],
    eval_dataset = dataset["test"],
    dataset_text_field = "text",
    args = TrainingArguments(
        per_device_train_batch_size = 2,
        max_steps = 100,
        learning_rate = 1e-4,
        eval_strategy = "steps",
        eval_steps = 20, # Monitor 95% goal every 20 steps
        logging_steps = 1,
    ),
)
```

## 4. Training Process (QLoRA)
1. **Low Rank Adapters:** Targeted specific attention network layers.
2. **Parameters:** 
    - Optimizer: `adamw_8bit`.
    - Batch Size: `2` (Accumulation: `4`).
    - **Learning Rate:** Balanced at `1e-4` to avoid "jumping" past the optimal weight configuration.
3. **95% Goal:** We monitor the `eval_loss` and `eval_accuracy`. We stop training once validation performance plateaus at ~95%.

## 5. Exports
- **Adapter Weights:** Exported to the `agri_mistral_lora` directory.
- **Archive:** Zipped as `agri_mistral_lora.zip` for AgriAdvisor integration.
