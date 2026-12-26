"""
DeepScan — AI-generated vs real-image classifier training.

Expected folders:
PROJECT/
  train.py
  best_model.pth                 # created by this script
  dataset/
    FAKE/                        # AI-generated images
    REAL/                        # real photographs
  (optional CIFAKE dataset at CIFAKE_DIR below)

Important:
- Class IDs are fixed: FAKE=0, REAL=1.
- Training augmentations are applied ONLY to training images.
- Original files are split before augmentation; no oversampling duplicates.
- If CIFAKE has a test/ folder, it is kept as an independent test set.
- Use varied, correctly labelled images. This is a classifier, not a guarantee
  that every unseen AI image can be identified correctly.
"""

import os
import random
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from torchvision import models, transforms
from PIL import Image, UnidentifiedImageError
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    classification_report, confusion_matrix, roc_auc_score, roc_curve
)
import matplotlib.pyplot as plt
import seaborn as sns
from tqdm import tqdm

# ------------------------- SETTINGS -------------------------
ROOT = Path(__file__).resolve().parent

# Change this only if CIFAKE is stored somewhere else.
CIFAKE_DIR = Path(r"C:\Users\Samruddhi Kumbhar\Downloads\CiFake")
CUSTOM_DIR = ROOT / "dataset"
MODEL_PATH = ROOT / "best_model.pth"
RESULTS_PATH = ROOT / "results.png"

SEED = 42
IMG_SIZE = 64          # Keep 64 to match the current DeepScan model pipeline.
BATCH_SIZE = 32
EPOCHS = 15
LEARNING_RATE = 0.0001
NUM_WORKERS = 0        # Safe for Windows.
CLASS_NAMES = ["FAKE", "REAL"]
VALID_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}

random.seed(SEED)
np.random.seed(SEED)
torch.manual_seed(SEED)
if torch.cuda.is_available():
    torch.cuda.manual_seed_all(SEED)

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print("=" * 64)
print("DeepScan | AI-generated vs Real Image Training")
print(f"Device: {DEVICE}")
print(f"Custom dataset: {CUSTOM_DIR}")
print(f"CIFAKE dataset: {CIFAKE_DIR}")
print(f"Saving model to: {MODEL_PATH}")
print("=" * 64)

# Keep normalization compatible with the existing DeepScan preprocessing.
train_transform = transforms.Compose([
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.RandomHorizontalFlip(p=0.5),
    transforms.RandomRotation(degrees=8),
    transforms.ColorJitter(brightness=0.12, contrast=0.12, saturation=0.08),
    transforms.ToTensor(),
    transforms.Normalize([0.5, 0.5, 0.5], [0.5, 0.5, 0.5]),
])
eval_transform = transforms.Compose([
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.ToTensor(),
    transforms.Normalize([0.5, 0.5, 0.5], [0.5, 0.5, 0.5]),
])


def list_images(folder):
    """Return supported image paths recursively, ignoring unreadable files."""
    folder = Path(folder)
    if not folder.exists():
        return []
    paths = []
    for path in folder.rglob("*"):
        if path.is_file() and path.suffix.lower() in VALID_EXTS:
            try:
                with Image.open(path) as im:
                    im.verify()
                paths.append(path)
            except (UnidentifiedImageError, OSError, ValueError):
                print(f"Skipping unreadable image: {path}")
    return sorted(paths)


def records_from_split(split_dir, source_name):
    """Read a folder containing FAKE/ and REAL/ subfolders."""
    split_dir = Path(split_dir)
    records = []
    for label_name, label_id in (("FAKE", 0), ("REAL", 1)):
        class_dir = split_dir / label_name
        found = list_images(class_dir)
        records.extend((p, label_id, source_name) for p in found)
        print(f"  {source_name}/{label_name}: {len(found)} images")
    return records


# ------------------------- DATA DISCOVERY -------------------------
train_records = []
official_test_records = []

# CIFAKE commonly has train/FAKE, train/REAL and test/FAKE, test/REAL.
if CIFAKE_DIR.exists():
    cifake_train_dir = CIFAKE_DIR / "train"
    cifake_test_dir = CIFAKE_DIR / "test"

    if cifake_train_dir.exists():
        print("\nLoading CIFAKE training split:")
        train_records.extend(records_from_split(cifake_train_dir, "CIFAKE"))
    else:
        print(f"WARNING: {cifake_train_dir} not found; CIFAKE skipped.")

    if cifake_test_dir.exists():
        print("\nLoading CIFAKE official test split:")
        official_test_records.extend(records_from_split(cifake_test_dir, "CIFAKE-test"))
else:
    print("\nCIFAKE path not found; will use dataset/ if it contains images.")

# Add custom images to the training pool; they are split before any augmentation.
if CUSTOM_DIR.exists():
    print("\nLoading your custom dataset:")
    custom_records = records_from_split(CUSTOM_DIR, "custom")
    train_records.extend(custom_records)
else:
    print(f"\nCustom dataset folder not found: {CUSTOM_DIR}")

if not train_records:
    raise RuntimeError(
        "\nNo training images found.\n"
        "Create PROJECT/dataset/FAKE and PROJECT/dataset/REAL and add images, "
        "or correct CIFAKE_DIR so it points to a CIFAKE folder containing "
        "train/FAKE and train/REAL."
    )

# Ensure both classes exist.
labels_present = {label for _, label, _ in train_records}
if labels_present != {0, 1}:
    raise RuntimeError(
        "Training data must contain images in BOTH FAKE and REAL folders. "
        f"Found labels: {labels_present}"
    )

# If official CIFAKE test exists, use it as the test set. Split the training
# pool into train/validation. Otherwise split all available records 70/15/15.
if official_test_records:
    test_records = official_test_records
    train_records, val_records = train_test_split(
        train_records,
        test_size=0.15,
        random_state=SEED,
        stratify=[r[1] for r in train_records],
    )
else:
    train_records, remainder = train_test_split(
        train_records,
        test_size=0.30,
        random_state=SEED,
        stratify=[r[1] for r in train_records],
    )
    val_records, test_records = train_test_split(
        remainder,
        test_size=0.50,
        random_state=SEED,
        stratify=[r[1] for r in remainder],
    )

def check_two_classes(records, split_name):
    labels = {label for _, label, _ in records}
    if labels != {0, 1}:
        raise RuntimeError(
            f"{split_name} split must include both FAKE and REAL images. "
            "Add more images to each class and rerun."
        )

check_two_classes(train_records, "Training")
check_two_classes(val_records, "Validation")
check_two_classes(test_records, "Test")

print("\nSplit sizes:")
print(f"  Train:      {len(train_records)}")
print(f"  Validation: {len(val_records)}")
print(f"  Test:       {len(test_records)}")


class ImageRecords(Dataset):
    def __init__(self, records, transform):
        self.records = records
        self.transform = transform

    def __len__(self):
        return len(self.records)

    def __getitem__(self, index):
        path, label, _source = self.records[index]
        with Image.open(path) as image:
            image = image.convert("RGB")
        return self.transform(image), torch.tensor(label, dtype=torch.long)


train_loader = DataLoader(
    ImageRecords(train_records, train_transform),
    batch_size=BATCH_SIZE, shuffle=True, num_workers=NUM_WORKERS
)
val_loader = DataLoader(
    ImageRecords(val_records, eval_transform),
    batch_size=BATCH_SIZE, shuffle=False, num_workers=NUM_WORKERS
)
test_loader = DataLoader(
    ImageRecords(test_records, eval_transform),
    batch_size=BATCH_SIZE, shuffle=False, num_workers=NUM_WORKERS
)

# ------------------------- MODEL -------------------------
def build_model():
    # ImageNet pretrained ResNet18, fine-tuning its later layers.
    try:
        net = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
    except Exception as exc:
        raise RuntimeError(
            "Could not load pretrained ResNet18 weights. Check internet access "
            "for the first run, or ensure torchvision's weights are cached."
        ) from exc

    for param in net.parameters():
        param.requires_grad = False
    for param in net.layer3.parameters():
        param.requires_grad = True
    for param in net.layer4.parameters():
        param.requires_grad = True

    net.fc = nn.Sequential(
        nn.Dropout(p=0.35),
        nn.Linear(net.fc.in_features, 2)
    )
    return net.to(DEVICE)

model = build_model()
criterion = nn.CrossEntropyLoss()
optimizer = torch.optim.AdamW(
    (p for p in model.parameters() if p.requires_grad),
    lr=LEARNING_RATE,
    weight_decay=1e-4,
)
scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
    optimizer, mode="min", patience=2, factor=0.5
)


def run_epoch(loader, training):
    model.train(training)
    total_loss, total_correct, total_count = 0.0, 0, 0

    with torch.set_grad_enabled(training):
        for images, labels in tqdm(loader, leave=False):
            images, labels = images.to(DEVICE), labels.to(DEVICE)
            if training:
                optimizer.zero_grad(set_to_none=True)

            outputs = model(images)
            loss = criterion(outputs, labels)

            if training:
                loss.backward()
                optimizer.step()

            count = labels.size(0)
            total_loss += loss.item() * count
            total_correct += (outputs.argmax(dim=1) == labels).sum().item()
            total_count += count

    return total_loss / max(total_count, 1), total_correct / max(total_count, 1)


history = {"train_loss": [], "val_loss": [], "train_acc": [], "val_acc": []}
best_val_loss = float("inf")
patience = 5
epochs_without_improvement = 0

print("\nStarting training. Keep this terminal open until it finishes.\n")
for epoch in range(1, EPOCHS + 1):
    train_loss, train_acc = run_epoch(train_loader, training=True)
    val_loss, val_acc = run_epoch(val_loader, training=False)
    scheduler.step(val_loss)

    history["train_loss"].append(train_loss)
    history["val_loss"].append(val_loss)
    history["train_acc"].append(train_acc)
    history["val_acc"].append(val_acc)

    print(
        f"Epoch {epoch:02d}/{EPOCHS} | "
        f"train loss {train_loss:.4f}, acc {train_acc:.2%} | "
        f"val loss {val_loss:.4f}, acc {val_acc:.2%}"
    )

    if val_loss < best_val_loss:
        best_val_loss = val_loss
        epochs_without_improvement = 0
        # Save the same state_dict structure expected by a standard ResNet18
        # whose fc is Dropout + Linear(512, 2).
        torch.save(model.state_dict(), MODEL_PATH)
        print(f"  Best model saved: {MODEL_PATH}")
    else:
        epochs_without_improvement += 1
        if epochs_without_improvement >= patience:
            print("Early stopping: validation loss has not improved.")
            break

# ------------------------- INDEPENDENT TEST EVALUATION -------------------------
if not MODEL_PATH.exists():
    raise RuntimeError("Training did not produce best_model.pth.")

model.load_state_dict(torch.load(MODEL_PATH, map_location=DEVICE))
model.eval()
all_labels, all_preds, all_real_probs = [], [], []

with torch.no_grad():
    for images, labels in tqdm(test_loader, desc="Final test"):
        outputs = model(images.to(DEVICE))
        probabilities = torch.softmax(outputs, dim=1)
        predictions = outputs.argmax(dim=1).cpu().numpy()
        all_labels.extend(labels.numpy().tolist())
        all_preds.extend(predictions.tolist())
        all_real_probs.extend(probabilities[:, 1].cpu().numpy().tolist())

print("\nFINAL TEST RESULTS")
print(classification_report(
    all_labels, all_preds, labels=[0, 1],
    target_names=CLASS_NAMES, zero_division=0
))
cm = confusion_matrix(all_labels, all_preds, labels=[0, 1])
print("Confusion matrix (rows=actual, columns=predicted; FAKE then REAL):")
print(cm)

try:
    auc_score = roc_auc_score(all_labels, all_real_probs)
    print(f"Test ROC-AUC: {auc_score:.4f}")
except ValueError:
    auc_score = None
    print("ROC-AUC unavailable: test set needs both classes.")

# Save training charts for project/report.
fig, axes = plt.subplots(1, 3, figsize=(16, 4.5))
epochs_range = range(1, len(history["train_loss"]) + 1)
axes[0].plot(epochs_range, history["train_loss"], label="Train")
axes[0].plot(epochs_range, history["val_loss"], label="Validation")
axes[0].set_title("Loss")
axes[0].set_xlabel("Epoch")
axes[0].legend()

axes[1].plot(epochs_range, history["train_acc"], label="Train")
axes[1].plot(epochs_range, history["val_acc"], label="Validation")
axes[1].set_title("Accuracy")
axes[1].set_xlabel("Epoch")
axes[1].legend()

sns.heatmap(
    cm, annot=True, fmt="d", cmap="Blues",
    xticklabels=CLASS_NAMES, yticklabels=CLASS_NAMES, ax=axes[2]
)
axes[2].set_title("Test Confusion Matrix")
axes[2].set_xlabel("Predicted")
axes[2].set_ylabel("Actual")

plt.tight_layout()
plt.savefig(RESULTS_PATH, dpi=160)
plt.close(fig)

print(f"\nTraining complete.")
print(f"Model: {MODEL_PATH}")
print(f"Charts: {RESULTS_PATH}")
print("Important: the reported test metrics are only meaningful if the images")
print("are correctly labelled, representative, and not duplicates across splits.")
