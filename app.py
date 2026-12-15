
from dash import Dash, dcc, html, Input, Output
from dash import State
from dash.exceptions import PreventUpdate

from baseline import create_baseline
from search import neighborhood_comparison, select_from_comparison, update_neighborhood_comparison, G as search_graph
from linked_network import community_links, create_linked_network
from paper_metadata import paper_label

from matrix import (
    update_matrix,
    update_community_details,
    compare_communities
)

from matrix_data import load_matrix_data

# Create Dash application
app = Dash(
    __name__,
    suppress_callback_exceptions=True
)
# Expose the underlying Flask server for Vercel
server = app.server

# Calculate the baseline visualization once
baseline_fig = create_baseline()
matrix_data = load_matrix_data()
community_info = matrix_data["community_info"]

app.title = "Cora Citation Network Explorer"

# Main dashboard layout
app.layout = html.Div([
    html.Header(html.H1("Cora Citation Network Explorer"), className="dashboard-header"),
    dcc.Tabs(
        id="main-tabs",
        value="baseline",
        className="dashboard-tabs",
        children=[
            dcc.Tab(
                label=label,
                value=value,
                className="dashboard-tab",
                selected_className="dashboard-tab--selected"
            )
            for label, value in (
                ("Research Overview", "overview"),
                ("Baseline Network", "baseline"),
                ("Interactive Network", "interactive"),
                ("Community Matrix", "matrix"),
            )
        ]
    ),
    html.Main(id="tab-content", className="dashboard-content")
], className="dashboard")


# Update content when users switch tabs
@app.callback(
    Output("tab-content", "children"),
    Input("main-tabs", "value")
)
def display_tab(tab):
    
    if tab == "overview":
        return html.Div([
            html.H2("Research Overview"),
            html.Section([
                html.H3("Research question"),
                html.P(
                    "How do interactive highlighting and community matrices affect "
                    "people's ability to explore a citation network?"
                ),
            ], className="dashboard-card"),
            html.Section([
                html.H3("Cora dataset"),
                html.Dl([
                    html.Div([html.Dt(label), html.Dd(f"{value:,}")], className="overview-stat")
                    for label, value in (
                        ("Papers", search_graph.number_of_nodes()),
                        ("Citation links", search_graph.number_of_edges()),
                        ("Research categories", len({item["category"] for _, item in search_graph.nodes(data=True)})),
                        ("Communities in the matrix", len(community_info)),
                    )
                ], className="overview-stats"),
                html.P(
                    f"The matrix covers the {len(community_info)} largest Louvain communities "
                    f"({sum(info['size'] for info in community_info):,} papers). "
                    "Paper titles and years appear where metadata is available."
                ),
            ], className="dashboard-card"),
            html.Section([
                html.H3("Planned usability study"),
                html.P(
                    "Participants will identify linked papers and compare community connections. "
                    "We will record accuracy, completion time, and perceived difficulty."
                ),
            ], className="dashboard-card"),
        ], className="dashboard-view")

    elif tab == "baseline":
        return html.Div([
            html.H2("Baseline Network"),
            html.Section([
                html.P("A force-directed view of all 2,708 papers and 5,278 citation links."),
                dcc.Graph(
                    id="baseline-graph",
                    figure=baseline_fig,
                    config={"responsive": True}
                ),
            ], className="dashboard-card"),
        ], className="dashboard-view")

    elif tab == "interactive":
        return html.Div([
            html.H2("Interactive Network"),
            html.Section([
                html.Label("Search by title, year, or paper ID", htmlFor="paper-dropdown"),
                dcc.Dropdown(
                    id="paper-dropdown",
                    options=[
                        {"label": paper_label(paper_id), "value": paper_id}
                        for paper_id in sorted(search_graph.nodes(), key=int)
                    ],
                    value="35",
                    searchable=True,
                    clearable=False,
                    className="paper-search"
                ),
                html.Div(id="paper-info", className="dashboard-details"),
                html.P("Click a dot in either view to explore that paper."),
                neighborhood_comparison(),
            ], className="dashboard-card"),
        ], className="dashboard-view")

    elif tab == "matrix":

        return html.Div([

            html.H2("Community Matrix"),

            # TOP ROW: MATRIX (60%) + DETAILS (40%)
            html.Div([

                # VIEW 1: COMMUNITY MATRIX
                html.Div([

                    html.H3("Community Connections"),

                    dcc.RadioItems(
                        id="matrix-mode",
                        options=[
                            {
                                "label": "Full Matrix",
                                "value": "full"
                            },
                            {
                                "label": "Between Communities",
                                "value": "between"
                            }
                        ],
                        value="between",
                        inline=True,
                        className="matrix-mode"
                    ),

                    html.Div(
                        id="matrix-description",
                        className="matrix-description"
                    ),

                    dcc.Graph(
                        id="community-matrix",
                        style={
                            "height": "650px",
                            "width": "100%"
                        },
                        config={"responsive": True}
                    )

                ], className="dashboard-card"),

                # VIEW 2: COMMUNITY DETAILS
                html.Div([

                    html.H3("Community Details"),

                    html.P(
                        "Select a community or click a "
                        "cell in the matrix."
                    ),

                    dcc.Dropdown(
                        id="community-selector",
                        options=[
                            {
                                "label": (
                                    f"C{info['community_id']} — "
                                    f"{info['dominant_category'].replace('_', ' ')}"
                                ),
                                "value": info["community_id"]
                            }
                            for info in community_info
                        ],
                        value=1,
                        clearable=False
                    ),

                    html.Div(
                        id="community-details",
                        className="dashboard-details"
                    ),

                    dcc.Graph(
                        id="category-breakdown",
                        style={
                            "height": "370px",
                            "width": "100%"
                        },
                        config={"responsive": True}
                    )

                ], className="dashboard-card")

            ], className="matrix-dashboard-top"),

            # SELECTED COMMUNITY NETWORK
            html.Div([

                html.H3("Selected Community Network"),

                html.H4(id="matrix-link-count"),
                html.P("Select a citation link to highlight it in the network."),
                dcc.RadioItems(id="matrix-link-selector", className="matrix-link-selector"),
                dcc.Graph(
                    id="matrix-linked-network",
                    style={
                        "height": "560px",
                        "width": "100%",
                        "minWidth": "0"
                    },
                    config={"responsive": True}
                )

            ], className="dashboard-card"),

            # BOTTOM ROW: COMMUNITY COMPARISON
            html.Div([

                html.H3("Compare Research Communities"),

                html.Div(
                    id="community-comparison",
                    children=(
                        "Select a matrix cell to begin comparing."
                    )
                )

            ], className="dashboard-card")

        ], className="dashboard-view")

    return html.Div("Select a visualization.")



@app.callback(
    Output("citation-network", "figure"),
    Output("force-neighborhood", "figure"),
    Output("paper-info", "children"),
    Input("paper-dropdown", "value")
)
def update_interactive_network(paper_id):
    return update_neighborhood_comparison(paper_id)



@app.callback(
    Output("paper-dropdown", "value"),
    Input("citation-network", "clickData"),
    Input("force-neighborhood", "clickData"),
    State("paper-dropdown", "value"),
    prevent_initial_call=True
)
def select_paper(grouped_click, force_click, current_paper):
    return select_from_comparison(grouped_click, force_click, current_paper)



# ============================================================
# COMMUNITY MATRIX CALLBACKS
# ============================================================

# Update matrix when display mode changes
@app.callback(
    Output("community-matrix", "figure"),
    Output("matrix-description", "children"),
    Input("matrix-mode", "value")
)
def update_dashboard_matrix(mode):
    return update_matrix(mode)


# Select a community by clicking a matrix cell
@app.callback(
    Output("community-selector", "value"),
    Input("community-matrix", "clickData"),
    prevent_initial_call=True
)
def select_dashboard_community(click_data):

    if not click_data:
        raise PreventUpdate

    point = click_data["points"][0]
    row_label = point.get("y")

    if not row_label:
        raise PreventUpdate

    community_id = int(
        row_label.split(" ")[0].replace("C", "")
    )

    return community_id


# Update community information and category chart
@app.callback(
    Output("community-details", "children"),
    Output("category-breakdown", "figure"),
    Input("community-selector", "value")
)
def update_dashboard_community_details(community_id):
    return update_community_details(community_id)


# Compare two communities when a cell is clicked
@app.callback(
    Output("community-comparison", "children"),
    Input("community-matrix", "clickData")
)
def update_dashboard_comparison(click_data):
    return compare_communities(click_data)


def matrix_community_pair(click_data):
    if not click_data:
        return 4, 7

    point = click_data["points"][0]

    row_label = point.get("y")
    col_label = point.get("x")

    labels = matrix_data["labels"]

    if row_label not in labels or col_label not in labels:
        raise PreventUpdate

    return labels.index(row_label) + 1, labels.index(col_label) + 1


# Direction confirmed against McCallum's citations and the original papers.
VERIFIED_CITATIONS = {"52835": "1272", "636098": "1272"}


def citation_option(link):
    first, second = link
    if VERIFIED_CITATIONS.get(first) == second:
        label = f"{paper_label(first)} cites {paper_label(second)}"
    elif VERIFIED_CITATIONS.get(second) == first:
        label = f"{paper_label(second)} cites {paper_label(first)}"
    else:
        label = f"{paper_label(first)} — {paper_label(second)}"
    return {"label": label, "value": ":".join(link)}


@app.callback(
    Output("matrix-link-count", "children"),
    Output("matrix-link-selector", "options"),
    Output("matrix-link-selector", "value"),
    Input("community-matrix", "clickData")
)
def update_matrix_links(click_data):
    community_a, community_b = matrix_community_pair(click_data)
    links = community_links(community_a, community_b)
    description = f"C{community_a}–C{community_b}"
    if community_a == community_b:
        description = f"Within C{community_a}"
    noun = "link" if len(links) == 1 else "links"
    heading = f"{description} · {len(links)} citation {noun}"
    options = [citation_option(link) for link in links]
    options.sort(key=lambda option: " cites " not in option["label"])
    return heading, options, None


@app.callback(
    Output("matrix-linked-network", "figure"),
    Input("community-matrix", "clickData"),
    Input("matrix-link-selector", "value")
)
def update_matrix_network(click_data, selected_value):
    community_a, community_b = matrix_community_pair(click_data)
    selected_link = tuple(selected_value.split(":")) if selected_value else None
    return create_linked_network(community_a, community_b, selected_link)




if __name__ == "__main__":
    app.run(debug=True, port=8053)
