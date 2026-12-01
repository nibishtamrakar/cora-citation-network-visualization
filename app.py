"""Integrated Cora citation-network visualization (Dash + Plotly)."""
import networkx as nx
import numpy as np
import plotly.graph_objects as go
from dash import Dash, Input, Output, State, ctx, dcc, html
from dash.exceptions import PreventUpdate

from network import build_network
from communities import detect_communities

# Reuse the same graph and layout for fair visual comparisons.
G, communities = detect_communities()
positions = nx.spring_layout(G, seed=42, iterations=50)
PAPER_IDS = sorted(G.nodes(), key=int)
COLORS = {
    "Case_Based": "#E74C3C",
    "Genetic_Algorithms": "#3498DB",
    "Neural_Networks": "#2ECC71",
    "Probabilistic_Methods": "#F39C12",
    "Reinforcement_Learning": "#9B59B6",
    "Rule_Learning": "#1ABC9C",
    "Theory": "#E91E63",
}

# Compute a single top-10 matrix, so changing modes never re-runs Louvain.
top = sorted(communities, key=len, reverse=True)[:10]
community_of = {node: index for index, group in enumerate(top) for node in group}
mat = np.zeros((10, 10), dtype=int)
for source, target in G.edges():
    a, b = community_of.get(source), community_of.get(target)
    if a is None or b is None:
        continue
    mat[a, b] += 1
    if a != b:
        mat[b, a] += 1
LABELS = [f"C{i + 1} ({len(group)} papers)" for i, group in enumerate(top)]


def style_figure(fig, title):
    fig.update_layout(
        title=title, template="plotly_white", hovermode="closest",
        xaxis=dict(visible=False), yaxis=dict(visible=False, scaleanchor="x"),
        margin=dict(l=20, r=30, t=60, b=30),
        legend=dict(title="Research category"), uirevision="fixed-layout",
    )
    return fig


def network_figure(selected, enhanced):
    fig = go.Figure()
    if enhanced:
        neighbors = set(G.neighbors(selected))
        shown_edges = [(selected, neighbor) for neighbor in sorted(neighbors, key=int)]
    else:
        neighbors = set()
        shown_edges = list(G.edges())

    edge_x, edge_y = [], []
    for source, target in shown_edges:
        x0, y0 = positions[source]
        x1, y1 = positions[target]
        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])
    fig.add_trace(go.Scattergl(
        x=edge_x, y=edge_y, mode="lines", hoverinfo="skip",
        line=dict(width=1.3 if enhanced else 0.5,
                  color="rgba(220,145,42,0.7)" if enhanced else "rgba(130,130,130,0.25)"),
        showlegend=False,
    ))

    # All nodes use one color in the baseline. Enhanced mode dims unrelated nodes.
    if not enhanced:
        fig.add_trace(node_trace(PAPER_IDS, "All papers", "#3274A1", 5, 0.8))
        return style_figure(fig, "Baseline: all citation links")

    unrelated = sorted(set(G) - neighbors - {selected}, key=int)
    fig.add_trace(node_trace(unrelated, "Unrelated", "#BBBBBB", 4, 0.18))
    for category in sorted(COLORS):
        ids = sorted((node for node in neighbors if G.nodes[node]["category"] == category), key=int)
        if ids:
            fig.add_trace(node_trace(ids, category.replace("_", " "), COLORS[category], 8, 0.95))
    fig.add_trace(node_trace([selected], "Selected paper", "#E74C3C", 18, 1))
    return style_figure(fig, f"Interactive neighborhood: paper {selected}")


def node_trace(nodes, name, color, size, opacity):
    return go.Scattergl(
        x=[positions[node][0] for node in nodes],
        y=[positions[node][1] for node in nodes],
        customdata=nodes, mode="markers", name=name,
        marker=dict(size=size, color=color, opacity=opacity),
        hovertemplate="Paper %{customdata}<extra></extra>",
    )


def matrix_figure(mode):
    display = mat.astype(float).copy()
    if mode == "between":
        np.fill_diagonal(display, np.nan)
    fig = go.Figure(go.Heatmap(
        z=display, x=LABELS, y=LABELS, colorscale="Blues",
        colorbar=dict(title="Links"),
        hovertemplate="Row: %{y}<br>Column: %{x}<br>Links: %{z}<extra></extra>",
    ))
    fig.update_layout(
        title="Community matrix — " + ("between communities" if mode == "between" else "all links"),
        template="plotly_white",
        xaxis=dict(title="Community", tickangle=-45),
        yaxis=dict(title="Community", autorange="reversed", scaleanchor="x"),
        margin=dict(l=145, r=40, t=70, b=160),
    )
    return fig


app = Dash(__name__)
app.title = "Cora Citation Network Explorer"
app.layout = html.Div([
    html.H1("Cora Citation Network Explorer"),
    html.P("Compare node-link and community-matrix representations of the same citation dataset."),
    html.P(f"{G.number_of_nodes():,} papers · {G.number_of_edges():,} unique links · {len(communities)} Louvain communities"),
    dcc.Tabs(id="view", value="baseline", children=[
        dcc.Tab(label="Baseline network", value="baseline"),
        dcc.Tab(label="Interactive network", value="enhanced"),
        dcc.Tab(label="Community matrix", value="matrix"),
    ]),
    html.Div([
        html.Div([
            html.Label("Paper ID"),
            dcc.Dropdown(id="paper-dropdown", options=[{"label": f"Paper {pid}", "value": pid} for pid in PAPER_IDS],
                         value="35", clearable=False, searchable=True),
        ], id="paper-controls", style={"width": "300px"}),
        html.Div([
            html.Label("Matrix mode"),
            dcc.RadioItems(id="matrix-mode", options=[
                {"label": "Full matrix", "value": "full"},
                {"label": "Between-community only", "value": "between"},
            ], value="full", inline=True),
        ], id="matrix-controls"),
    ], style={"display": "flex", "gap": "28px", "marginTop": "20px"}),
    html.Div(id="view-description", style={"marginTop": "18px"}),
    dcc.Graph(id="main-graph", style={"height": "760px"}, config={"displaylogo": False}),
    html.Div(id="paper-info"),
], style={"maxWidth": "1450px", "margin": "auto", "padding": "25px", "fontFamily": "Arial, sans-serif"})


@app.callback(
    Output("main-graph", "figure"), Output("paper-info", "children"),
    Output("paper-controls", "style"), Output("matrix-controls", "style"),
    Output("view-description", "children"),
    Input("view", "value"), Input("paper-dropdown", "value"), Input("matrix-mode", "value"),
)
def change_view(view, paper_id, matrix_mode):
    hidden, shown = {"display": "none"}, {"display": "block", "width": "320px"}
    if view == "matrix":
        return matrix_figure(matrix_mode), "", hidden, shown, (
            "Top 10 Louvain communities only (1,745 of 2,708 papers). "
            "Diagonal cells represent internal links; cells elsewhere represent links between communities."
        )
    if view == "baseline":
        return network_figure(paper_id, False), "", hidden, hidden, (
            "Baseline condition: all 2,708 nodes and 5,278 undirected links are shown."
        )
    if paper_id not in G:
        paper_id = PAPER_IDS[0]
    info = html.P(
        f"Paper {paper_id} · Category: {G.nodes[paper_id]['category']} · "
        f"Direct connections: {G.degree[paper_id]}"
    )
    return network_figure(paper_id, True), info, shown, hidden, (
        "Choose a paper from the dropdown, or click a node. Orange lines show its direct connections."
    )


@app.callback(
    Output("paper-dropdown", "value"),
    Input("main-graph", "clickData"),
    State("view", "value"), State("paper-dropdown", "value"),
    prevent_initial_call=True,
)
def pick_node(click_data, view, current):
    if view != "enhanced" or not click_data or not click_data.get("points"):
        raise PreventUpdate
    paper_id = click_data["points"][0].get("customdata")
    if paper_id is None or str(paper_id) == current or str(paper_id) not in G:
        raise PreventUpdate
    return str(paper_id)


if __name__ == "__main__":
    app.run(debug=True, port=8052)
