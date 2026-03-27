"""
preprocess.py — Feature engineering, encoding, and normalization pipeline.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler, LabelEncoder
from typing import Tuple


NUMERIC_FEATURES = ["ssc_p", "hsc_p", "degree_p", "etest_p", "mba_p"]
CATEGORICAL_FEATURES = ["gender", "hsc_s", "degree_t", "workex", "specialisation"]
TARGET_COL = "status"


def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    required = set(NUMERIC_FEATURES + [TARGET_COL])
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Dataset missing required columns: {missing}")
    return df


def encode_target(series: pd.Series) -> np.ndarray:
    """Placed → 1, Not Placed → 0."""
    return (series.str.strip().str.lower() == "placed").astype(int).values


def encode_categoricals(df: pd.DataFrame) -> pd.DataFrame:
    """One-hot encode categorical features that exist in the dataset."""
    cats = [c for c in CATEGORICAL_FEATURES if c in df.columns]
    return pd.get_dummies(df, columns=cats, drop_first=True, dtype=float)


def scale_features(X: pd.DataFrame) -> Tuple[np.ndarray, StandardScaler]:
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    return X_scaled, scaler


def build_feature_matrix(
    df: pd.DataFrame,
    drop_salary: bool = True,
) -> Tuple[np.ndarray, np.ndarray, list[str]]:
    """
    Returns:
        X_scaled   — (n, d) float array, z-scored
        y          — (n,) int array, 0/1
        feat_names — list of feature column names
    """
    y = encode_target(df[TARGET_COL])

    df_enc = encode_categoricals(df.drop(columns=["sl_no"], errors="ignore"))

    # Remove target, salary, and any id-like leakage columns
    drop_cols = [TARGET_COL, "salary", "sl_no"]
    df_enc = df_enc.drop(columns=[c for c in drop_cols if c in df_enc.columns])

    feat_names = list(df_enc.select_dtypes(include=[np.number]).columns)
    X = df_enc[feat_names].fillna(df_enc[feat_names].median())

    X_scaled, _ = scale_features(X)
    return X_scaled, y, feat_names


def summary(df: pd.DataFrame) -> dict:
    counts = df[TARGET_COL].value_counts()
    return {
        "n_samples":    len(df),
        "n_placed":     int(counts.get("Placed", 0)),
        "n_not_placed": int(counts.get("Not Placed", 0)),
        "placement_rate": round(counts.get("Placed", 0) / len(df), 4),
        "features":     NUMERIC_FEATURES,
    }
