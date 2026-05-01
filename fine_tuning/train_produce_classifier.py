import os
import json
import random
import time
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader, random_split
from torchvision import transforms, models as tv_models
from PIL import Image
from tqdm import tqdm
import numpy as np

# ============================================================
#  AGRIADVISOR - PRODUCE CLASSIFIER TRAINING (PyTorch)
# Dataset: D:\Datasets\train (65-Class Fruits & Vegetables)
# Total Images: ~81,489 | Architecture: EfficientNet_B0
# ============================================================

# 1. Configuration
ROOT_DIR          = r"d:\agri-sanjay"
TRAIN_PATH        = r"D:\sanju_65_split\train"    # ← Local Training Data (10,400 images)
TEST_PATH         = r"D:\sanju_65_split\test"     # ← Local Validation Data (2,600 images)
IMG_SIZE          = (224, 224)
SAMPLES_PER_CLASS = 150  # Increased for real fine-tuning
BATCH_SIZE        = 16   # Balanced for local memory
EPOCHS            = 50   # Standard fine-tuning epochs
LEARNING_RATE     = 1e-4
WEIGHT_DECAY      = 1e-4  # Regularization parameter
TARGET_ACCURACY   = 95.0  # STRICT TARGET: Stop once validation hits 95%
DEVICE            = torch.device("cuda" if torch.cuda.is_available() else "cpu")

MODEL_SAVE_PATH   = os.path.join(ROOT_DIR, "models", "agri_advisor_vision_v3.pt")
LABELS_PATH       = os.path.join(ROOT_DIR, "models", "advisor_vision_labels.json")

# 2. Dataset Class
class ProduceDataset(Dataset):
    def __init__(self, directory, classes, samples_per_class=150, transform=None):
        self.directory = directory
        self.classes = classes
        self.samples_per_class = samples_per_class
        self.transform = transform
        self.data = []

        print(f" Discovering data in {directory}...")
        for i, cls in enumerate(classes):
            cls_path = os.path.join(directory, cls)
            if not os.path.isdir(cls_path):
                continue
            
            files = [f for f in os.listdir(cls_path)
                     if f.lower().endswith((".jpg", ".jpeg", ".png", ".bmp", ".webp"))]
            
            if samples_per_class and len(files) > 0:
                files = random.sample(files, min(len(files), samples_per_class))
            
            for f in files:
                self.data.append((os.path.join(cls_path, f), i))
            
            if (i+1) % 10 == 0:
                print(f"   [{i+1}/{len(classes)}] classes processed...")

    def __len__(self):
        return len(self.data)

    def __getitem__(self, idx):
        img_path, label = self.data[idx]
        try:
            image = Image.open(img_path).convert("RGB")
            if self.transform:
                image = self.transform(image)
            return image, label
        except Exception as e:
            return torch.zeros(3, 224, 224), label

# 3. Model Building
def build_model(num_classes):
    """EfficientNet_B1 for better local performance/accuracy balance"""
    model = tv_models.efficientnet_b0(weights=tv_models.EfficientNet_B0_Weights.DEFAULT)
    
    # Freeze initial layers and update classification head with Dropout
    model.classifier = nn.Sequential(
        nn.Dropout(p=0.4, inplace=True),
        nn.Linear(model.classifier[1].in_features, num_classes),
    )
    return model.to(DEVICE)

# 4. Training Function
def train_one_epoch(model, loader, criterion, optimizer, device):
    model.train()
    running_loss = 0.0
    correct = 0
    total = 0
    
    pbar = tqdm(loader, desc="Training")
    for images, labels in pbar:
        images, labels = images.to(device), labels.to(device)
        
        optimizer.zero_grad()
        outputs = model(images)
        loss = criterion(outputs, labels)
        loss.backward()
        optimizer.step()
        
        running_loss += loss.item()
        _, predicted = outputs.max(1)
        total += labels.size(0)
        correct += predicted.eq(labels).sum().item()
        
        pbar.set_postfix({"loss": f"{running_loss/total:.4f}", "acc": f"{100.*correct/total:.2f}%"})
    
    return running_loss/len(loader), 100.*correct/total

def evaluate(model, loader, criterion, device):
    model.eval()
    running_loss = 0.0
    correct = 0
    total = 0
    
    with torch.no_grad():
        for images, labels in loader:
            images, labels = images.to(device), labels.to(device)
            outputs = model(images)
            loss = criterion(outputs, labels)
            
            running_loss += loss.item()
            _, predicted = outputs.max(1)
            total += labels.size(0)
            correct += predicted.eq(labels).sum().item()
            
    return running_loss/len(loader), 100.*correct/total

def run_training():
    print("\n" + "="*60)
    print("   PyTorch AgriAdvisor Local Fine-Tuning — V3")
    print(f"  Using device: {DEVICE}")
    print("="*60)
    
    if not os.path.exists(TRAIN_PATH):
        print(f" ERROR: Dataset not found at '{TRAIN_PATH}'")
        return

    # Transformations (High Augmentation for better sustainability)
    train_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomVerticalFlip(),
        transforms.RandomRotation(30),
        transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])
    
    val_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])

    # Discover Classes from TRAIN folder
    classes = sorted([d for d in os.listdir(TRAIN_PATH) if os.path.isdir(os.path.join(TRAIN_PATH, d))])
    num_classes = len(classes)
    
    os.makedirs(os.path.dirname(MODEL_SAVE_PATH), exist_ok=True)
    with open(LABELS_PATH, "w") as f:
        json.dump(classes, f, indent=2)

    # Load Training and Testing sets
    train_set = ProduceDataset(TRAIN_PATH, classes, samples_per_class=SAMPLES_PER_CLASS, transform=train_transform)
    test_set = ProduceDataset(TEST_PATH, classes, samples_per_class=50, transform=val_transform)
    
    train_loader = DataLoader(train_set, batch_size=BATCH_SIZE, shuffle=True)
    val_loader = DataLoader(test_set, batch_size=BATCH_SIZE, shuffle=False)
    
    print(f" Dataset Loaded: {len(train_set)} Training | {len(test_set)} Validation images.")

    # Initialize Model
    model = build_model(num_classes)
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=LEARNING_RATE, weight_decay=WEIGHT_DECAY)
    
    # Training Loop
    best_acc = 0.0
    for epoch in range(EPOCHS):
        print(f"\nEpoch {epoch+1}/{EPOCHS}")
        train_loss, train_acc = train_one_epoch(model, train_loader, criterion, optimizer, DEVICE)
        val_loss, val_acc = evaluate(model, val_loader, criterion, DEVICE)
        
        print(f"Summary: Train Loss: {train_loss:.4f} | Val Accuracy: {val_acc:.2f}%")
        
        if val_acc > best_acc:
            best_acc = val_acc
            torch.save(model.state_dict(), MODEL_SAVE_PATH)
            print(f" Best accuracy! Model saved to {MODEL_SAVE_PATH}")

        # 🛑 STRICT EARLY STOPPING AT 95%
        if val_acc >= TARGET_ACCURACY:
            print(f"\n🎯 Target accuracy of {TARGET_ACCURACY}% reached! Stopping training to prevent 99.9% overfitting.")
            break

    print("\n" + "="*60)
    print("   Local Fine-Tuning Finished!")
    print(f"   Best Validation Accuracy: {best_acc:.2f}%")
    print(f"   Final Model: {MODEL_SAVE_PATH}")
    print("="*60 + "\n")

if __name__ == "__main__":
    run_training()
