# Cora Citation Network Explorer

An interactive dashboard for exploring citation links among **2,708 machine-learning publications**. Search for a paper, compare two layouts of its citation neighborhood, or use the community matrix to trace a connection back to individual publications.

The dashboard uses Python, Dash, Plotly, and NetworkX. The Cora data, available paper metadata, and precomputed graph positions are bundled with the project.

## Quick start

Use Python 3.10 or later. From the project root, run these commands in PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe app.py
```

Open [http://127.0.0.1:8053/](http://127.0.0.1:8053/) in your browser. On macOS or Linux, use `python3` to create the environment and `./venv/bin/python` for the remaining commands.

If the IPv4 address times out on Windows, stop the server with **Ctrl+C** and start it on IPv6 loopback:

```powershell
.\venv\Scripts\python.exe -c "from app import app; app.run(host='::1', port=8053)"
```

Then open [http://[::1]:8053/](http://[::1]:8053/).

## Dashboard views

| View | What you can do |
| --- | --- |
| **Research Overview** | Read the research question, dataset summary, and study measures. |
| **Baseline Network** | Explore the full force-directed graph of 2,708 papers and 5,278 unique citation links. |
| **Interactive Network** | Search by title, year, or ID. Compare category-grouped and force-directed layouts of the same direct neighbors. Click a neighbor in either view to explore it. |
| **Community Matrix** | Compare the ten largest Louvain communities. Hover for exact citation counts or select a cell to see the paper pairs, linked graph, and grouped category percentages. |

### Try two examples

1. Open **Interactive Network** and search for `Genetic Algorithms in Search`. Paper 35 is Goldberg’s 1989 book and has **168 direct citation neighbors**. Compare the same papers in the grouped and force-directed views.
2. Open **Community Matrix** and select row **C4**, column **C7**. The cell represents **25 links**. In the citation list, select either of the verified citations to Quinlan’s *Induction of Decision Trees*. The graph highlights the selected link and both papers.

**Between Communities** is the default matrix mode. Its color scale runs from 0 to 25 citation links per cell. Switch to **Full Matrix** to include links within communities.

## Data and methodology

The [LINQS Cora benchmark](https://linqs.org/datasets/) supplies the publication IDs, seven research labels, and citation pairs. The app models citations as undirected links for graph layout and community aggregation. The matrix covers the ten largest Louvain communities, comprising 1,745 papers. Community membership follows citation connectivity and can span multiple research categories.

Paper titles and years were recovered by matching original IDs to [McCallum’s Cora 1.0 archive](https://people.cs.umass.edu/~mccallum/data/). The initial audit recovered 1,855 titles and 1,118 title–year pairs. The bundled metadata includes additional corrections for the verified demo records. Papers with missing titles remain searchable by ID.

Louvain community detection and the spring layout use a fixed seed of `42`. The bundled layout is ready to use. To regenerate it:

```powershell
.\venv\Scripts\python.exe precompute_layout.py
```

## Usability study

Four participants completed 24 trials. Recorded accuracy was 4/4 for the force-directed neighborhood and 2/4 for the grouped view. Both matrix modes scored 3/4. Median time among correct trials was 15 seconds for Between Communities and 30 seconds for Full Matrix. Two participants timed out on citation drill-down, the clearest usability issue in the sessions.

These are formative observations. The small sample and variations in the live prompts limit how confidently the differences can be attributed to the views.

## Project structure

| Path | Role |
| --- | --- |
| [`app.py`](app.py) | Main dashboard, tab layout, and callbacks |
| [`baseline.py`](baseline.py), [`search.py`](search.py) | Full graph and interactive neighborhood views |
| [`communities.py`](communities.py), [`matrix_data.py`](matrix_data.py) | Louvain detection and community-level counts |
| [`matrix.py`](matrix.py), [`linked_network.py`](linked_network.py) | Heatmap, category comparison, and citation drill-down |
| [`data.py`](data.py), [`network.py`](network.py), [`paper_metadata.py`](paper_metadata.py) | Data loading, graph construction, and bibliographic lookup |
| [`data/`](data/), [`assets/`](assets/) | Bundled data, graph positions, and dashboard styles |
| [`api/index.py`](api/index.py) | Vercel server entry point |
