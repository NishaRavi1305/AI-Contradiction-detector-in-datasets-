# Contradiction Detection in Student Placement Decisions
### Similarity Graphs + Anomaly Analysis

---

## Problem Definition

Traditional placement analysis asks: *"What predicts placement?"* This project asks a harder question: *"Are placement decisions **internally consistent**?"*

Two students with near-identical academic profiles — GPA, test scores, specialisation — should receive similar placement outcomes. When they don't, that edge in the similarity graph is a **contradiction**: a signal of noise, bias, or an unmeasured confound in the decision process.

This system surfaces those contradictions systematically, ranks students by inconsistency, and identifies structural regions of the feature space where outcomes are most mixed.

---

## Mathematical Intuition

### Similarity Metrics

Given two student feature vectors **x**ᵢ and **x**ⱼ (z-scored across ssc_p, hsc_p, degree_p, etest_p, mba_p and encoded categoricals):

**Cosine similarity:**
```
S_cos(i,j) = (xᵢ · xⱼ) / (‖xᵢ‖ · ‖xⱼ‖)
```

**Gaussian RBF (Euclidean-based):**
```
S_rbf(i,j) = exp(−γ · ‖xᵢ − xⱼ‖²)
```
where γ is set via the *median heuristic*: `γ = 1 / (2 · median(‖xᵢ − xⱼ‖²))`.

**Combined (default):**
```
S(i,j) = α · S_cos + (1−α) · S_rbf        α = 0.5 by default
```

### Contradiction Definition

For a threshold τ:
```
edge(i, j) is a contradiction ⟺  S(i,j) ≥ τ  AND  yᵢ ≠ yⱼ
```

### Contradiction Score per Node

```
score(i) = |{j : edge(i,j) is a contradiction}| / |{j : edge(i,j) exists}|
```

A score of 1.0 means every similar neighbour of student *i* received the opposite placement outcome.

### Cluster Inconsistency

Within each cluster Cₖ, label entropy measures outcome mixing:
```
H(Cₖ) = − Σ pₗ · log₂(pₗ)      normalised to [0, 1]
```
A cluster with 50/50 placed/not-placed has H = 1.0 (maximum inconsistency).

### Composite Risk Score

```
risk(i) = 0.50 · score(i) + 0.30 · H(cluster(i)) + 0.20 · anomaly(i)
```
where `anomaly(i)` is the normalised Isolation Forest score.

---

## Methodology

```
placement.csv
    │
    ▼
preprocess.py     — StandardScaler + one-hot encoding
    │
    ▼
similarity.py     — (n×n) pairwise similarity matrix
    │
    ▼
graph_builder.py  — NetworkX graph; edges where S ≥ threshold
    │
    ├──► contradiction.py   — Flag edges where label_i ≠ label_j
    │                          Compute per-node contradiction scores
    │
    ├──► clustering.py      — KMeans/DBSCAN → per-cluster entropy
    │
    ├──► scoring.py         — Isolation Forest + composite score
    │
    └──► visualization.py   — 5 publication-quality plots
```

---

## Project Structure

```
contradiction-detector/
├── data/
│   ├── placement.csv          # Input dataset
│   └── generate_data.py       # Synthetic data generator (if no Kaggle CSV)
├── src/
│   ├── preprocess.py          # Feature engineering + scaling
│   ├── similarity.py          # Multi-metric similarity matrices
│   ├── graph_builder.py       # NetworkX graph construction
│   ├── contradiction.py       # Contradiction detection + scoring
│   ├── clustering.py          # KMeans/DBSCAN + entropy analysis
│   ├── scoring.py             # Composite scoring + Isolation Forest
│   └── visualization.py       # All 5 plot types
├── outputs/
│   ├── contradictions.csv     # Contradiction edge pairs
│   ├── node_scores.csv        # Per-student composite scores
│   ├── cluster_summary.csv    # Cluster inconsistency table
│   └── plots/
│       ├── pca_scatter.png
│       ├── similarity_graph.png
│       ├── cluster_inconsistency.png
│       ├── score_distribution.png
│       └── anomaly_vs_contradiction.png
├── main.py                    # CLI orchestrator
└── requirements.txt
```

---

## Quickstart

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Generate synthetic data (or drop your own placement.csv into data/)
cd data && python generate_data.py && cd ..

# 3. Run with defaults (threshold=0.80, combined metric, KMeans)
python main.py

# 4. Tune threshold
python main.py --threshold 0.75 --metric cosine

# 5. Use DBSCAN clustering + t-SNE projection
python main.py --cluster-method dbscan --tsne

# 6. Full parameter control
python main.py \
  --data data/placement.csv \
  --threshold 0.82 \
  --metric combined \
  --alpha 0.6 \
  --k 6 \
  --cluster-method kmeans \
  --contamination 0.08 \
  --output outputs/
```

---

## CLI Reference

| Flag | Default | Description |
|------|---------|-------------|
| `--data` | `data/placement.csv` | Input CSV path |
| `--threshold` | `0.80` | Minimum similarity for a graph edge |
| `--metric` | `combined` | `cosine` / `euclidean_rbf` / `combined` |
| `--alpha` | `0.5` | Cosine weight in combined metric |
| `--cluster-method` | `kmeans` | `kmeans` or `dbscan` |
| `--k` | auto | Number of KMeans clusters (auto = silhouette selection) |
| `--eps` | `0.8` | DBSCAN epsilon |
| `--contamination` | `0.10` | Isolation Forest contamination rate |
| `--tsne` | off | Use t-SNE projection instead of PCA |
| `--no-plots` | off | Skip visualization step |

---

## Output Files

### `outputs/contradictions.csv`
Each row is a contradiction edge: two students who are highly similar but received different placement outcomes. Enriched with original feature values for both students.

| Column | Description |
|--------|-------------|
| `node_i`, `node_j` | Student indices |
| `similarity` | Pairwise similarity score |
| `label_i`, `label_j` | 1=Placed, 0=Not Placed |
| `ssc_p_i` … `mba_p_j` | Original feature values for both students |

### `outputs/node_scores.csv`
Per-student risk ranking.

| Column | Description |
|--------|-------------|
| `node_id` | Student index |
| `outcome` | Placed / Not Placed |
| `contradiction_score` | Graph-based score ∈ [0,1] |
| `cluster_entropy` | Cluster's label entropy |
| `anomaly_score` | Isolation Forest anomaly score |
| `composite_score` | Weighted combination |
| `risk_tier` | LOW / MEDIUM / HIGH |

### `outputs/cluster_summary.csv`
Cluster-level inconsistency summary.

---

## Visualizations

| Plot | Insight |
|------|---------|
| `pca_scatter.png` | Where contradictory students sit in 2-D feature space |
| `similarity_graph.png` | Graph topology; orange edges = contradictions |
| `cluster_inconsistency.png` | Which clusters have the most mixed outcomes |
| `score_distribution.png` | Score distribution by placement outcome |
| `anomaly_vs_contradiction.png` | Are contradictory nodes also anomalies? |

---

## Results & Interpretation

High contradiction-score students fall into two interpretable categories:

1. **Genuinely borderline** — feature values sit near the decision boundary; small noise tips the outcome either way. These are legitimate ambiguous cases.

2. **Decision inconsistency** — essentially identical profiles with different outcomes. These warrant manual review and may indicate evaluator bias, timing effects, or missing features.

Mixed clusters (entropy ≥ 0.75) reveal **structural regions** of feature space where the placement process is underdetermined — not just individual noise.

Overlap between high anomaly score and high contradiction score identifies students who are simultaneously *unusual* and *inconsistently treated* — the highest-priority review cases.

---

## Limitations

- **Threshold sensitivity** — results change materially with the chosen similarity threshold. Run the sensitivity sweep (`threshold_sensitivity()`) to select an operating point appropriate for your data density.
- **Metric choice** — cosine similarity ignores magnitude; RBF is sensitive to scale. The combined metric is a pragmatic compromise but not theoretically optimal.
- **No causal inference** — contradictions are correlational signals. The system flags *where* to look, not *why* inconsistencies exist.
- **Binary labels only** — the contradiction definition is hard-coded to label disagreement. Continuous outcomes (salary) would require a different distance measure.

---

## Future Work

- **Spectral clustering** on the graph Laplacian (label-aware community detection)
- **Soft contradiction scoring** using probability estimates from a calibrated classifier
- **Temporal analysis** — track contradiction rates across placement seasons
- **Feature attribution** — SHAP values explaining why a specific pair is contradictory
- **Interactive dashboard** — Plotly/Streamlit app for manual review of flagged students
