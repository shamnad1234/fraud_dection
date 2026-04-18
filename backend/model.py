import joblib
import numpy as np
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")

BASE_DIR = Path(__file__).resolve().parent.parent

_model = None
_scaler = None

CATEGORY_MAP = {
    "grocery_pos": 0,
    "entertainment": 1,
    "food_dining": 2,
    "gas_transport": 3,
    "health_fitness": 4,
    "home": 5,
    "kids_pets": 6,
    "misc_net": 7,
    "misc_pos": 8,
    "personal_care": 9,
    "shopping_net": 10,
    "shopping_pos": 11,
    "travel": 12,
}

GENDER_MAP = {"M": 0, "F": 1}

STATE_MAP = {
    "AL": 0, "AK": 1, "AZ": 2, "AR": 3, "CA": 4, "CO": 5, "CT": 6,
    "DE": 7, "FL": 8, "GA": 9, "HI": 10, "ID": 11, "IL": 12, "IN": 13,
    "IA": 14, "KS": 15, "KY": 16, "LA": 17, "ME": 18, "MD": 19,
    "MA": 20, "MI": 21, "MN": 22, "MS": 23, "MO": 24, "MT": 25,
    "NE": 26, "NV": 27, "NH": 28, "NJ": 29, "NM": 30, "NY": 31,
    "NC": 32, "ND": 33, "OH": 34, "OK": 35, "OR": 36, "PA": 37,
    "RI": 38, "SC": 39, "SD": 40, "TN": 41, "TX": 42, "UT": 43,
    "VT": 44, "VA": 45, "WA": 46, "WV": 47, "WI": 48, "WY": 49,
}


def load_model():
    global _model, _scaler
    _model = joblib.load(BASE_DIR / "fraud_decisiontree.pkl")
    _scaler = joblib.load(BASE_DIR / "fraud_scale.pkl")


def predict(cc_num: int, category: str, amt: float, gender: str,
            zip_code: int, state: str, minutes_trans: float) -> dict:
    if _model is None or _scaler is None:
        raise RuntimeError("Model not loaded. Call load_model() first.")

    cat_encoded = CATEGORY_MAP.get(category.lower(), 0)
    gender_encoded = GENDER_MAP.get(gender.upper(), 0)
    state_encoded = STATE_MAP.get(state.upper(), 0)

    minutes_scaled = _scaler.transform([[minutes_trans]])[0][0]

    features = np.array([[
        cc_num,
        cat_encoded,
        amt,
        gender_encoded,
        zip_code,
        state_encoded,
        minutes_scaled,
    ]])

    # Use predict_proba + manual class lookup to avoid sklearn version mismatch
    # where classes_ may be a plain list instead of numpy array
    proba = _model.predict_proba(features)[0]
    classes = list(_model.classes_)

    # Find the index of class "1" (fraud)
    if "1" in classes:
        fraud_idx = classes.index("1")
    else:
        fraud_idx = 1  # fallback

    fraud_prob = float(proba[fraud_idx])
    predicted_idx = int(np.argmax(proba))
    prediction = classes[predicted_idx]

    is_fraud = prediction == "1"
    confidence = float(max(proba))

    return {
        "is_fraud": is_fraud,
        "label": "FRAUDULENT" if is_fraud else "LEGITIMATE",
        "confidence": confidence,
        "fraud_probability": fraud_prob,
        "prediction_raw": str(prediction),
    }
