
from collections import defaultdict
from math import ceil

import plotly.graph_objects as go

from dash import Dash, ctx, dcc, html, Input, Output, State
from dash.exceptions import PreventUpdate

from network import build_network
from layout import load_positions
from paper_metadata import PAPER_METADATA, paper_hover, paper_label

# Load the network once
G = build_network()
force_positions = load_positions()

CATEGORY_COLORS = {
    "Case_Based": "#0072B2",
    "Genetic_Algorithms": "#B45F06",
    "Neural_Networks": "#00805E",
    "Probabilistic_Methods": "#A23B72",
    "Reinforcement_Learning": "#387C9D",
    "Rule_Learning": "#B43C22",
    "Theory": "#6652A3",
}
PAPERS_PER_ROW = 16
FOCUS_MARKER = dict(size=15, color="#1E293B", line=dict(color="white", width=2))

# Create the Dash application
app = Dash(__name__)

# Sort paper IDs
paper_ids = sorted(G.nodes(), key=int)


def neighborhood_comparison():
    return html.Div([
        dcc.Graph(id=graph_id, config={"responsive": True})
        for graph_id in ("citation-network", "force-neighborhood")
    ], className="citation-neighborhood")


# Web application layout
app.layout = html.Div(
    [
        html.H1("Cora Citation Network Explorer"),

        html.P(
            "Each dot is a direct citation neighbor. Click a dot to explore that paper."
        ),

        html.Label("Search by title, year, or paper ID"),

        dcc.Dropdown(
            id="paper-dropdown",
            options=[
                {
                    "label": paper_label(paper_id),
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

        neighborhood_comparison()
    ],
    style={
        "padding": "30px",
        "fontFamily": "Arial, sans-serif"
    }
)


# Update the visualization when a paper is selected
def update_network(paper_id):

    if paper_id not in G:
        return go.Figure(), "Paper not found."

    groups = defaultdict(list)
    for neighbor in sorted(G.neighbors(paper_id), key=int):
        groups[G.nodes[neighbor]["category"]].append(neighbor)

    neighbor_count = sum(len(papers) for papers in groups.values())
    fig = go.Figure()
    total_rows = sum(ceil(len(papers) / PAPERS_PER_ROW) + 1.5 for papers in groups.values())
    focus_x = -3
    focus_y = total_rows / 2
    row = 0
    for category, papers in sorted(groups.items(), key=lambda item: (-len(item[1]), item[0])):
        name = category.replace("_", " ")
        color = CATEGORY_COLORS[category]
        rows = ceil(len(papers) / PAPERS_PER_ROW)
        x = [index % PAPERS_PER_ROW for index in range(len(papers))]
        y = [row + 1 + index // PAPERS_PER_ROW for index in range(len(papers))]
        edge_x = []
        edge_y = []
        for neighbor_x, neighbor_y in zip(x, y):
            edge_x.extend([focus_x, neighbor_x, None])
            edge_y.extend([focus_y, neighbor_y, None])
        fig.add_trace(go.Scatter(
            x=edge_x,
            y=edge_y,
            mode="lines",
            line=dict(color="rgba(100,116,139,0.19)", width=1),
            hoverinfo="skip",
            showlegend=False,
            legendgroup=category,
            zorder=-1
        ))
        fig.add_annotation(
            x=0, y=row, text=name, showarrow=False, xanchor="left",
            font=dict(color=color, size=13), bgcolor="white"
        )
        fig.add_trace(go.Scatter(
            x=x,
            y=y,
            customdata=papers,
            mode="markers",
            marker=dict(size=9, color=color),
            hovertext=[paper_hover(neighbor, f"Category: {name}") for neighbor in papers],
            hoverinfo="text",
            legendgroup=category,
            name=f"{name} ({len(papers)})"
        ))
        row += rows + 1.5

    fig.add_trace(go.Scatter(
        x=[focus_x],
        y=[focus_y],
        mode="markers+text",
        text=[f"Paper {paper_id}"],
        textposition="top center",
        marker=FOCUS_MARKER,
        hovertext=[paper_hover(paper_id, "Selected paper")],
        hoverinfo="text",
        showlegend=False
    ))

    fig.update_layout(
        title=dict(text="Grouped by research category", x=0, xref="paper", automargin=True),
        template="plotly_white",
        autosize=True,
        hovermode="closest",
        showlegend=True,
        legend=dict(
            orientation="h",
            x=0,
            y=-0.04,
            yanchor="top",
            groupclick="togglegroup"
        ),
        xaxis=dict(visible=False, range=[-5, PAPERS_PER_ROW - 0.5], fixedrange=True),
        yaxis=dict(visible=False, range=[max(row, 3), -0.7], fixedrange=True),
        height=max(290, ceil(175 + row * 22)),
        margin=dict(l=12, r=14, t=55, b=105)
    )

    if not groups:
        fig.add_annotation(
            text="No direct citation neighbors",
            x=0.5, y=0.9, xref="paper", yref="paper", showarrow=False
        )

    title, year = PAPER_METADATA.get(paper_id, (None, None))
    details = [html.H3(title or f"Paper {paper_id}")]
    if title:
        details.append(html.P(f"Paper {paper_id}"))
    if year:
        details.append(html.P(f"Publication year: {year}"))
    details.extend([
        html.P(
            f"Research Category: "
            f"{G.nodes[paper_id]['category'].replace('_', ' ')}"
        ),
        html.P(
            f"Number of Connections: {neighbor_count}"
        )
    ])

    return fig, html.Div(details)


def force_neighborhood(paper_id, grouped):
    """Place the same papers at their precomputed force-directed positions."""
    if paper_id not in G:
        return go.Figure()
    focus_x, focus_y = force_positions[paper_id]
    edge_x, edge_y = [], []
    fig = go.Figure()
    for trace in grouped.data:
        if trace.customdata is None:
            continue
        neighbors = list(trace.customdata)
        positions = [force_positions[neighbor] for neighbor in neighbors]
        x, y = zip(*positions)
        for neighbor_x, neighbor_y in positions:
            edge_x.extend([focus_x, neighbor_x, None])
            edge_y.extend([focus_y, neighbor_y, None])
        fig.add_trace(go.Scatter(
            x=x, y=y, customdata=neighbors, mode="markers",
            marker=trace.marker, hovertext=trace.hovertext, hoverinfo="text",
            showlegend=False
        ))
    fig.add_trace(go.Scatter(
        x=edge_x, y=edge_y, mode="lines",
        line=dict(color="rgba(100,116,139,0.19)", width=1),
        hoverinfo="skip", showlegend=False, zorder=-1
    ))
    fig.add_trace(go.Scatter(
        x=[focus_x], y=[focus_y], mode="markers+text", text=[f"Paper {paper_id}"],
        textposition="top center", marker=FOCUS_MARKER,
        hovertext=[paper_hover(paper_id, "Selected paper")], hoverinfo="text",
        showlegend=False
    ))
    fig.update_layout(
        title=dict(text="Force-directed neighborhood", x=0, xref="paper", automargin=True),
        template="plotly_white", height=grouped.layout.height,
        margin=dict(l=12, r=14, t=55, b=105),
        xaxis=dict(visible=False),
        yaxis=dict(visible=False, scaleanchor="x", scaleratio=1)
    )
    return fig


@app.callback(
    Output("citation-network", "figure"),
    Output("force-neighborhood", "figure"),
    Output("paper-info", "children"),
    Input("paper-dropdown", "value")
)
def update_neighborhood_comparison(paper_id):
    grouped, details = update_network(paper_id)
    return grouped, force_neighborhood(paper_id, grouped), details


@app.callback(
    Output("paper-dropdown", "value"),
    Input("citation-network", "clickData"),
    Input("force-neighborhood", "clickData"),
    State("paper-dropdown", "value"),
    prevent_initial_call=True
)
def select_from_comparison(grouped_click, force_click, current_paper):
    click_data = force_click if ctx.triggered_id == "force-neighborhood" else grouped_click
    return select_paper_from_graph(click_data, current_paper)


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
