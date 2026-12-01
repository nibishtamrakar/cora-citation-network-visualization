
import networkx as nx
import plotly.graph_objects as go

from network import build_network


# Colors for the seven Cora research categories
CATEGORY_COLORS = {
    "Case_Based": "#E74C3C",
    "Genetic_Algorithms": "#3498DB",
    "Neural_Networks": "#2ECC71",
    "Probabilistic_Methods": "#F39C12",
    "Reinforcement_Learning": "#9B59B6",
    "Rule_Learning": "#1ABC9C",
    "Theory": "#E91E63"
}


def create_enhanced():
    G = build_network()

    # Calculate node positions
    positions = nx.spring_layout(
        G,
        seed=42,
        iterations=50
    )

    fig = go.Figure()

    # Draw citation connections
    edge_x = []
    edge_y = []

    for source, target in G.edges():
        x0, y0 = positions[source]
        x1, y1 = positions[target]

        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])

    fig.add_trace(
        go.Scattergl(
            x=edge_x,
            y=edge_y,
            mode="lines",
            line=dict(
                width=0.5,
                color="rgba(150,150,150,0.2)"
            ),
            hoverinfo="skip",
            showlegend=False
        )
    )

    # Draw papers grouped by research category
    categories = sorted(
        set(nx.get_node_attributes(G, "category").values())
    )

    for category in categories:
        category_nodes = [
            node for node in G.nodes()
            if G.nodes[node]["category"] == category
        ]

        node_x = []
        node_y = []
        node_text = []

        for node in category_nodes:
            x, y = positions[node]

            node_x.append(x)
            node_y.append(y)

            node_text.append(
                f"Paper ID: {node}<br>"
                f"Category: {category}<br>"
                f"Connections: {G.degree[node]}"
            )

        fig.add_trace(
            go.Scattergl(
                x=node_x,
                y=node_y,
                mode="markers",
                marker=dict(
                    size=6,
                    color=CATEGORY_COLORS[category],
                    opacity=0.85
                ),
                text=node_text,
                hoverinfo="text",
                name=category.replace("_", " ")
            )
        )

    fig.update_layout(
        title="Cora Citation Network — Research Categories",
        template="plotly_white",
        showlegend=True,
        legend=dict(
            title="Research Categories",
            x=1.02,
            y=1
        ),
        hovermode="closest",
        xaxis=dict(visible=False),
        yaxis=dict(visible=False, scaleanchor="x"),
        height=800,
        margin=dict(l=20, r=180, t=60, b=20)
    )

    fig.write_html(
        "enhanced.html",
        auto_open=True
    )

    print("Enhanced visualization created: enhanced.html")


if __name__ == "__main__":
    create_enhanced()
