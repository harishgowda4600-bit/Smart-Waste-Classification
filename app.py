from pathlib import Path
import io
import torch
from torch import nn
from torchvision import models, transforms
from PIL import Image, UnidentifiedImageError
from flask import Flask, render_template, request, jsonify
from src.common import (
    CHECKPOINT,
    RECOMMENDATIONS,
    RECYCLING_GUIDES,
    load_classification_report,
    load_metadata,
)

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024
DEVICE = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
model = None
metadata = None
preprocess = None


def load_model():
    global model, metadata, preprocess
    if model is not None:
        return
    metadata = load_metadata()
    checkpoint = torch.load(CHECKPOINT, map_location='cpu', weights_only=False)
    model = models.mobilenet_v3_small(weights=None)
    model.classifier[-1] = nn.Linear(model.classifier[-1].in_features, len(metadata['class_names']))
    model.load_state_dict(checkpoint['state_dict'])
    model.to(DEVICE).eval()
    s = metadata['image_size']
    preprocess = transforms.Compose([
        transforms.Resize((s, s)),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
    ])


def get_model_overview():
    try:
        meta = load_metadata()
    except FileNotFoundError:
        meta = None
    report = load_classification_report()
    return {
        'model_ready': meta is not None and CHECKPOINT.exists(),
        'architecture': meta.get('architecture', 'MobileNetV3-Small') if meta else 'MobileNetV3-Small',
        'test_accuracy': round(meta['test_accuracy'] * 100, 1) if meta and 'test_accuracy' in meta else None,
        'class_count': len(meta['class_names']) if meta else len(RECYCLING_GUIDES),
        'train_images': meta.get('train_images') if meta else None,
        'test_images': meta.get('test_images') if meta else None,
        'image_size': meta.get('image_size') if meta else 160,
        'per_class_f1': {
            k: round(v['f1-score'] * 100, 1)
            for k, v in (report or {}).items()
            if isinstance(v, dict) and 'f1-score' in v and k not in ('macro avg', 'weighted avg')
        },
    }


@app.get('/')
def home():
    return render_template(
        'index.html',
        overview=get_model_overview(),
        guides=RECYCLING_GUIDES,
    )


@app.get('/api/guides')
def get_guides():
    return jsonify({
        'guides': RECYCLING_GUIDES,
        'overview': get_model_overview(),
    })


@app.post('/predict')
def predict():
    if 'image' not in request.files or not request.files['image'].filename:
        return jsonify({'error': 'Please choose an image.'}), 400
    try:
        load_model()
        image = Image.open(io.BytesIO(request.files['image'].read())).convert('RGB')
        tensor = preprocess(image).unsqueeze(0).to(DEVICE)
        with torch.no_grad():
            probs = torch.softmax(model(tensor), dim=1)[0]
        score, index = torch.max(probs, dim=0)
        category = metadata['class_names'][index.item()]
        confidence = round(score.item() * 100, 2)
        confidence_level = 'high' if confidence >= 80 else ('medium' if confidence >= 55 else 'low')
        guide = RECYCLING_GUIDES.get(category, {
            'title': category.replace('-', ' ').title(),
            'stream': 'General Guidance',
            'stream_type': 'check_local',
            'bin_hint': 'Check local municipal waste guidance',
            'recyclability': 'Verify Locally',
            'summary': RECOMMENDATIONS.get(category, 'Check local municipal waste guidance.'),
            'prep_steps': ['Verify local sorting rules before placing in a collection bin.'],
            'dos': [],
            'donts': [],
            'reuse_tip': '',
            'impact': '',
        })
        top_predictions = []
        for i in torch.argsort(probs, descending=True)[:3].tolist():
            cand_key = metadata['class_names'][i]
            cand_guide = RECYCLING_GUIDES.get(cand_key, {})
            top_predictions.append({
                'class_key': cand_key,
                'category': cand_key.replace('-', ' ').title(),
                'confidence': round(probs[i].item() * 100, 2),
                'stream': cand_guide.get('stream', 'Waste Stream'),
                'stream_type': cand_guide.get('stream_type', 'check_local'),
            })
        return jsonify({
            'category': category.replace('-', ' ').title(),
            'class_key': category,
            'confidence': confidence,
            'confidence_level': confidence_level,
            'recommendation': RECOMMENDATIONS.get(category, 'Check local municipal waste guidance.'),
            'guide': guide,
            'top_predictions': top_predictions,
        })
    except (UnidentifiedImageError, OSError):
        return jsonify({'error': 'The uploaded file is not a readable image.'}), 400
    except FileNotFoundError as exc:
        return jsonify({'error': str(exc)}), 503
    except Exception as exc:
        return jsonify({'error': f'Prediction failed: {exc}'}), 500


@app.errorhandler(413)
def too_large(_):
    return jsonify({'error': 'Image is too large. Maximum upload size is 10 MB.'}), 413


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=False)
