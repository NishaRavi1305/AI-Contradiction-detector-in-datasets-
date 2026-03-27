"""
contradiction.py — Graph-based contradiction detection.

A contradiction edge (i, j) satisfies:
    similarity(i, j) >= threshold  AND  label[i] != label[j]

This module identifies such edges, extracts contradiction metadata,
and ranks students by their local inconsistency.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import networkx as nx
from dataclasses import dataclass, field
from typing import List


@dataclass
class ContradictionEdge:
    node_i:        int
    node_j:        int
    similarity:    float
    label_i:       int
    label_j:       int

    @property
    def pair_key(self) -> tuple[int, int]:
        return (min(self.node_i, self.node_j), max(self.node_i, self.node_j))


@dataclass
class ContradictionReport:
    edges:             List[ContradictionEdge]
    node_scores:       dict[int, float]          # node → contradiction score
    total_edges:       int
    total_contradictions: int

    @property
    def contradiction_rate(self) -> float:
        return self.total_contradictions / max(self.total_edges, 1)

    @property
    def top_contradictory_nodes(self) -> list[tuple[int, float]]:
        """Top 10 nodes sorted by contradiction score descending."""
        return sorted(self.node_scores.items(), key=lambda x: -x[1])[:10]


def detect_contradictions(G: nx.Graph) -> ContradictionReport:
    """
    Traverse all edges in G and flag those connecting nodes with different labels.

    Contradiction score per node i:
        score_i = |{j : edge(i,j) is a contradiction}| / |{j : edge(i,j) exists}|

    A score of 1.0 means every similar neighbour has an opposite outcome.
    """
    contradiction_edges: List[ContradictionEdge] = []
    node_contra_count: dict[int, int] = {n: 0 for n in G.nodes()}
    node_total_count:  dict[int, int] = {n: 0 for n in G.nodes()}

    for i, j, data in G.edges(data=True):
        li = G.nodes[i]["label"]
        lj = G.nodes[j]["label"]
        w  = data["weight"]

        node_total_count[i] += 1
        node_total_count[j] += 1

        if li != lj:
            contradiction_edges.append(
                ContradictionEdge(
                    node_i=i, node_j=j,
                    similarity=round(w, 6),
                    label_i=li, label_j=lj,
                )
            )
            node_contra_count[i] += 1
            node_contra_count[j] += 1

    node_scores = {
        n: round(node_contra_count[n] / node_total_count[n], 6)
        if node_total_count[n] > 0 else 0.0
        for n in G.nodes()
    }

    return ContradictionReport(
        edges=contradiction_edges,
        node_scores=node_scores,
        total_edges=G.number_of_edges(),
        total_contradictions=len(contradiction_edges),
    )


def to_edges_dataframe(report: ContradictionReport, original_df: pd.DataFrame | None = None) -> pd.DataFrame:
    """Export contradiction edges to a DataFrame (optionally enriched with original features)."""
    rows = []
    for e in report.edges:
        row = {
            "node_i":       e.node_i,
            "node_j":       e.node_j,
            "similarity":   e.similarity,
            "label_i":      e.label_i,
            "label_j":      e.label_j,
        }
        rows.append(row)
    df = pd.DataFrame(rows).sort_values("similarity", ascending=False).reset_index(drop=True)

    if original_df is not None and not df.empty:
        num_cols = ["ssc_p", "hsc_p", "degree_p", "etest_p", "mba_p"]
        available = [c for c in num_cols if c in original_df.columns]
        if available:
            df_i = original_df[available].iloc[df["node_i"].values].reset_index(drop=True)
            df_j = original_df[available].iloc[df["node_j"].values].reset_index(drop=True)
            df_i.columns = [f"{c}_i" for c in df_i.columns]
            df_j.columns = [f"{c}_j" for c in df_j.columns]
            df = pd.concat([df, df_i, df_j], axis=1)

    return df


def to_scores_dataframe(
    report: ContradictionReport,
    labels: np.ndarray,
    original_df: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """Export per-node contradiction scores to a DataFrame."""
    nodes = list(report.node_scores.keys())
    rows = pd.DataFrame({
        "node_id":            nodes,
        "label":              labels[nodes],
        "contradiction_score": [report.node_scores[n] for n in nodes],
    })
    if original_df is not None:
        num_cols = ["ssc_p", "hsc_p", "degree_p", "etest_p", "mba_p"]
        available = [c for c in num_cols if c in original_df.columns]
        if available:
            feat_subset = original_df[available].iloc[nodes].reset_index(drop=True)
            rows = pd.concat([rows, feat_subset], axis=1)

    return rows.sort_values("contradiction_score", ascending=False).reset_index(drop=True)
