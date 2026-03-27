"""
similarity.py — Multi-metric pairwise similarity computation.

Supports:
    • Cosine similarity    (angular closeness in feature space)
    • Gaussian RBF kernel  (Euclidean-based, locally sensitive)
    • Combined             (configurable weighted blend)

All metrics return symmetric (n × n) float32 matrices in [0, 1].
"""
from __future__ import annotations

import numpy as np
from sklearn.metrics.pairwise import (
    cosine_similarity,
    euclidean_distances,
)
from typing import Literal


MetricName = Literal["cosine", "euclidean_rbf", "combined"]


def cosine_sim(X: np.ndarray) -> np.ndarray:
    """Cosine similarity matrix. Already in [-1, 1]; clip to [0, 1]."""
    S = cosine_similarity(X).astype(np.float32)
    return np.clip(S, 0.0, 1.0)


def euclidean_rbf_sim(X: np.ndarray, gamma: float | None = None) -> np.ndarray:
    """
    Gaussian RBF similarity: S_ij = exp(-γ · ||x_i - x_j||²).
    If gamma is None, uses the median-heuristic: γ = 1 / (2 * median_dist²).
    """
    D = euclidean_distances(X, squared=True).astype(np.float32)
    if gamma is None:
        median_sq = float(np.median(D[D > 0]))
        gamma = 1.0 / (2.0 * median_sq + 1e-9)
    S = np.exp(-gamma * D)
    np.fill_diagonal(S, 1.0)
    return S.astype(np.float32)


def combined_sim(
    X: np.ndarray,
    alpha: float = 0.5,
    gamma: float | None = None,
) -> np.ndarray:
    """
    Weighted average of cosine and RBF similarities.
    alpha controls the cosine weight (1 - alpha for RBF).
    """
    S_cos = cosine_sim(X)
    S_rbf = euclidean_rbf_sim(X, gamma=gamma)
    return (alpha * S_cos + (1.0 - alpha) * S_rbf).astype(np.float32)


def compute_similarity(
    X: np.ndarray,
    metric: MetricName = "combined",
    alpha: float = 0.5,
    gamma: float | None = None,
) -> np.ndarray:
    """
    Unified entry point.

    Returns a symmetric (n, n) float32 similarity matrix.
    """
    dispatch = {
        "cosine":        lambda: cosine_sim(X),
        "euclidean_rbf": lambda: euclidean_rbf_sim(X, gamma=gamma),
        "combined":      lambda: combined_sim(X, alpha=alpha, gamma=gamma),
    }
    if metric not in dispatch:
        raise ValueError(f"Unknown metric '{metric}'. Choose from {list(dispatch)}")
    return dispatch[metric]()


def similarity_stats(S: np.ndarray) -> dict:
    """Descriptive statistics on upper-triangle similarities (self-pairs excluded)."""
    upper = S[np.triu_indices_from(S, k=1)]
    return {
        "mean":   round(float(upper.mean()), 4),
        "std":    round(float(upper.std()),  4),
        "min":    round(float(upper.min()),  4),
        "p25":    round(float(np.percentile(upper, 25)), 4),
        "median": round(float(np.median(upper)), 4),
        "p75":    round(float(np.percentile(upper, 75)), 4),
        "max":    round(float(upper.max()),  4),
    }
