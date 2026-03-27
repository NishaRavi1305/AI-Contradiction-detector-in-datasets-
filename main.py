"""
main.py — CLI entry point for the contradiction detection pipeline.

Usage
-----
python main.py                                         # default settings
python main.py --threshold 0.82 --metric combined
python main.py --threshold 0.78 --metric cosine --k 6 --cluster-method kmeans
python main.py --tsne                                   # use t-SNE instead of PCA
python main.py --data path/to/custom.csv
"""
from __future__ import annotations

import argparse
import numpy as np
import os
import sys
import time

# Allow running from project root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from preprocess   import load_data, build_feature_matrix, summary
from similarity   import compute_similarity, similarity_stats
from graph_builder import build_similarity_graph, graph_stats, threshold_sensitivity
from contradiction import detect_contradictions, to_edges_dataframe, to_scores_dataframe
from clustering   import cluster_analysis, to_cluster_dataframe
from scoring      import isolation_scores, build_score_table, risk_tier
from visualization import run_all_visualizations

DEFAULT_DATA_PATH   = os.path.join(os.path.dirname(__file__), "data", "placement.csv")
DEFAULT_OUTPUT_DIR  = os.path.join(os.path.dirname(__file__), "outputs")


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Contradiction Detection in Student Placement Decisions",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    p.add_argument("--data",           default=DEFAULT_DATA_PATH,  help="Path to placement CSV")
    p.add_argument("--output",         default=DEFAULT_OUTPUT_DIR, help="Output directory")
    p.add_argument("--threshold",      type=float, default=0.80,   help="Similarity threshold for graph edges")
    p.add_argument("--metric",         default="combined",
                   choices=["cosine", "euclidean_rbf", "combined"],
                   help="Similarity metric")
    p.add_argument("--alpha",          type=float, default=0.5,    help="Cosine weight in combined metric")
    p.add_argument("--cluster-method", default="kmeans",
                   choices=["kmeans", "dbscan"],                   help="Clustering algorithm")
    p.add_argument("--k",              type=int,   default=None,   help="KMeans clusters (auto if omitted)")
    p.add_argument("--eps",            type=float, default=0.8,    help="DBSCAN epsilon")
    p.add_argument("--tsne",           action="store_true",        help="Use t-SNE instead of PCA")
    p.add_argument("--no-plots",       action="store_true",        help="Skip visualization step")
    p.add_argument("--contamination",  type=float, default=0.10,   help="IsolationForest contamination rate")
    return p.parse_args()


def section(title: str) -> None:
    print(f"\n{'─' * 60}")
    print(f"  {title}")
    print(f"{'─' * 60}")


def run(args: argparse.Namespace) -> None:
    t0 = time.perf_counter()

    # ── 1. Load & preprocess ─────────────────────────────────────
    section("1 / 7  LOADING DATA")
    df = load_data(args.data)
    info = summary(df)
    print(f"  Dataset     : {info['n_samples']} students")
    print(f"  Placed      : {info['n_placed']}  ({info['placement_rate']:.1%})")
    print(f"  Not placed  : {info['n_not_placed']}")

    X, y, feat_names = build_feature_matrix(df)
    print(f"  Features    : {len(feat_names)}  {feat_names}")

    # ── 2. Similarity ─────────────────────────────────────────────
    section("2 / 7  COMPUTING SIMILARITY")
    S = compute_similarity(X, metric=args.metric, alpha=args.alpha)
    stats = similarity_stats(S)
    print(f"  Metric      : {args.metric}")
    print(f"  Sim stats   : mean={stats['mean']}  median={stats['median']}  p75={stats['p75']}")

    # Threshold sensitivity sweep
    sweep = threshold_sensitivity(S, y, thresholds=[0.70, 0.75, 0.80, 0.85, 0.90])
    print(f"\n  Threshold sensitivity sweep:")
    print(f"  {'thresh':>8}  {'edges':>8}  {'density':>10}  {'mean_deg':>10}")
    for row in sweep:
        print(f"  {row['threshold']:>8.2f}  {row['n_edges']:>8}  {row['density']:>10.4f}  {row['mean_degree']:>10.2f}")

    # ── 3. Graph ──────────────────────────────────────────────────
    section("3 / 7  BUILDING SIMILARITY GRAPH")
    G = build_similarity_graph(S, y, threshold=args.threshold)
    gstats = graph_stats(G)
    print(f"  Threshold   : {args.threshold}")
    print(f"  Nodes       : {gstats['n_nodes']}")
    print(f"  Edges       : {gstats['n_edges']}")
    print(f"  Density     : {gstats['density']}")
    print(f"  Mean degree : {gstats['mean_degree']}")
    print(f"  Components  : {gstats['n_components']}")

    # ── 4. Contradiction detection ─────────────────────────────────
    section("4 / 7  DETECTING CONTRADICTIONS")
    report = detect_contradictions(G)
    print(f"  Total edges          : {report.total_edges}")
    print(f"  Contradiction edges  : {report.total_contradictions}")
    print(f"  Contradiction rate   : {report.contradiction_rate:.2%}")
    print(f"\n  Top contradictory nodes (score = contra_edges / total_edges):")
    for node, score in report.top_contradictory_nodes:
        outcome = "Placed" if y[node] == 1 else "Not Placed"
        print(f"    Node {node:>4}  score={score:.3f}  ({outcome})")

    contradiction_pairs = {e.pair_key for e in report.edges}
    contradiction_node_ids = {n for n, s in report.node_scores.items() if s > 0}

    # ── 5. Clustering ──────────────────────────────────────────────
    section("5 / 7  CLUSTER ANALYSIS")
    cluster_labels, summaries = cluster_analysis(
        X, y,
        method=args.cluster_method,
        k=args.k,
        eps=args.eps,
        auto_select_k=(args.k is None),
    )
    cluster_df = to_cluster_dataframe(summaries)
    print(f"  Method      : {args.cluster_method}")
    print(f"  Clusters    : {len(summaries)}")
    print(f"  Mixed (entropy ≥ 0.75): {cluster_df['is_mixed'].sum()}")
    print(f"\n  {'ClusterID':>10}  {'N':>6}  {'Placed%':>8}  {'Entropy':>8}  {'Mixed':>6}")
    for s in summaries:
        print(f"  {s.cluster_id:>10}  {s.size:>6}  {s.placement_rate:>8.1%}  {s.label_entropy:>8.4f}  {'✓' if s.is_mixed else '':>6}")

    # ── 6. Scoring ─────────────────────────────────────────────────
    section("6 / 7  COMPOSITE SCORING + ANOMALY DETECTION")
    anom_scores = isolation_scores(X, contamination=args.contamination)
    cluster_entropy_map = {s.cluster_id: s.label_entropy for s in summaries}
    contra_arr = np.array([report.node_scores[i] for i in range(len(y))], dtype=float)

    score_df = build_score_table(
        node_ids=list(range(len(y))),
        labels=y,
        contradiction_scores=contra_arr,
        cluster_labels=cluster_labels,
        cluster_entropy_map=cluster_entropy_map,
        anomaly_scores=anom_scores,
        original_df=df,
    )
    score_df["risk_tier"] = score_df["composite_score"].apply(risk_tier)

    print(f"  Risk distribution:")
    print(f"  {score_df['risk_tier'].value_counts().to_string()}")
    print(f"\n  Top 5 highest-risk students:")
    cols = ["node_id", "outcome", "composite_score", "contradiction_score", "anomaly_score", "risk_tier"]
    print(score_df[cols].head(5).to_string(index=False))

    # ── 7. Save outputs ────────────────────────────────────────────
    section("7 / 7  SAVING OUTPUTS")
    os.makedirs(args.output, exist_ok=True)

    edges_df = to_edges_dataframe(report, original_df=df)
    edges_path = os.path.join(args.output, "contradictions.csv")
    edges_df.to_csv(edges_path, index=False)
    print(f"  Saved {len(edges_df)} contradiction pairs → {edges_path}")

    nodes_path = os.path.join(args.output, "node_scores.csv")
    score_df.to_csv(nodes_path, index=False)
    print(f"  Saved {len(score_df)} node scores → {nodes_path}")

    cluster_path = os.path.join(args.output, "cluster_summary.csv")
    cluster_df.to_csv(cluster_path, index=False)
    print(f"  Saved cluster summary → {cluster_path}")

    if not args.no_plots:
        print("\n  Generating visualizations …")
        run_all_visualizations(
            X=X, labels=y, G=G,
            contradiction_pairs=contradiction_pairs,
            contradiction_node_ids=contradiction_node_ids,
            cluster_df=cluster_df,
            score_df=score_df,
            output_dir=args.output,
            use_tsne=args.tsne,
        )

    elapsed = time.perf_counter() - t0
    section(f"DONE  ({elapsed:.1f}s)")
    print(f"  Outputs saved to: {args.output}/\n")


if __name__ == "__main__":
    args = parse_args()
    run(args)
