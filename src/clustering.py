"""
clustering.py — Cluster-level inconsistency analysis.

Clusters similar students together (KMeans or DBSCAN) then measures
label entropy within each cluster. A high-entropy cluster is a region
of feature space where outcomes are mixed — a structural signal of
decision inconsistency, not just pairwise noise.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from dataclasses import dataclass
from typing import Literal
from sklearn.cluster import KMeans, DBSCAN
from sklearn.metrics import silhouette_score
from scipy.stats import entropy as scipy_entropy


ClusterMethod = Literal["kmeans", "dbscan"]


@dataclass
class ClusterSummary:
    cluster_id:        int
    size:              int
    n_placed:          int
    n_not_placed:      int
    placement_rate:    float
    label_entropy:     float       # Shannon entropy of label distribution
    inconsistency:     float       # normalised inconsistency ∈ [0, 1]
    is_mixed:          bool        # True if entropy > mixed_threshold

    @property
    def majority_label(self) -> str:
        return "Placed" if self.placement_rate >= 0.5 else "Not Placed"


def _label_entropy(labels: np.ndarray) -> float:
    """Shannon entropy of a binary label distribution, normalised to [0, 1]."""
    counts = np.bincount(labels, minlength=2)
    probs = counts / counts.sum()
    probs = probs[probs > 0]
    if len(probs) == 1:
        return 0.0
    return float(scipy_entropy(probs) / np.log(2))  # max = 1.0 at 50/50


def run_kmeans(X: np.ndarray, k: int = 5, random_state: int = 42) -> np.ndarray:
    km = KMeans(n_clusters=k, random_state=random_state, n_init="auto")
    return km.fit_predict(X)


def run_dbscan(X: np.ndarray, eps: float = 0.8, min_samples: int = 5) -> np.ndarray:
    db = DBSCAN(eps=eps, min_samples=min_samples, metric="euclidean")
    return db.fit_predict(X)


def auto_k(X: np.ndarray, k_range: range = range(3, 9)) -> int:
    """Select k that maximises silhouette score via grid scan."""
    best_k, best_score = 3, -1.0
    for k in k_range:
        labels = run_kmeans(X, k=k)
        if len(set(labels)) < 2:
            continue
        s = silhouette_score(X, labels, sample_size=min(len(X), 500))
        if s > best_score:
            best_k, best_score = k, s
    return best_k


def cluster_analysis(
    X: np.ndarray,
    y: np.ndarray,
    method: ClusterMethod = "kmeans",
    k: int | None = None,
    eps: float = 0.8,
    min_samples: int = 5,
    mixed_threshold: float = 0.75,
    auto_select_k: bool = True,
) -> tuple[np.ndarray, list[ClusterSummary]]:
    """
    Cluster students and compute per-cluster inconsistency.

    Returns
    -------
    cluster_labels : (n,) int array — cluster assignment (-1 = noise in DBSCAN)
    summaries      : list of ClusterSummary, sorted by label_entropy descending
    """
    if method == "kmeans":
        if k is None and auto_select_k:
            k = auto_k(X)
        cluster_labels = run_kmeans(X, k=k or 5)
    elif method == "dbscan":
        cluster_labels = run_dbscan(X, eps=eps, min_samples=min_samples)
    else:
        raise ValueError(f"Unknown method '{method}'")

    summaries: list[ClusterSummary] = []
    unique_clusters = sorted(set(cluster_labels))

    for cid in unique_clusters:
        mask = cluster_labels == cid
        cluster_y = y[mask]
        n = int(mask.sum())
        n_placed = int((cluster_y == 1).sum())
        n_not = n - n_placed
        p_rate = n_placed / max(n, 1)
        ent = _label_entropy(cluster_y)

        summaries.append(ClusterSummary(
            cluster_id=cid,
            size=n,
            n_placed=n_placed,
            n_not_placed=n_not,
            placement_rate=round(p_rate, 4),
            label_entropy=round(ent, 4),
            inconsistency=round(ent, 4),   # synonym; could weight by size
            is_mixed=(ent >= mixed_threshold),
        ))

    summaries.sort(key=lambda s: -s.label_entropy)
    return cluster_labels, summaries


def to_cluster_dataframe(summaries: list[ClusterSummary]) -> pd.DataFrame:
    return pd.DataFrame([
        {
            "cluster_id":     s.cluster_id,
            "size":           s.size,
            "n_placed":       s.n_placed,
            "n_not_placed":   s.n_not_placed,
            "placement_rate": s.placement_rate,
            "label_entropy":  s.label_entropy,
            "inconsistency":  s.inconsistency,
            "is_mixed":       s.is_mixed,
            "majority_label": s.majority_label,
        }
        for s in summaries
    ])
