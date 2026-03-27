"""
scoring.py — Composite contradiction scoring and node ranking.

Combines:
    • Graph-based contradiction score (from contradiction.py)
    • Cluster entropy score (from clustering.py)
    • Anomaly score (from IsolationForest)

into a single interpretable risk score per student.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from typing import Sequence


def isolation_scores(X: np.ndarray, contamination: float = 0.1, random_state: int = 42) -> np.ndarray:
    """
    Fit Isolation Forest and return anomaly scores normalised to [0, 1].
    Higher score = more anomalous.

    IsolationForest.score_samples returns negative average path lengths;
    we invert and rescale so 1 = most isolated.
    """
    iso = IsolationForest(contamination=contamination, random_state=random_state, n_estimators=200)
    iso.fit(X)
    raw = iso.score_samples(X)          # negative: −1 = most anomalous
    normalised = (-raw - (-raw).min()) / ((-raw).max() - (-raw).min() + 1e-9)
    return normalised.astype(np.float32)


def composite_score(
    contradiction_scores: np.ndarray,
    cluster_entropy:      np.ndarray,
    anomaly_scores:       np.ndarray,
    w_contra: float = 0.50,
    w_entropy: float = 0.30,
    w_anomaly: float = 0.20,
) -> np.ndarray:
    """
    Weighted composite risk score (all inputs should be in [0, 1]).

    score = w_contra * C + w_entropy * E + w_anomaly * A
    """
    assert abs(w_contra + w_entropy + w_anomaly - 1.0) < 1e-6, "Weights must sum to 1"
    return (
        w_contra * contradiction_scores +
        w_entropy * cluster_entropy +
        w_anomaly * anomaly_scores
    ).astype(np.float32)


def build_score_table(
    node_ids:             Sequence[int],
    labels:               np.ndarray,
    contradiction_scores: np.ndarray,
    cluster_labels:       np.ndarray,
    cluster_entropy_map:  dict[int, float],
    anomaly_scores:       np.ndarray,
    original_df:          pd.DataFrame | None = None,
) -> pd.DataFrame:
    """
    Assemble the full per-student score table.

    Parameters
    ----------
    cluster_entropy_map : {cluster_id: label_entropy}
    """
    node_ids = list(node_ids)
    n = len(node_ids)

    entropy_scores = np.array([
        cluster_entropy_map.get(int(cluster_labels[i]), 0.0) for i in node_ids
    ], dtype=np.float32)

    contra_arr = np.array([contradiction_scores[i] for i in node_ids], dtype=np.float32)
    anom_arr   = np.array([anomaly_scores[i] for i in node_ids], dtype=np.float32)

    comp = composite_score(contra_arr, entropy_scores, anom_arr)

    df = pd.DataFrame({
        "node_id":            node_ids,
        "true_label":         [int(labels[i]) for i in node_ids],
        "outcome":            ["Placed" if labels[i] == 1 else "Not Placed" for i in node_ids],
        "cluster_id":         [int(cluster_labels[i]) for i in node_ids],
        "contradiction_score": contra_arr.round(4),
        "cluster_entropy":    entropy_scores.round(4),
        "anomaly_score":      anom_arr.round(4),
        "composite_score":    comp.round(4),
    })

    if original_df is not None:
        num_cols = ["ssc_p", "hsc_p", "degree_p", "etest_p", "mba_p"]
        available = [c for c in num_cols if c in original_df.columns]
        if available:
            feat_subset = original_df[available].iloc[node_ids].reset_index(drop=True)
            df = pd.concat([df.reset_index(drop=True), feat_subset], axis=1)

    return df.sort_values("composite_score", ascending=False).reset_index(drop=True)


def risk_tier(score: float) -> str:
    if score >= 0.65:  return "HIGH"
    if score >= 0.40:  return "MEDIUM"
    return "LOW"
