# Cora Citation Network Explorer

A Dash/Plotly application for exploring the Cora scientific citation network. The project compares a baseline force-directed network with interactive paper search and community-level matrix views.

## Features

- **Research Overview**: summarizes the dataset, research question, and evaluation plan.
- **Baseline Network**: displays all Cora publications and citation relationships in a force-directed node-link diagram.
- **Interactive Network**: searches for a paper, highlights its immediate neighbors, and shows paper details.
- **Community Matrix**: compares the 10 largest Louvain communities in full-matrix or between-community mode.
- **Community Details**: shows community size, dominant category, category distribution, and linked papers.

## Dataset

The application uses the Cora `cora.content` and `cora.cites` files in `data/`.

- `cora.content`: paper ID, 1,433 binary word features, and research category
- `cora.cites`: directed citation pairs
- `network_positions.json`: fixed positions for consistent network rendering

The code models the network as undirected for layout and community detection. Each citation pair represents a unique graph edge.

## Requirements

- Python 3.10 or newer
- `pip` or a Python virtual environment

The Python dependencies are listed in `requirements.txt`.

## Setup

From the project root:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

The dataset files and `data/network_positions.json` are already included, so no download or layout generation is required.

If `data/network_positions.json` needs to be regenerated:

```powershell
python precompute_layout.py
```

## Run Locally

```powershell
python app.py
```

Open `http://127.0.0.1:8052` in a browser.

The main application is implemented in `app.py`. The Vercel entry point is `api/index.py`.

## Project Structure

```text
app.py                 Main Dash application and callbacks
baseline.py            Baseline force-directed visualization
search.py              Interactive paper search and neighborhood view
matrix.py              Standalone community matrix application
matrix_data.py         Top-community matrix construction
communities.py         Louvain community detection and analysis
linked_network.py      Linked community subnetwork visualization
network.py             Cora network construction
layout.py              Precomputed layout loader
precompute_layout.py   Spring-layout generator
data.py                Cora file loader
api/index.py           Vercel/Dash server entry point
assets/dashboard.css   Application styles
data/                  Cora dataset and layout data
```

## Research and Reproducibility Notes

- Louvain community detection uses a fixed seed of `42`.
- The precomputed spring layout uses the same seed for consistent node placement.
- The dataset's citation files contain paper IDs, but no titles, authors, or publication years.
- Louvain communities are data-driven and may not align with the seven ground-truth Cora categories.
- The community matrix summarizes the 10 largest detected communities rather than every community.
- User study tasks, accuracy measures, completion times, and perceived-difficulty ratings should be collected outside the visualization.

## Standalone Modules

Some visualization modules can also be run independently:

```powershell
python matrix.py
python search.py
python baseline.py
```
