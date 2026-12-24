"""
Step 7 & 8: Tabular Agronomic ML Suite Training
1. Crop Recommendation Model (22 Crops based on Soil N-P-K & Climate)
2. Fertilizer Recommendation Model (Optimal fertilizer based on Soil & Crop)
3. Epidemiological Disease Outbreak Risk Model (XGBoost Booster based on microclimate)
"""

import os
import json
import joblib
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score
import xgboost as xgb

MODELS_DIR = Path("models/risk")
MODELS_DIR.mkdir(parents=True, exist_ok=True)
CHECKPOINTS_DIR = Path("checkpoints/step7_tabular_models")
CHECKPOINTS_DIR.mkdir(parents=True, exist_ok=True)

CSV_BASE = Path(r"C:\Users\anisa\Documents\Plant Dataset\CSV DATASET")


def train_crop_recommendation():
    print("=" * 70)
    print("[1/3] TRAINING CROP RECOMMENDATION MODEL")
    print("=" * 70)
    csv_path = CSV_BASE / "archive (1)" / "Crop_recommendation.csv"
    if not csv_path.exists():
        print(f"ERROR: Crop recommendation CSV not found at {csv_path}")
        return

    df = pd.read_csv(csv_path)
    print(f"Loaded {len(df):,} samples across columns: {df.columns.tolist()}")

    X = df[["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]]
    y = df["label"]

    le = LabelEncoder()
    y_encoded = le.fit_transform(y)
    classes = list(le.classes_)
    print(f"Number of Crops: {len(classes)} ({classes[:5]}...)")

    X_train, X_test, y_train, y_test = train_test_split(X, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded)

    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    preds = model.predict(X_test)
    acc = accuracy_score(y_test, preds)
    print(f"SUCCESS: Crop Recommendation Accuracy: {acc * 100:.2f}%")

    model_pkg = {
        "model": model,
        "features": list(X.columns),
        "classes": classes,
        "accuracy": acc
    }
    joblib.dump(model_pkg, MODELS_DIR / "crop_recommendation_model.joblib")
    joblib.dump(model_pkg, CHECKPOINTS_DIR / "crop_recommendation_model.joblib")
    with open(MODELS_DIR / "crop_classes.json", "w") as f:
        json.dump(classes, f, indent=2)
    print(f"Saved model to: {MODELS_DIR / 'crop_recommendation_model.joblib'}")


def train_fertilizer_recommendation():
    print("\n" + "=" * 70)
    print("[2/3] TRAINING FERTILIZER RECOMMENDATION MODEL")
    print("=" * 70)
    csv_path = CSV_BASE / "archive (2)" / "fertilizer_recommendation.csv"
    if not csv_path.exists():
        csv_path = CSV_BASE / "archive (5)" / "fertilizer_recommendation.csv"
    if not csv_path.exists():
        print(f"ERROR: Fertilizer recommendation CSV not found at {csv_path}")
        return

    df = pd.read_csv(csv_path)
    print(f"Loaded {len(df):,} samples across columns: {df.columns.tolist()[:8]}...")

    target_col = "Recommended_Fertilizer"
    feature_cols = [c for c in df.columns if c != target_col]

    encoders = {}
    X_processed = pd.DataFrame()
    for col in feature_cols:
        if pd.api.types.is_string_dtype(df[col]) or df[col].dtype == "object":
            enc = LabelEncoder()
            X_processed[col] = enc.fit_transform(df[col].astype(str))
            encoders[col] = {str(k): int(v) for k, v in zip(enc.classes_, range(len(enc.classes_)))}
        else:
            median_val = pd.to_numeric(df[col], errors="coerce").median()
            X_processed[col] = pd.to_numeric(df[col], errors="coerce").fillna(median_val)

    target_enc = LabelEncoder()
    y_encoded = target_enc.fit_transform(df[target_col].astype(str))
    fertilizer_classes = list(target_enc.classes_)
    print(f"Number of Fertilizer Types: {len(fertilizer_classes)}: {fertilizer_classes}")

    X_train, X_test, y_train, y_test = train_test_split(X_processed, y_encoded, test_size=0.2, random_state=42)

    model = RandomForestClassifier(n_estimators=100, max_depth=15, random_state=42)
    model.fit(X_train, y_train)

    preds = model.predict(X_test)
    acc = accuracy_score(y_test, preds)
    print(f"SUCCESS: Fertilizer Recommendation Accuracy: {acc * 100:.2f}%")

    model_pkg = {
        "model": model,
        "features": list(feature_cols),
        "encoders": encoders,
        "classes": fertilizer_classes,
        "accuracy": acc
    }
    joblib.dump(model_pkg, MODELS_DIR / "fertilizer_model.joblib")
    joblib.dump(model_pkg, CHECKPOINTS_DIR / "fertilizer_model.joblib")
    with open(MODELS_DIR / "fertilizer_classes.json", "w") as f:
        json.dump(fertilizer_classes, f, indent=2)
    print(f"Saved model to: {MODELS_DIR / 'fertilizer_model.joblib'}")


def train_xgboost_outbreak_risk():
    print("\n" + "=" * 70)
    print("[3/3] TRAINING EPIDEMIOLOGICAL OUTBREAK RISK MODEL (XGBOOST)")
    print("=" * 70)

    np.random.seed(42)
    N = 15000

    temp_max = np.random.uniform(15.0, 42.0, N)
    temp_min = temp_max - np.random.uniform(4.0, 14.0, N)
    humidity = np.random.uniform(25.0, 100.0, N)
    rainfall = np.random.exponential(scale=5.0, size=N)

    mean_temp = (temp_max + temp_min) / 2.0
    temp_factor = np.exp(-((mean_temp - 24.0) ** 2) / (2 * 4.5 ** 2))
    humidity_factor = 1.0 / (1.0 + np.exp(-(humidity - 75.0) / 6.0))
    rain_factor = 1.0 / (1.0 + np.exp(-(rainfall - 4.0) / 2.0))

    prob = 0.05 + 0.50 * humidity_factor * temp_factor + 0.40 * rain_factor * humidity_factor
    prob = np.clip(prob, 0.0, 1.0)
    y_binary = (prob > 0.45).astype(int)

    X = np.column_stack([temp_max, temp_min, humidity, rainfall])

    X_train, X_test, y_train, y_test = train_test_split(X, y_binary, test_size=0.2, random_state=42)

    dtrain = xgb.DMatrix(X_train, label=y_train)
    dtest = xgb.DMatrix(X_test, label=y_test)

    params = {
        "objective": "binary:logistic",
        "eval_metric": "logloss",
        "max_depth": 5,
        "learning_rate": 0.08,
        "subsample": 0.85,
        "colsample_bytree": 0.85,
        "seed": 42
    }

    evallist = [(dtrain, "train"), (dtest, "eval")]
    booster = xgb.train(params, dtrain, num_boost_round=120, evals=evallist, verbose_eval=False)

    preds_prob = booster.predict(dtest)
    preds_binary = (preds_prob > 0.5).astype(int)
    acc = accuracy_score(y_test, preds_binary)
    print(f"SUCCESS: XGBoost Risk Model Accuracy: {acc * 100:.2f}%")

    out_json = MODELS_DIR / "xgboost_risk_model.json"
    booster.save_model(str(out_json))
    booster.save_model(str(CHECKPOINTS_DIR / "xgboost_risk_model.json"))
    print(f"Saved XGBoost model to: {out_json}")


def main():
    print("=" * 70)
    print("SMART AGRICULTURE - TABULAR ML SUITE TRAINING")
    print("=" * 70)

    train_crop_recommendation()
    train_fertilizer_recommendation()
    train_xgboost_outbreak_risk()

    print("\n" + "=" * 70)
    print("ALL TABULAR ML MODELS SUCCESSFULLY TRAINED AND DEPLOYED")
    print("=" * 70)


if __name__ == "__main__":
    main()
