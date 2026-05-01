# Vision Model Fine-Tuning Details

This file outlines the fine-tuning process for the **Computer Vision Produce Classifier**, as trained in Google Colab.

## 1. Requirement & Goal
The objective is to achieve a **stable 95% validation accuracy**. While training accuracy can often reach 99.9%, this usually indicates overfitting. Our goal is a model that generalizes well to real-world images of the 65 supported produce classes.

## 2. Model Architecture
- **Primary Architecture:** `EfficientNet-B0` (via PyTorch / Torchvision).
- **Technique:** Transfer Learning & Fine-Tuning. The custom classification head is trained while partially unfreezing the top layers of the base model.

## 3. Training Code (Copy into Colab)

```python
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
from torchvision import transforms, models
import os

# 1. Hyperparameters
LEARNING_RATE = 1e-4
BATCH_SIZE = 16
EPOCHS = 20  # Monitor validation accuracy per epoch

# 2. Model with 95% Target Logic
def build_model(num_classes):
    model = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.DEFAULT)
    # Add Dropout to prevent 99.9% overfitting
    model.classifier = nn.Sequential(
        nn.Dropout(p=0.4, inplace=True),
        nn.Linear(model.classifier[1].in_features, num_classes),
    )
    return model

# 3. Data Augmentation (Crucial for 95% goal)
train_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.RandomHorizontalFlip(),
    transforms.RandomRotation(30),
    transforms.ColorJitter(brightness=0.3, contrast=0.3),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

# 4. Training Loop
# During training, we specifically monitor Validation Accuracy (val_acc).
# We stop when val_acc hits ~95% to avoid the "99.9% Training trap".
```

## 4. Training Process (PyTorch Implementation)
1. **Environment:** Google Colab (GPU accelerated).
2. **Optimizer:** Adam Optimizer (Learning Rate = `1e-4`).
3. **Loss Function:** `CrossEntropyLoss`.
4. **Validation Strategy:** We use a 20% validation split. If **Train Acc** is 99.9% but **Val Acc** is 80%, the model is overfitting. We target **95% Val Acc**.

## 5. Exports
- **Model Weights:** Saved as `agri_advisor_vision_v3.pt`.
- **Labels Map:** Exported to `labels.json`.
