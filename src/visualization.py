"""
visualization.py — Publication-quality plots for contradiction analysis.

Outputs:
    1. PCA scatter — normal vs contradictory nodes
    2. Similarity graph — nodes colored by label, contradiction edges highlighted
    3. Cluster inconsistency bar chart
    4. Contradiction score distribution
    5. Anomaly vs contradiction score scatter
"""
from __future__ import annotations

import os
import warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import networkx as nx
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE

warnings.filterwarnings("ignore")

PALETTE = {
    "placed":       "#2563eb",   # blue
    "not_placed":   "#dc2626",   # red
    "contra_edge":  "#f97316",   # orange
    "normal_edge":  "#cbd5e1",   # slate-200
    "highlight":    "#7c3aed",   # violet
    "neutral":      "#94a3b8",
}

FIG_DPI = 150


def _save(fig: plt.Figure, path: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fig.savefig(path, dpi=FIG_DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"  ✓  Saved → {path}")


def plot_pca_scatter(
    X: np.ndarray,
    labels: np.ndarray,
    contradiction_node_ids: set[int],
    output_path: str,
    use_tsne: bool = False,
) -> None:
    """2-D projection highlighting contradictory students."""
    reducer = TSNE(n_components=2, random_state=42, perplexity=30) if use_tsne else PCA(n_components=2)
    proj = reducer.fit_transform(X)

    fig, ax = plt.subplots(figsize=(9, 7))
    ax.set_facecolor("#f8fafc")
    fig.patch.set_facecolor("white")

    is_contra = np.array([i in contradiction_node_ids for i in range(len(X))])

    for label_val, label_name, color, marker in [
        (1, "Placed",     PALETTE["placed"],     "o"),
        (0, "Not Placed", PALETTE["not_placed"], "s"),
    ]:
        mask = (labels == label_val) & ~is_contra
        ax.scatter(
            proj[mask, 0], proj[mask, 1],
            c=color, marker=marker, s=40, alpha=0.55, linewidths=0,
            label=label_name,
        )

    # Contradictory nodes — ring style
    contra_mask = is_contra
    ax.scatter(
        proj[contra_mask, 0], proj[contra_mask, 1],
        c=[PALETTE["placed"] if l == 1 else PALETTE["not_placed"] for l in labels[contra_mask]],
        marker="o", s=90, alpha=0.9, linewidths=1.5,
        edgecolors=PALETTE["highlight"],
        label="Contradictory node",
        zorder=5,
    )

    red_ring  = mpatches.Patch(facecolor=PALETTE["placed"],     edgecolor=PALETTE["highlight"], linewidth=1.5, label="Placed + contradictory")
    blue_ring = mpatches.Patch(facecolor=PALETTE["not_placed"], edgecolor=PALETTE["highlight"], linewidth=1.5, label="Not placed + contradictory")
    placed_p  = mpatches.Patch(facecolor=PALETTE["placed"],     label="Placed")
    not_p     = mpatches.Patch(facecolor=PALETTE["not_placed"], label="Not placed")

    reduction_name = "t-SNE" if use_tsne else "PCA"
    ax.legend(handles=[placed_p, not_p, red_ring, blue_ring], loc="upper right", fontsize=9, framealpha=0.9)
    ax.set_title(f"{reduction_name} Projection — Contradictory Nodes Highlighted", fontsize=13, fontweight="semibold", pad=12)
    ax.set_xlabel(f"{reduction_name} 1", fontsize=10)
    ax.set_ylabel(f"{reduction_name} 2", fontsize=10)
    ax.grid(True, linestyle="--", alpha=0.4)
    ax.spines[["top", "right"]].set_visible(False)
    _save(fig, output_path)


def plot_similarity_graph(
    G: nx.Graph,
    labels: np.ndarray,
    contradiction_pairs: set[tuple[int, int]],
    output_path: str,
    max_nodes: int = 120,
) -> None:
    """Graph visualisation with contradictory edges highlighted."""
    # Subsample for readability if graph is large
    if G.number_of_nodes() > max_nodes:
        sampled = list(G.nodes())[:max_nodes]
        G = G.subgraph(sampled).copy()

    fig, ax = plt.subplots(figsize=(11, 9))
    ax.set_facecolor("#0f172a")  # dark background for contrast
    fig.patch.set_facecolor("#0f172a")

    pos = nx.spring_layout(G, seed=42, k=1.5 / np.sqrt(max(G.number_of_nodes(), 1)))

    node_colors = [
        PALETTE["placed"] if G.nodes[n]["label"] == 1 else PALETTE["not_placed"]
        for n in G.nodes()
    ]

    # Separate edges
    contra_edges = [(u, v) for u, v in G.edges() if (min(u, v), max(u, v)) in contradiction_pairs]
    normal_edges = [(u, v) for u, v in G.edges() if (min(u, v), max(u, v)) not in contradiction_pairs]

    nx.draw_networkx_edges(G, pos, edgelist=normal_edges,  edge_color=PALETTE["normal_edge"],  width=0.4, alpha=0.3, ax=ax)
    nx.draw_networkx_edges(G, pos, edgelist=contra_edges,  edge_color=PALETTE["contra_edge"],  width=1.8, alpha=0.85, ax=ax)
    nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=60, alpha=0.9, ax=ax)

    legend_elements = [
        mpatches.Patch(facecolor=PALETTE["placed"],     label="Placed"),
        mpatches.Patch(facecolor=PALETTE["not_placed"], label="Not placed"),
        plt.Line2D([0], [0], color=PALETTE["contra_edge"], linewidth=2, label="Contradiction edge"),
        plt.Line2D([0], [0], color=PALETTE["normal_edge"],  linewidth=1, alpha=0.5, label="Normal edge"),
    ]
    ax.legend(handles=legend_elements, loc="upper left", fontsize=9, framealpha=0.85,
              facecolor="#1e293b", labelcolor="white", edgecolor="#334155")

    ax.set_title("Similarity Graph — Contradiction Edges Highlighted", fontsize=13,
                 fontweight="semibold", color="white", pad=12)
    ax.axis("off")
    _save(fig, output_path)


def plot_cluster_inconsistency(
    cluster_df: pd.DataFrame,
    output_path: str,
) -> None:
    """Horizontal bar chart of per-cluster label entropy."""
    df = cluster_df[cluster_df["cluster_id"] >= 0].sort_values("label_entropy", ascending=True)

    fig, ax = plt.subplots(figsize=(9, max(4, len(df) * 0.55)))
    colors = [PALETTE["highlight"] if row["is_mixed"] else PALETTE["neutral"] for _, row in df.iterrows()]
    bars = ax.barh(
        [f"Cluster {int(row.cluster_id)} (n={int(row['size'])})" for _, row in df.iterrows()],
        df["label_entropy"],
        color=colors, height=0.6, edgecolor="white", linewidth=0.5,
    )

    ax.axvline(0.75, color=PALETTE["contra_edge"], linestyle="--", linewidth=1.2, label="Mixed threshold (0.75)")
    ax.set_xlabel("Label Entropy (higher = more mixed outcomes)", fontsize=10)
    ax.set_title("Cluster Inconsistency — Label Entropy per Cluster", fontsize=13, fontweight="semibold", pad=10)
    ax.set_xlim(0, 1.05)
    ax.legend(fontsize=9)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="x", linestyle="--", alpha=0.4)

    mixed_patch  = mpatches.Patch(facecolor=PALETTE["highlight"], label="Mixed cluster")
    normal_patch = mpatches.Patch(facecolor=PALETTE["neutral"],   label="Consistent cluster")
    ax.legend(handles=[mixed_patch, normal_patch,
                        plt.Line2D([0], [0], color=PALETTE["contra_edge"], linestyle="--", linewidth=1.2, label="Threshold")],
              fontsize=9, loc="lower right")

    _save(fig, output_path)


def plot_score_distribution(
    score_df: pd.DataFrame,
    output_path: str,
) -> None:
    """KDE + rug plot of composite contradiction scores split by outcome."""
    from scipy.stats import gaussian_kde

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.set_facecolor("#f8fafc")

    for label_val, name, color in [(1, "Placed", PALETTE["placed"]), (0, "Not Placed", PALETTE["not_placed"])]:
        scores = score_df[score_df["true_label"] == label_val]["composite_score"].values
        if len(scores) < 2:
            continue
        kde = gaussian_kde(scores, bw_method=0.3)
        xs = np.linspace(0, 1, 300)
        ax.fill_between(xs, kde(xs), alpha=0.25, color=color, label=name)
        ax.plot(xs, kde(xs), color=color, linewidth=1.8)
        ax.plot(scores, np.zeros_like(scores) - 0.05, "|", color=color, alpha=0.4, markersize=8)

    ax.axvline(0.40, color="#94a3b8", linestyle=":", linewidth=1, label="Medium threshold (0.40)")
    ax.axvline(0.65, color=PALETTE["contra_edge"], linestyle=":", linewidth=1, label="High threshold (0.65)")
    ax.set_xlabel("Composite Contradiction Score", fontsize=10)
    ax.set_ylabel("Density", fontsize=10)
    ax.set_title("Score Distribution by Placement Outcome", fontsize=13, fontweight="semibold", pad=10)
    ax.legend(fontsize=9)
    ax.set_xlim(-0.05, 1.05)
    ax.spines[["top", "right"]].set_visible(False)
    _save(fig, output_path)


def plot_anomaly_vs_contradiction(
    score_df: pd.DataFrame,
    output_path: str,
) -> None:
    """Scatter: anomaly score vs contradiction score, coloured by label."""
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.set_facecolor("#f8fafc")

    for label_val, name, color, marker in [
        (1, "Placed",     PALETTE["placed"],     "o"),
        (0, "Not Placed", PALETTE["not_placed"], "s"),
    ]:
        sub = score_df[score_df["true_label"] == label_val]
        ax.scatter(sub["anomaly_score"], sub["contradiction_score"],
                   c=color, marker=marker, s=45, alpha=0.6, linewidths=0, label=name)

    # Highlight top-10 composite scorers
    top10 = score_df.nlargest(10, "composite_score")
    ax.scatter(top10["anomaly_score"], top10["contradiction_score"],
               edgecolors=PALETTE["highlight"], facecolors="none",
               s=120, linewidths=2, label="Top-10 risk", zorder=5)

    ax.set_xlabel("Anomaly Score (Isolation Forest)", fontsize=10)
    ax.set_ylabel("Graph Contradiction Score", fontsize=10)
    ax.set_title("Anomaly Score vs Graph Contradiction Score", fontsize=13, fontweight="semibold", pad=10)
    ax.legend(fontsize=9)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(True, linestyle="--", alpha=0.35)
    _save(fig, output_path)


def run_all_visualizations(
    X: np.ndarray,
    labels: np.ndarray,
    G: nx.Graph,
    contradiction_pairs: set[tuple[int, int]],
    contradiction_node_ids: set[int],
    cluster_df: pd.DataFrame,
    score_df: pd.DataFrame,
    output_dir: str,
    use_tsne: bool = False,
) -> None:
    plots_dir = os.path.join(output_dir, "plots")
    os.makedirs(plots_dir, exist_ok=True)

    plot_pca_scatter(X, labels, contradiction_node_ids,
                     os.path.join(plots_dir, "pca_scatter.png"), use_tsne=use_tsne)
    plot_similarity_graph(G, labels, contradiction_pairs,
                          os.path.join(plots_dir, "similarity_graph.png"))
    plot_cluster_inconsistency(cluster_df, os.path.join(plots_dir, "cluster_inconsistency.png"))
    plot_score_distribution(score_df, os.path.join(plots_dir, "score_distribution.png"))
    plot_anomaly_vs_contradiction(score_df, os.path.join(plots_dir, "anomaly_vs_contradiction.png"))
