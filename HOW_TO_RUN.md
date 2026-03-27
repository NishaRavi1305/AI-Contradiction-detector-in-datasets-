# How to Run — Contradiction Detector

## What's inside
```
contradiction-detector/
├── data/
│   ├── placement.csv          ← dataset (auto-generated or replace with your own)
│   └── generate_data.py       ← synthetic data generator
├── src/
│   ├── preprocess.py
│   ├── similarity.py
│   ├── graph_builder.py
│   ├── contradiction.py
│   ├── clustering.py
│   ├── scoring.py
│   └── visualization.py
├── dashboard/
│   └── contradiction_dashboard.jsx  ← React dashboard
├── outputs/                   ← generated after running main.py
│   ├── contradictions.csv
│   ├── node_scores.csv
│   ├── cluster_summary.csv
│   └── plots/
├── main.py                    ← entry point
├── requirements.txt
└── HOW_TO_RUN.md              ← this file
```

---

## Step 1 — Install Python dependencies
```bash
pip install -r requirements.txt
```

---

## Step 2 — Generate dataset (skip if you have placement.csv)
```bash
cd data
python generate_data.py
cd ..
```

---

## Step 3 — Run the pipeline
```bash
python main.py
```

All outputs (CSVs + plots) are saved to outputs/.

### CLI options
```bash
python main.py --threshold 0.75          # lower = more edges
python main.py --metric cosine           # cosine | euclidean_rbf | combined
python main.py --cluster-method dbscan   # kmeans | dbscan
python main.py --k 6                     # number of KMeans clusters
python main.py --tsne                    # use t-SNE instead of PCA
python main.py --no-plots                # skip plot generation
```

---

## Step 4 — View the dashboard

### Easiest: paste into Claude
Upload contradiction_dashboard.jsx here and say "render this".

### Local: StackBlitz (no install)
1. Go to https://stackblitz.com/fork/react
2. Replace App.jsx with the contents of contradiction_dashboard.jsx
3. In package.json add "recharts": "^2.0.0" under dependencies
4. It runs instantly in the browser

### Local: Vite
```bash
cd dashboard
npm create vite@latest . -- --template react
npm install
npm install recharts
# copy contradiction_dashboard.jsx content into src/App.jsx
npm run dev
# open http://localhost:5173
```
