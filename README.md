# Cora Citation Network Visualization — Python Starter

This is a runnable prototype, **not yet validated with your exact Kaggle files**.

## Setup

1. Install Python 3.10 or newer.
2. Put `cora.content` and `cora.cites` inside the `data/` folder.
3. In a terminal in this folder:

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

Streamlit opens a local browser page automatically.

## Conditions

- **A:** conventional force-directed node-link diagram; no advanced filtering.
- **B:** same base coordinates and same nodes, plus topic filters, paper-ID lookup, neighborhood highlighting, and detail-on-demand.
- **C:** group-level adjacency matrix; categories or Louvain-detected communities.

Note: B is interactive but doesn't yet implement community **aggregation as supernodes**. The matrix implements group-level aggregation, while the graph uses category coloring. That feature can be added in a subsequent milestone.

## Reproducibility and research caveats

- A fixed random seed is used for Louvain and the spring layout.
- The network is treated as undirected for comparison. Citation direction is not evaluated.
- Cora content has paper IDs, 1,433 binary word features, and labels; it does **not** contain titles/authors/years.
- Louvain communities may not correspond to the seven ground-truth paper categories.
- For fair user testing, define tasks solvable in both conditions, counterbalance order, and log time/accuracy/difficulty outside the app.
- The evaluation measures interface-level performance unless you isolate individual features experimentally.
- For a tighter baseline-vs-enhanced comparison, avoid showing category-count summaries in only one condition.

## Next milestones

1. Validate real Kaggle file counts / missing IDs / graph connectivity.
2. Add collapsible Louvain supernodes with drilldown.
3. Add consistent selection in the matrix and graph.
4. Prepare an explicit task sheet and results table, then run a small pilot.
