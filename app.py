
from dash import Dash, dcc, html, Input, Output
from dash import State
from dash.exceptions import PreventUpdate

from baseline import create_baseline
from search import update_network, G as search_graph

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

# Calculate the baseline visualization once
baseline_fig = create_baseline()
matrix_data = load_matrix_data()
community_info = matrix_data["community_info"]

app.title = "Cora Citation Network Explorer"

# Main dashboard layout
app.layout = html.Div([

    html.H1("Cora Citation Network Explorer"),

    html.P(
        "Exploring network readability through interactive "
        "citation network visualizations."
    ),

    # Navigation tabs
    dcc.Tabs(
        id="main-tabs",
        value="baseline",
        children=[

            dcc.Tab(
                label="Baseline Network",
                value="baseline"
            ),

            dcc.Tab(
                label="Interactive Network",
                value="interactive"
            ),

            dcc.Tab(
                label="Community Matrix",
                value="matrix"
            )
        ]
    ),

    # Content changes based on selected tab
    html.Div(
        id="tab-content",
        style={"padding": "25px 0"}
    )

], style={
    "maxWidth": "1800px",
    "width": "100%",
    "margin": "auto",
    "padding": "16px 20px",
    "boxSizing": "border-box",
    "fontFamily": "Arial, sans-serif"
})


# Update content when users switch tabs
@app.callback(
    Output("tab-content", "children"),
    Input("main-tabs", "value")
)
def display_tab(tab):

    if tab == "baseline":
        return html.Div([
            html.H2("Baseline Citation Network"),

            html.P(
                "Standard force-directed visualization "
                "of all 2,708 papers and 5,278 citation links."
            ),

            dcc.Graph(
                id="baseline-graph",
                figure=baseline_fig,
                style={"height": "750px"}
            )
        ])

    elif tab == "interactive":
        return html.Div([
            html.H2("Interactive Citation Network"),

            html.P(
                "Select a paper to highlight its connections."
            ),

            html.Label("Select Paper ID:"),

            dcc.Dropdown(
                id="paper-dropdown",
                options=[
                    {
                        "label": f"Paper {paper_id}",
                        "value": paper_id
                    }
                    for paper_id in sorted(
                        search_graph.nodes(),
                        key=int
                    )
                ],
                value="35",
                searchable=True,
                clearable=False,
                style={"maxWidth": "350px"}
            ),

            html.Div(
                id="paper-info",
                style={"marginTop": "20px"}
            ),

            dcc.Graph(
                id="citation-network",
                style={"height": "750px"}
            )
        ])


    elif tab == "matrix":

        # Shared card styling
        card_style = {
            "backgroundColor": "#FFFFFF",
            "border": "1px solid #E2E8F0",
            "borderRadius": "12px",
            "padding": "12px",
            "minWidth": "0",
            "boxSizing": "border-box"
        }

        return html.Div([

            html.H2("Community Matrix Dashboard"),

            html.P(
                "Explore research communities, their citation "
                "connections, and category distributions."
            ),

            # TOP ROW: MATRIX (60%) + DETAILS (40%)
            html.Div([

                # VIEW 1: COMMUNITY MATRIX
                html.Div([

                    html.H3("Community Connections"),

                    html.Label("Matrix Display Mode:"),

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
                        value="full",
                        inline=True,
                        style={"margin": "15px 0"}
                    ),

                    html.Div(
                        id="matrix-description",
                        style={
                            "marginBottom": "10px",
                            "fontSize": "14px"
                        }
                    ),

                    dcc.Graph(
                        id="community-matrix",
                        style={
                            "height": "650px",
                            "width": "100%"
                        },
                        config={"responsive": True}
                    )

                ], style=card_style),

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
                        style={"marginTop": "20px"}
                    ),

                    dcc.Graph(
                        id="category-breakdown",
                        style={
                            "height": "370px",
                            "width": "100%"
                        },
                        config={"responsive": True}
                    )

                ], style=card_style)

            ], className="matrix-dashboard-top"),

            # BOTTOM ROW: COMMUNITY COMPARISON
            html.Div([

                html.H3("Compare Research Communities"),

                html.P(
                    "Click a matrix cell to compare "
                    "both communities and their "
                    "research categories."
                ),

                html.Div(
                    id="community-comparison",
                    children=(
                        "Select a matrix cell to begin comparing."
                    ),
                    style={"marginTop": "15px"}
                )

            ], style=card_style)

        ], className="matrix-dashboard-layout")

    return html.Div("Select a visualization.")


@app.callback(
    Output("citation-network", "figure"),
    Output("paper-info", "children"),
    Input("paper-dropdown", "value")
)
def update_interactive_network(paper_id):
    return update_network(paper_id)


@app.callback(
    Output("paper-dropdown", "value"),
    Input("citation-network", "clickData"),
    State("paper-dropdown", "value"),
    prevent_initial_call=True
)
def select_paper(click_data, current_paper):

    if not click_data:
        raise PreventUpdate

    point = click_data["points"][0]

    if "customdata" not in point:
        raise PreventUpdate

    selected_id = str(point["customdata"])

    if selected_id == current_paper:
        raise PreventUpdate

    return selected_id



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



if __name__ == "__main__":
    app.run(debug=True, port=8052)
