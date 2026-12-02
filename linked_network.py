
import networkx as nx
import plotly.graph_objects as go

from matrix_data import load_matrix_data


# Load the same graph and communities used by the matrix
data = load_matrix_data()

G = data["graph"]
communities = data["communities"]

# Fixed layout for all linked selections
positions = nx.spring_layout(
    G,
    seed=42,
    iterations=50
)


def create_linked_network(community_a, community_b):
    """
    Show the papers belonging to the selected communities.
    """

    # Community IDs are 1-based
    group_a = set(communities[community_a - 1])
    group_b = set(communities[community_b - 1])

    selected_nodes = group_a | group_b

    # Create a subgraph containing selected papers
    subgraph = G.subgraph(selected_nodes)

    fig = go.Figure()

    # Separate internal and between-community links
    internal_x = []
    internal_y = []
    between_x = []
    between_y = []

    for source, target in subgraph.edges():

        x0, y0 = positions[source]
        x1, y1 = positions[target]

        if (
            (source in group_a and target in group_b)
            or
            (source in group_b and target in group_a)
        ) and community_a != community_b:

            between_x.extend([x0, x1, None])
            between_y.extend([y0, y1, None])

        else:
            internal_x.extend([x0, x1, None])
            internal_y.extend([y0, y1, None])

    # Internal citation links
    fig.add_trace(
        go.Scattergl(
            x=internal_x,
            y=internal_y,
            mode="lines",
            line=dict(
                color="rgba(160,160,160,0.2)",
                width=0.6
            ),
            hoverinfo="skip",
            name="Internal connections"
        )
    )

    # Between-community citation links
    fig.add_trace(
        go.Scattergl(
            x=between_x,
            y=between_y,
            mode="lines",
            line=dict(
                color="#F39C12",
                width=2
            ),
            hoverinfo="skip",
            name="Between-community connections"
        )
    )

    # Community A nodes
    fig.add_trace(
        go.Scattergl(
            x=[positions[n][0] for n in group_a],
            y=[positions[n][1] for n in group_a],
            customdata=list(group_a),
            mode="markers",
            marker=dict(
                size=7,
                color="#3498DB"
            ),
            hovertemplate=(
                "Paper ID: %{customdata}<br>"
                f"Community: C{community_a}"
                "<extra></extra>"
            ),
            name=f"Community {community_a}"
        )
    )

    # Community B nodes (if different)
    if community_a != community_b:

        fig.add_trace(
            go.Scattergl(
                x=[positions[n][0] for n in group_b],
                y=[positions[n][1] for n in group_b],
                customdata=list(group_b),
                mode="markers",
                marker=dict(
                    size=7,
                    color="#2ECC71"
                ),
                hovertemplate=(
                    "Paper ID: %{customdata}<br>"
                    f"Community: C{community_b}"
                    "<extra></extra>"
                ),
                name=f"Community {community_b}"
            )
        )

        fig.update_layout(
            title=(
                f"Community Network: C{community_a} "
                f"and C{community_b}"
            ),
            template="plotly_white",
            autosize=True,
            hovermode="closest",

            xaxis=dict(
                visible=False,
                showgrid=False,
                zeroline=False
            ),

            yaxis=dict(
                visible=False,
                showgrid=False,
                zeroline=False,
                scaleanchor="x",
                scaleratio=1
            ),

            height=560,

            margin=dict(
                l=20,
                r=20,
                t=60,
                b=20
            ),

            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="left",
                x=0
            )
        )

    return fig
