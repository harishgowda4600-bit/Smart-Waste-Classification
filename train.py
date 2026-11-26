from pathlib import Path
import json, random, csv
import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader, Subset, WeightedRandomSampler
from torchvision import datasets, transforms, models
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score

from src.common import ROOT, DATA_DIR, MODEL_DIR, REPORT_DIR, CHECKPOINT

SEED = 42
IMAGE_SIZE = 160
BATCH_SIZE = 32
EPOCHS_HEAD = 5
EPOCHS_FINE = 5
NUM_WORKERS = 0  # safest setting on Windows


def seed_everything(seed=SEED):
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed)
    if torch.cuda.is_available(): torch.cuda.manual_seed_all(seed)


def main():
    seed_everything()
    if not DATA_DIR.exists():
        raise FileNotFoundError(f'Image folders not found at {DATA_DIR}. First run: python extract_dataset.py')
    MODEL_DIR.mkdir(exist_ok=True); REPORT_DIR.mkdir(exist_ok=True)
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print('Training device:', device)
    print('Dataset:', DATA_DIR)

    train_tf = transforms.Compose([
        transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(12),
        transforms.ColorJitter(brightness=0.15, contrast=0.15, saturation=0.12),
        transforms.ToTensor(),
        transforms.Normalize([0.485,0.456,0.406],[0.229,0.224,0.225])
    ])
    eval_tf = transforms.Compose([
        transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)), transforms.ToTensor(),
        transforms.Normalize([0.485,0.456,0.406],[0.229,0.224,0.225])
    ])
    base = datasets.ImageFolder(DATA_DIR)
    if len(base.classes) != 12:
        print('WARNING: Expected 12 classes, found:', base.classes)
    labels = np.array(base.targets)
    indices = np.arange(len(base))
    train_idx, temp_idx = train_test_split(indices, test_size=0.20, random_state=SEED, stratify=labels)
    val_idx, test_idx = train_test_split(temp_idx, test_size=0.50, random_state=SEED, stratify=labels[temp_idx])

    train_ds_all = datasets.ImageFolder(DATA_DIR, transform=train_tf)
    eval_ds_all = datasets.ImageFolder(DATA_DIR, transform=eval_tf)
    train_ds = Subset(train_ds_all, train_idx.tolist())
    val_ds = Subset(eval_ds_all, val_idx.tolist())
    test_ds = Subset(eval_ds_all, test_idx.tolist())

    train_labels = labels[train_idx]
    counts = np.bincount(train_labels, minlength=len(base.classes))
    sample_weights = 1.0 / np.maximum(counts[train_labels], 1)
    sampler = WeightedRandomSampler(torch.as_tensor(sample_weights, dtype=torch.double), len(sample_weights), replacement=True)
    train_loader = DataLoader(train_ds, batch_size=BATCH_SIZE, sampler=sampler, num_workers=NUM_WORKERS)
    val_loader = DataLoader(val_ds, batch_size=BATCH_SIZE, shuffle=False, num_workers=NUM_WORKERS)
    test_loader = DataLoader(test_ds, batch_size=BATCH_SIZE, shuffle=False, num_workers=NUM_WORKERS)

    # Pretrained MobileNetV3-Small keeps computation relatively light.
    try:
        weights = models.MobileNet_V3_Small_Weights.DEFAULT
        model = models.mobilenet_v3_small(weights=weights)
    except Exception as exc:
        print('Could not download pretrained weights:', exc)
        print('Continuing with random initialisation; results may be substantially worse.')
        model = models.mobilenet_v3_small(weights=None)
    in_features = model.classifier[-1].in_features
    model.classifier[-1] = nn.Linear(in_features, len(base.classes))
    model = model.to(device)

    # Stage 1: freeze feature extractor and train classifier head.
    for p in model.features.parameters(): p.requires_grad = False
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(filter(lambda p: p.requires_grad, model.parameters()), lr=1e-3)
    scaler = torch.amp.GradScaler('cuda', enabled=(device.type == 'cuda'))

    best_acc = 0.0
    best_state = None
    def run_epoch(loader, training):
        model.train(training)
        total_loss=0.0; correct=0; total=0
        for images, targets in loader:
            images, targets = images.to(device), targets.to(device)
            if training: optimizer.zero_grad(set_to_none=True)
            with torch.set_grad_enabled(training):
                with torch.autocast(device_type=device.type, enabled=(device.type == 'cuda')):
                    outputs=model(images); loss=criterion(outputs, targets)
                if training:
                    scaler.scale(loss).backward(); scaler.step(optimizer); scaler.update()
            total_loss += loss.item()*targets.size(0)
            correct += (outputs.argmax(1)==targets).sum().item(); total += targets.size(0)
        return total_loss/max(total,1), correct/max(total,1)

    for epoch in range(EPOCHS_HEAD):
        tr_loss,tr_acc=run_epoch(train_loader,True); va_loss,va_acc=run_epoch(val_loader,False)
        print(f'Head epoch {epoch+1}/{EPOCHS_HEAD}: train_loss={tr_loss:.4f} train_acc={tr_acc:.4f} val_loss={va_loss:.4f} val_acc={va_acc:.4f}')
        if va_acc > best_acc: best_acc=va_acc; best_state={k:v.detach().cpu().clone() for k,v in model.state_dict().items()}

    # Stage 2: unfreeze final feature blocks for light fine-tuning.
    for p in model.features[-3:].parameters(): p.requires_grad = True
    optimizer = torch.optim.AdamW(filter(lambda p: p.requires_grad, model.parameters()), lr=1e-4)
    for epoch in range(EPOCHS_FINE):
        tr_loss,tr_acc=run_epoch(train_loader,True); va_loss,va_acc=run_epoch(val_loader,False)
        print(f'Fine-tune epoch {epoch+1}/{EPOCHS_FINE}: train_loss={tr_loss:.4f} train_acc={tr_acc:.4f} val_loss={va_loss:.4f} val_acc={va_acc:.4f}')
        if va_acc > best_acc: best_acc=va_acc; best_state={k:v.detach().cpu().clone() for k,v in model.state_dict().items()}

    if best_state is not None: model.load_state_dict(best_state)
    model.eval()
    all_true=[]; all_pred=[]
    with torch.no_grad():
        for images, targets in test_loader:
            outputs=model(images.to(device)); all_pred.extend(outputs.argmax(1).cpu().numpy().tolist()); all_true.extend(targets.numpy().tolist())
    test_acc=accuracy_score(all_true,all_pred)
    report=classification_report(all_true,all_pred,target_names=base.classes,output_dict=True,zero_division=0)
    (REPORT_DIR/'classification_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    cm=confusion_matrix(all_true,all_pred)
    with open(REPORT_DIR/'confusion_matrix.csv','w',newline='',encoding='utf-8') as f:
        writer=csv.writer(f); writer.writerow(['true/predicted']+base.classes)
        for name,row in zip(base.classes,cm): writer.writerow([name]+row.tolist())
    checkpoint={'state_dict':model.cpu().state_dict(),'class_names':base.classes,'image_size':IMAGE_SIZE,'test_accuracy':float(test_acc)}
    torch.save(checkpoint,CHECKPOINT)
    metadata={'class_names':base.classes,'image_size':IMAGE_SIZE,'test_accuracy':float(test_acc),'train_images':len(train_idx),'validation_images':len(val_idx),'test_images':len(test_idx),'architecture':'MobileNetV3-Small'}
    (MODEL_DIR/'metadata.json').write_text(json.dumps(metadata,indent=2),encoding='utf-8')
    print('\nTraining complete. Test accuracy:',f'{test_acc:.4f}')
    print('Saved model:',CHECKPOINT)
    print('Reports:',REPORT_DIR)
    print('Note: test accuracy is an estimate on this split, not a guarantee of real-world performance.')

if __name__=='__main__': main()
