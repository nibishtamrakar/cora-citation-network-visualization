
import networkx as nx
import plotly.graph_objects as go

from dash import Dash, dcc, html, Input, Output, State
from dash.exceptions import PreventUpdate

from network import build_network


# Load the network once
G = build_network()

# Calculate positions once so the layout stays consistent
positions = nx.spring_layout(
    G,
    seed=42,
    iterations=50
)

# Create the Dash application
app = Dash(__name__)

# Sort paper IDs
paper_ids = sorted(G.nodes(), key=int)


# Web application layout
app.layout = html.Div(
    [
        html.H1("Cora Citation Network Explorer"),

        html.P(
            "Select a scientific paper to explore "
            "its citation connections."
        ),

        html.Label("Select a Paper ID:"),

        dcc.Dropdown(
            id="paper-dropdown",
            options=[
                {
                    "label": f"Paper {paper_id}",
                    "value": paper_id
                }
                for paper_id in paper_ids
            ],
            value="35",
            searchable=True,
            clearable=False,
            style={"width": "350px"}
        ),

        html.Div(
            id="paper-info",
            style={
                "marginTop": "20px",
                "fontSize": "16px"
            }
        ),

        dcc.Graph(
            id="citation-network",
            style={"height": "750px"}
        )
    ],
    style={
        "padding": "30px",
        "fontFamily": "Arial, sans-serif"
    }
)


# Update the visualization when a paper is selected
# @app.callback(
#     Output("citation-network", "figure"),
#     Output("paper-info", "children"),
#     Input("paper-dropdown", "value")
# )
def update_network(paper_id):

    if paper_id not in G:
        return go.Figure(), "Paper not found."

    neighbors = set(G.neighbors(paper_id))
    unrelated = sorted(
                    set(G.nodes()) - neighbors - {paper_id},
                    key=int
                )

    fig = go.Figure()

    # Draw selected paper's connections
    edge_x = []
    edge_y = []

    for neighbor in neighbors:
        x0, y0 = positions[paper_id]
        x1, y1 = positions[neighbor]

        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])

    fig.add_trace(
        go.Scattergl(
            x=edge_x,
            y=edge_y,
            mode="lines",
            line=dict(
                color="#F39C12",
                width=1.5
            ),
            hoverinfo="skip",
            name="Citation connections"
        )
    )

    # Unrelated papers
    fig.add_trace(
        go.Scattergl(
            x=[positions[n][0] for n in unrelated],
            y=[positions[n][1] for n in unrelated],
            customdata=list(unrelated),
            mode="markers",
            marker=dict(
                size=4,
                color="#CCCCCC",
                opacity=0.15
            ),
            hovertemplate="Paper ID: %{customdata}<extra></extra>",
            name="Other papers"
        )
    )

    # Connected papers
    connected_nodes = sorted(neighbors)
    fig.add_trace(
        go.Scattergl(
            x=[positions[n][0] for n in connected_nodes],
            y=[positions[n][1] for n in connected_nodes],
            customdata=connected_nodes,
            mode="markers",
            marker=dict(
                size=7,
                color="#3498DB"
            ),
            text=[
                f"Paper ID: {n}<br>"
                f"Category: {G.nodes[n]['category']}"
                for n in connected_nodes
            ],
            hoverinfo="text",
            name="Connected papers"
        )
    )


    # Selected paper
    x, y = positions[paper_id]
    fig.add_trace(
        go.Scattergl(
            x=[x],
            y=[y],
            customdata=[paper_id],
            mode="markers+text",
            marker=dict(
                size=18,
                color="#E74C3C"
            ),
            text=[f"Paper {paper_id}"],
            textposition="top center",
            hovertemplate=(
                f"Paper ID: {paper_id}<br>"
                f"Category: {G.nodes[paper_id]['category']}"
                "<extra></extra>"
            ),
            name="Selected paper"
        )
    )

    fig.update_layout(
        title=f"Citation Neighborhood — Paper {paper_id}",
        template="plotly_white",
        hovermode="closest",
        xaxis=dict(visible=False),
        yaxis=dict(
            visible=False,
            scaleanchor="x"
        ),
        margin=dict(l=20, r=20, t=60, b=20)
    )

    paper_info = html.Div([
        html.H3(f"Paper {paper_id}"),
        html.P(
            f"Research Category: "
            f"{G.nodes[paper_id]['category']}"
        ),
        html.P(
            f"Number of Connections: {len(neighbors)}"
        )
    ])

    return fig, paper_info



@app.callback(
    Output("paper-dropdown", "value"),
    Input("citation-network", "clickData"),
    State("paper-dropdown", "value"),
    prevent_initial_call=True
)
def select_paper_from_graph(click_data, current_paper):

    if not click_data:
        raise PreventUpdate

    point = click_data["points"][0]

    # Ignore clicks on traces without a paper ID
    if "customdata" not in point:
        raise PreventUpdate

    selected_id = str(point["customdata"])

    # Avoid unnecessary updates
    if selected_id == current_paper:
        raise PreventUpdate

    return selected_id


if __name__ == "__main__":
    app.run(debug=True)
