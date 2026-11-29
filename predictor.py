
import joblib
import pandas as pd
from pathlib import Path

# Locate the trained models
BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = BASE_DIR / "models"

# Load all trained files
tfidf = joblib.load(MODEL_DIR / "tfidf.pkl")
models = joblib.load(MODEL_DIR / "models.pkl")
encoders = joblib.load(MODEL_DIR / "encoders.pkl")
targets = joblib.load(MODEL_DIR / "targets.pkl")

# These are the original input columns used during training
TEXT_COLS = [
    "Object_Description",
    "Function_Description",
    "Program_Description",
    "Fund_Description",
    "Job_Title_Description",
    "Facility_or_Department",
    "SubFund_Description",
    "Sub_Object_Description",
    "Location_Description"
]

THRESHOLD = 0.60


def predict_budget(record):

    # Accept either a dictionary or a single text description
    if isinstance(record, str):
        record = {"Object_Description": record}

    # Prepare text in exactly the same order as training
    text = " ".join(
        str(record.get(col, "") or "")
        for col in TEXT_COLS
    )

    text = " ".join(text.split())

    if not text:
        raise ValueError("Please enter a budget description.")

    # Convert text using the trained TF-IDF vectorizer
    X = tfidf.transform([text])

    predictions = {}
    confidences = []

    # Predict all nine categories
    for col in targets:

        model = models[col]
        encoder = encoders[col]

        probabilities = model.predict_proba(X)[0]

        predicted_class = model.classes_[probabilities.argmax()]

        predicted_label = encoder.inverse_transform(
            [int(predicted_class)]
        )[0]

        confidence = float(probabilities.max())

        predictions[col] = {
            "prediction": str(predicted_label),
            "confidence": confidence
        }

        confidences.append(confidence)

    # Use the lowest confidence across all nine categories
    overall_confidence = min(confidences)

    # Initial escalation rule
    status = (
        "Human Review"
        if overall_confidence < THRESHOLD
        else "Auto Approved"
    )

    return {
        "predictions": predictions,
        "overall_confidence": overall_confidence,
        "status": status
    }
