
import networkx as nx
import plotly.graph_objects as go

from network import build_network
from layout import load_positions

positions = load_positions()

def create_baseline():
    G = build_network()

    # Force-directed layout
    positions = load_positions()

    # Prepare edge coordinates
    edge_x = []
    edge_y = []

    for source, target in G.edges():
        x0, y0 = positions[source]
        x1, y1 = positions[target]

        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])

    edge_trace = go.Scattergl(
        x=edge_x,
        y=edge_y,
        mode="lines",
        line=dict(width=0.5, color="rgba(150,150,150,0.3)"),
        hoverinfo="skip",
        name="Citations"
    )

    # Prepare node coordinates
    node_x = []
    node_y = []
    node_text = []

    for node in G.nodes():
        x, y = positions[node]

        node_x.append(x)
        node_y.append(y)

        node_text.append(
            f"Paper ID: {node}<br>"
            f"Category: {G.nodes[node]['category']}<br>"
            f"Connections: {G.degree[node]}"
        )

    node_trace = go.Scattergl(
        x=node_x,
        y=node_y,
        mode="markers",
        marker=dict(
            size=5,
            color="#3274A1",
            opacity=0.8
        ),
        text=node_text,
        hoverinfo="text",
        name="Publications"
    )

    fig = go.Figure(
        data=[edge_trace, node_trace]
    )

    fig.update_layout(
        title="Cora Citation Network — Baseline Visualization",
        showlegend=False,
        hovermode="closest",
        template="plotly_white",
        xaxis=dict(visible=False),
        yaxis=dict(visible=False, scaleanchor="x"),
        height=750,
        margin=dict(l=20, r=20, t=60, b=20)
    )

    # fig.write_html("baseline.html", auto_open=True)

    # print("Baseline visualization created: baseline.html")
    return fig


if __name__ == "__main__":
    fig = create_baseline()
    fig.write_html("baseline.html", auto_open=True)
    print("Baseline visualization created: baseline.html")
