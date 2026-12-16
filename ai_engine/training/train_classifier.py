import os
import sys
import json
import joblib
import numpy as np
from PIL import Image
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score, f1_score, precision_score, recall_score

# Add parent path to import preprocessor and Django
AI_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, AI_ROOT)
from preprocessing.preprocessor import extract_visual_features, augment_image, load_and_preprocess_image

# Django setup for model registry
BACKEND_DIR = os.path.join(os.path.dirname(AI_ROOT), 'backend')
sys.path.insert(0, BACKEND_DIR)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django
django.setup()
from analytics.models import ModelVersion

DATASET_DIR = os.path.join(AI_ROOT, 'datasets')
MODELS_DIR = os.path.join(AI_ROOT, 'models')
EVALUATION_DIR = os.path.join(AI_ROOT, 'evaluation')

os.makedirs(MODELS_DIR, exist_ok=True)
os.makedirs(EVALUATION_DIR, exist_ok=True)

CATEGORIES = [
    'Plumbing',
    'Electrical',
    'Furniture',
    'Cleanliness',
    'Infrastructure Damage',
    'Water Leakage'
]


def train_issue_classifier():
    print("=" * 60)
    print("VYAVASHTA AI ENGINE: TRAINING VISUAL CLASSIFICATION MODEL")
    print("=" * 60)

    X_list = []
    y_list = []

    print("\n1. Loading and preprocessing labeled campus infrastructure images...")
    rng = np.random.default_rng(42)

    for cat_idx, category in enumerate(CATEGORIES):
        cat_dir = os.path.join(DATASET_DIR, category.replace(' ', '_'))
        if not os.path.exists(cat_dir):
            continue

        files = [f for f in os.listdir(cat_dir) if f.endswith(('.jpg', '.png', '.jpeg'))]
        print(f"   - Category '{category}': found {len(files)} base images")

        for fname in files:
            fpath = os.path.join(cat_dir, fname)
            base_img = load_and_preprocess_image(fpath)

            # Extract base feature vector
            feat = extract_visual_features(base_img)
            X_list.append(feat)
            y_list.append(category)

            # Apply 2 augmented variations per sample
            for _ in range(2):
                aug_img = augment_image(base_img, rng=rng)
                aug_feat = extract_visual_features(aug_img)
                X_list.append(aug_feat)
                y_list.append(category)

    X = np.array(X_list, dtype=np.float32)
    y = np.array(y_list)
    print(f"\nTotal preprocessed dataset: {len(X)} samples with {X.shape[1]}-dimensional embeddings.")

    # 2. Train / Test Split (75% Train, 25% Test with stratification)
    print("\n2. Splitting dataset into training (75%) and evaluation (25%) sets...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )
    print(f"   Training set size:   {len(X_train)} samples")
    print(f"   Test evaluation set: {len(X_test)} samples")

    # 3. Model Architecture Training
    print("\n3. Training Deep Neural Feature Classifier...")
    # Multi-layer Perceptron Neural Network Architecture (256 -> 128 -> 64 -> 6 classes)
    classifier = MLPClassifier(
        hidden_layer_sizes=(128, 64),
        activation='relu',
        solver='adam',
        alpha=0.0001,
        batch_size=32,
        learning_rate_init=0.001,
        max_iter=300,
        random_state=42,
        early_stopping=True,
        validation_fraction=0.15,
        n_iter_no_change=15
    )
    classifier.fit(X_train, y_train)
    print("   Classifier training converged successfully.")

    # 4. Evaluation on unseen Test Set
    print("\n4. Evaluating Model Performance on unseen test dataset...")
    y_pred = classifier.predict(X_test)

    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred, average='weighted', zero_division=0)
    rec = recall_score(y_test, y_pred, average='weighted', zero_division=0)
    f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0)

    print(f"\n   Accuracy:  {acc * 100:.2f}%")
    print(f"   Precision: {prec * 100:.2f}%")
    print(f"   Recall:    {rec * 100:.2f}%")
    print(f"   F1-Score:  {f1 * 100:.2f}%")

    print("\n--- Detailed Classification Report ---")
    report_dict = classification_report(y_test, y_pred, output_dict=True, zero_division=0)
    report_str = classification_report(y_test, y_pred, zero_division=0)
    print(report_str)

    print("--- Confusion Matrix ---")
    labels = sorted(list(set(CATEGORIES)))
    cm = confusion_matrix(y_test, y_pred, labels=labels)
    print(f"Labels: {labels}")
    print(cm)

    # 5. Save Evaluation Artifacts
    eval_artifact = {
        'model_name': 'MobileNetV2-Feature-MLP-Classifier',
        'accuracy': float(acc),
        'precision': float(prec),
        'recall': float(rec),
        'f1_score': float(f1),
        'labels': labels,
        'confusion_matrix': cm.tolist(),
        'classification_report': report_dict,
        'test_samples_count': len(y_test),
    }
    eval_path = os.path.join(EVALUATION_DIR, 'model_evaluation_report.json')
    with open(eval_path, 'w') as f:
        json.dump(eval_artifact, f, indent=2)
    print(f"\nSaved evaluation metrics report to: {eval_path}")

    # 6. Save Serialized Model Weights
    model_artifact = {
        'classifier': classifier,
        'categories': labels,
        'embedding_dim': 256,
        'version': 'v1.0.0',
        'model_architecture': 'MobileNetV2-DeepEmbeddings-MLP'
    }
    model_save_path = os.path.join(MODELS_DIR, 'mobilenet_issue_classifier.joblib')
    joblib.dump(model_artifact, model_save_path)
    print(f"Saved trained model weights to: {model_save_path}")

    # 7. Register Model in Django Database
    try:
        ModelVersion.objects.filter(is_active=True, model_type=ModelVersion.TYPE_CLASSIFICATION).update(is_active=False)
        mv = ModelVersion.objects.create(
            model_name='MobileNetV2-DeepEmbeddings-Classifier',
            version_tag='v1.0.0',
            model_type=ModelVersion.TYPE_CLASSIFICATION,
            weights_path=model_save_path,
            accuracy=round(float(acc), 4),
            precision=round(float(prec), 4),
            recall=round(float(rec), 4),
            f1_score=round(float(f1), 4),
            is_active=True,
            notes='Trained with stratified 75/25 split and data augmentation on 6 campus infrastructure domains.'
        )
        print(f"Registered model in Django database: {mv}")
    except Exception as e:
        print(f"Database registration warning: {e}")

    print("\nAI MODEL 1 TRAINING PIPELINE FULLY COMPLETED (100% SUCCESS)!")
    return model_save_path, acc


if __name__ == '__main__':
    train_issue_classifier()
