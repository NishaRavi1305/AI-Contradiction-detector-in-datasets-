"""
graph_builder.py — Construct a weighted similarity graph from the similarity matrix.

Nodes  : students (indexed 0 … n-1)
Edges  : pairs (i, j) where similarity(i, j) ≥ threshold
Weights: the similarity score itself

The graph is the central data structure for all downstream analysis.
"""
from __future__ import annotations

import numpy as np
import networkx as nx
from typing import Iterable


def build_similarity_graph(
    S: np.ndarray,
    labels: np.ndarray,
    threshold: float = 0.80,
) -> nx.Graph:
    """
    Build a NetworkX graph from a pairwise similarity matrix.

    Parameters
    ----------
    S         : (n, n) float32 similarity matrix (symmetric, diag = 1)
    labels    : (n,) int array — placement labels (0 / 1)
    threshold : minimum similarity for an edge to be created

    Returns
    -------
    G : nx.Graph with node attributes 'label' and edge attributes 'weight'
    """
    n = S.shape[0]
    G = nx.Graph()

    # Add nodes with label metadata
    for i in range(n):
        G.add_node(i, label=int(labels[i]))

    # Add edges — upper triangle only (graph is undirected)
    rows, cols = np.where(np.triu(S, k=1) >= threshold)
    for i, j in zip(rows.tolist(), cols.tolist()):
        G.add_edge(int(i), int(j), weight=float(S[i, j]))

    return G


def graph_stats(G: nx.Graph) -> dict:
    """High-level structural stats for reporting."""
    degrees = [d for _, d in G.degree()]
    weights = [d["weight"] for *_, d in G.edges(data=True)]
    return {
        "n_nodes":        G.number_of_nodes(),
        "n_edges":        G.number_of_edges(),
        "density":        round(nx.density(G), 4),
        "mean_degree":    round(float(np.mean(degrees)), 2) if degrees else 0,
        "max_degree":     max(degrees) if degrees else 0,
        "mean_weight":    round(float(np.mean(weights)), 4) if weights else 0,
        "n_components":   nx.number_connected_components(G),
    }


def get_neighborhood(G: nx.Graph, node: int, depth: int = 1) -> set[int]:
    """BFS neighborhood up to `depth` hops around `node`."""
    return set(nx.single_source_shortest_path_length(G, node, cutoff=depth).keys()) - {node}


def threshold_sensitivity(
    S: np.ndarray,
    labels: np.ndarray,
    thresholds: Iterable[float],
) -> list[dict]:
    """
    Sweep over multiple thresholds and record graph density + edge counts.
    Useful for selecting an appropriate operating point.
    """
    results = []
    for t in thresholds:
        G = build_similarity_graph(S, labels, threshold=t)
        stats = graph_stats(G)
        stats["threshold"] = round(t, 3)
        results.append(stats)
    return results
