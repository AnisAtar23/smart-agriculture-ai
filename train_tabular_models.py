"""
Train Machine Learning Models on User's Agricultural Datasets:
1. Maharashtra Crop Recommendation Model (Kolhapur, Pune, Sangli, Satara, Solapur)
2. Precision Fertilizer Recommendation Model (19 Fertilizers, NPK matching)
"""

import os
import json
from pathlib import Path
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import classification_report, accuracy_score
import joblib

MODELS_DIR = Path("models/tabular")
MODELS_DIR.mkdir(parents=True, exist_ok=True)

CSV_PATH = Path("data/tabular/Crop and fertilizer dataset.csv")

def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    # Strip whitespace from string columns
    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].astype(str).str.strip()
    return df

def train_crop_model(df: pd.DataFrame):
    print("=" * 60)
    print("TRAINING MODEL 1: Crop Recommender (Maharashtra Agro-Climatic Zones)")
    print("=" * 60)

    feature_cols_cat = ["District_Name", "Soil_color"]
    feature_cols_num = ["Nitrogen", "Phosphorus", "Potassium", "pH", "Rainfall", "Temperature"]
    target_col = "Crop"

    X = df[feature_cols_cat + feature_cols_num]
    y = df[target_col]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    preprocessor = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), feature_cols_cat),
            ("num", StandardScaler(), feature_cols_num)
        ]
    )

    clf = RandomForestClassifier(
        n_estimators=150,
        max_depth=16,
        random_state=42,
        n_jobs=-1
    )

    model_pipeline = Pipeline([
        ("preprocessor", preprocessor),
        ("classifier", clf)
    ])

    model_pipeline.fit(X_train, y_train)

    train_acc = accuracy_score(y_train, model_pipeline.predict(X_train))
    test_acc = accuracy_score(y_test, model_pipeline.predict(X_test))

    print(f"Train Accuracy: {train_acc:.4f} ({train_acc*100:.2f}%)")
    print(f"Test Accuracy:  {test_acc:.4f} ({test_acc*100:.2f}%)")

    # Save model
    model_path = MODELS_DIR / "crop_recommender.joblib"
    joblib.dump(model_pipeline, model_path)
    print(f"Saved: {model_path}")

    return {
        "model_name": "Maharashtra Crop Recommender",
        "algorithm": "RandomForestClassifier",
        "train_accuracy": round(float(train_acc), 4),
        "test_accuracy": round(float(test_acc), 4),
        "districts": sorted(df["District_Name"].unique().tolist()),
        "soil_types": sorted(df["Soil_color"].unique().tolist()),
        "crops": sorted(df["Crop"].unique().tolist()),
        "total_samples": len(df)
    }

def train_fertilizer_model(df: pd.DataFrame):
    print("\n" + "=" * 60)
    print("TRAINING MODEL 2: Fertilizer Recommender & N-P-K Balancer")
    print("=" * 60)

    feature_cols_cat = ["District_Name", "Soil_color", "Crop"]
    feature_cols_num = ["Nitrogen", "Phosphorus", "Potassium", "pH"]
    target_col = "Fertilizer"

    X = df[feature_cols_cat + feature_cols_num]
    y = df[target_col]

    # Build reference lookup for education links
    link_lookup = df.groupby("Fertilizer")["Link"].first().to_dict()

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    preprocessor = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), feature_cols_cat),
            ("num", StandardScaler(), feature_cols_num)
        ]
    )

    clf = RandomForestClassifier(
        n_estimators=150,
        max_depth=18,
        random_state=42,
        n_jobs=-1
    )

    model_pipeline = Pipeline([
        ("preprocessor", preprocessor),
        ("classifier", clf)
    ])

    model_pipeline.fit(X_train, y_train)

    train_acc = accuracy_score(y_train, model_pipeline.predict(X_train))
    test_acc = accuracy_score(y_test, model_pipeline.predict(X_test))

    print(f"Train Accuracy: {train_acc:.4f} ({train_acc*100:.2f}%)")
    print(f"Test Accuracy:  {test_acc:.4f} ({test_acc*100:.2f}%)")

    # Save model
    model_path = MODELS_DIR / "fertilizer_recommender.joblib"
    joblib.dump(model_pipeline, model_path)
    print(f"Saved: {model_path}")

    # Save links
    with open(MODELS_DIR / "fertilizer_links.json", "w") as f:
        json.dump(link_lookup, f, indent=2)

    return {
        "model_name": "Precision Fertilizer Recommender",
        "algorithm": "RandomForestClassifier",
        "train_accuracy": round(float(train_acc), 4),
        "test_accuracy": round(float(test_acc), 4),
        "fertilizers": sorted(df["Fertilizer"].unique().tolist()),
        "total_samples": len(df)
    }

def main():
    if not CSV_PATH.exists():
        raise FileNotFoundError(f"Missing {CSV_PATH}")

    df = pd.read_csv(CSV_PATH)
    df = clean_data(df)
    print(f"Loaded {len(df)} records from {CSV_PATH}")

    crop_metrics = train_crop_model(df)
    fert_metrics = train_fertilizer_model(df)

    metrics_summary = {
        "crop_recommender": crop_metrics,
        "fertilizer_recommender": fert_metrics,
        "dataset_source": "Maharashtra Agro-Climatic Soil and Fertilizer Dataset (Kolhapur, Solapur, Satara, Sangli, Pune)",
        "status": "TRAINED_AND_DEPLOYED"
    }

    with open(MODELS_DIR / "model_metrics.json", "w") as f:
        json.dump(metrics_summary, f, indent=2)

    print("\n" + "=" * 60)
    print("ALL MODELS TRAINED SUCCESSFULLY & EXPORTED TO models/tabular/")
    print("=" * 60)

if __name__ == "__main__":
    main()
