
import numpy as np
import plotly.graph_objects as go

from dash import Dash, dcc, html, Input, Output
from dash.exceptions import PreventUpdate

from communities import detect_communities, analyze_communities


# ============================================================
# 1. LOAD NETWORK AND COMMUNITY DATA
# ============================================================

G, communities = detect_communities()

community_info = analyze_communities(
    G,
    communities,
    top_n=10
)

# Select the 10 largest communities
top_communities = sorted(
    communities,
    key=len,
    reverse=True
)[:10]

n = len(top_communities)

# Map papers to their community index
community_map = {}

for index, community in enumerate(top_communities):
    for paper_id in community:
        community_map[paper_id] = index


# ============================================================
# 2. BUILD COMMUNITY ADJACENCY MATRIX
# ============================================================

matrix = np.zeros((n, n), dtype=int)

for source, target in G.edges():

    source_group = community_map.get(source)
    target_group = community_map.get(target)

    if source_group is None or target_group is None:
        continue

    if source_group == target_group:
        matrix[source_group, target_group] += 1
    else:
        matrix[source_group, target_group] += 1
        matrix[target_group, source_group] += 1


# Community labels
labels = [
    f"C{info['community_id']} ({info['size']} papers)"
    for info in community_info
]

# Community hover information
community_details = [
    (
        f"Community {info['community_id']}<br>"
        f"Dominant category: "
        f"{info['dominant_category'].replace('_', ' ')}<br>"
        f"Dominance: {info['dominant_percentage']:.1f}%<br>"
        f"Total papers: {info['size']}"
    )
    for info in community_info
]

# Tooltip data for every matrix cell
hover_data = [
    [
        f"Row community:<br>{community_details[i]}<br><br>"
        f"Column community:<br>{community_details[j]}"
        for j in range(n)
    ]
    for i in range(n)
]


# ============================================================
# 3. CREATE DASH APPLICATION
# ============================================================

app = Dash(__name__)

app.title = "Cora Community Matrix"

app.layout = html.Div(

    [

        html.H1(
            "Cora Citation Network — Community Matrix"
        ),

        html.P(
            "Explore citation connections within and "
            "between the 10 largest detected communities."
        ),

        # Matrix display controls
        html.Label("Matrix Display Mode:"),

        dcc.RadioItems(
            id="matrix-mode",
            options=[
                {
                    "label": "Full Matrix",
                    "value": "full"
                },
                {
                    "label": "Between-Community Connections",
                    "value": "between"
                }
            ],
            value="full",
            inline=True,
            style={"margin": "15px 0"}
        ),

        html.Div(
            id="matrix-description",
            style={"marginBottom": "15px"}
        ),

        # Community matrix
        dcc.Graph(
            id="community-matrix",
            style={"height": "750px"}
        ),

        html.Hr(),

        # Community details section
        html.H2("Community Details"),

        html.P(
            "Click a matrix cell or select a community "
            "to examine its research categories."
        ),

        # Community selector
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
            clearable=False,
            style={"maxWidth": "450px"}
        ),

        # Community information
        html.Div(
            id="community-details",
            style={"marginTop": "20px"}
        ),

        # Category breakdown chart
        dcc.Graph(
            id="category-breakdown",
            style={"height": "450px"}
        ), 
        html.Hr(),

        html.H2("Compare Research Communities"),

        html.P(
            "Click any cell in the community matrix to "
            "compare the two selected communities."
        ),

        html.Div(
            id="community-comparison",
            children="Select a matrix cell to begin comparing.",
            style={"marginTop": "20px"}
        )

    ],

    style={
        "padding": "30px",
        "fontFamily": "Arial, sans-serif",
        "maxWidth": "1400px",
        "margin": "auto"
    }

)


# ============================================================
# 4. CALLBACK: UPDATE COMMUNITY MATRIX
# ============================================================

@app.callback(
    Output("community-matrix", "figure"),
    Output("matrix-description", "children"),
    Input("matrix-mode", "value")
)
def update_matrix(mode):

    display_matrix = matrix.astype(float).copy()

    if mode == "between":

        # Hide internal connections
        np.fill_diagonal(display_matrix, np.nan)

        description = (
            "Showing connections between different communities. "
            "Internal community connections are hidden."
        )

    else:

        description = (
            "Showing all citation connections, including "
            "connections within communities."
        )

    fig = go.Figure(
        data=go.Heatmap(
            z=display_matrix,
            x=labels,
            y=labels,
            customdata=hover_data,
            colorscale="Blues",
            colorbar=dict(
                title="Citation Links"
            ),
            hovertemplate=(
                "%{customdata}<br><br>"
                "Citation links: %{z}"
                "<extra></extra>"
            )
        )
    )

    fig.update_layout(
        title="Cora Citation Network — Community Matrix",
        template="plotly_white",

        xaxis=dict(
            title="Community",
            tickangle=-45,
            constrain="domain"
        ),

        yaxis=dict(
            title="Community",
            autorange="reversed",
            scaleanchor="x",
            scaleratio=1
        ),

        margin=dict(
            l=120,
            r=80,
            t=80,
            b=150
        ),

        height=750
    )

    return fig, description


# ============================================================
# 5. CALLBACK: SELECT COMMUNITY BY CLICKING MATRIX
# ============================================================

@app.callback(
    Output("community-selector", "value"),
    Input("community-matrix", "clickData"),
    prevent_initial_call=True
)
def select_community(click_data):

    if not click_data:
        raise PreventUpdate

    point = click_data["points"][0]

    # Get clicked row community
    row_label = point.get("y")

    if not row_label:
        raise PreventUpdate

    # Example: "C7 (126 papers)" -> 7
    community_id = int(
        row_label.split(" ")[0].replace("C", "")
    )

    return community_id


# ============================================================
# 6. CALLBACK: UPDATE COMMUNITY DETAILS
# ============================================================

@app.callback(
    Output("community-details", "children"),
    Output("category-breakdown", "figure"),
    Input("community-selector", "value")
)
def update_community_details(community_id):

    if community_id is None:
        raise PreventUpdate

    info = community_info[community_id - 1]

    dominant_category = (
        info["dominant_category"].replace("_", " ")
    )

    # Community information panel
    details = html.Div([

        html.H3(
            f"Community {community_id}"
        ),

        html.P(
            f"Total Papers: {info['size']}"
        ),

        html.P(
            f"Dominant Research Category: "
            f"{dominant_category}"
        ),

        html.P(
            f"Dominant Percentage: "
            f"{info['dominant_percentage']:.1f}%"
        ),

        html.P(
            f"Number of Research Categories: "
            f"{len(info['category_distribution'])}"
        )

    ])

    # Sort category counts
    category_counts = sorted(
        info["category_distribution"].items(),
        key=lambda item: item[1],
        reverse=True
    )

    categories = [
        category.replace("_", " ")
        for category, count in category_counts
    ]

    counts = [
        count
        for category, count in category_counts
    ]

    # Category breakdown bar chart
    fig = go.Figure(
        go.Bar(
            x=counts,
            y=categories,
            orientation="h",
            marker_color="#3498DB",
            text=counts,
            textposition="outside"
        )
    )

    fig.update_layout(
        title=(
            f"Research Categories — Community {community_id}"
        ),

        template="plotly_white",

        xaxis=dict(
            title="Number of Papers",
            rangemode="tozero"
        ),

        yaxis=dict(
            title="Research Category",
            autorange="reversed"
        ),

        margin=dict(
            l=180,
            r=70,
            t=70,
            b=60
        ),

        height=450
    )

    return details, fig


# ============================================================
# 7. CALLBACK: COMPARE TWO COMMUNITIES
# ============================================================

@app.callback(
    Output("community-comparison", "children"),
    Input("community-matrix", "clickData")
)
def compare_communities(click_data):

    if not click_data:
        return html.P(
            "Click a matrix cell to compare communities."
        )

    point = click_data["points"][0]

    row_label = point.get("y")
    col_label = point.get("x")

    # Identify communities using their matrix labels
    if row_label not in labels or col_label not in labels:
        return html.P("Please select a valid matrix cell.")

    row_index = labels.index(row_label)
    col_index = labels.index(col_label)

    row_info = community_info[row_index]
    col_info = community_info[col_index]

    # Actual number of links between these communities
    link_count = int(matrix[row_index, col_index])

    # Build the category breakdown chart for one community
    def make_category_chart(info):

        category_counts = sorted(
            info["category_distribution"].items(),
            key=lambda item: item[1],
            reverse=True
        )

        categories = [
            category.replace("_", " ")
            for category, count in category_counts
        ]

        counts = [
            count
            for category, count in category_counts
        ]

        fig = go.Figure(
            go.Bar(
                x=counts,
                y=categories,
                orientation="h",
                marker_color="#3498DB",
                text=counts,
                textposition="outside"
            )
        )

        fig.update_layout(
            title=f"Community {info['community_id']}",
            template="plotly_white",
            xaxis=dict(title="Number of Papers"),
            yaxis=dict(
                autorange="reversed",
                title=""
            ),
            margin=dict(
                l=170,
                r=40,
                t=60,
                b=60
            ),
            height=380
        )

        return fig

    # Helper function for community summary
    def make_summary(info):

        dominant = info["dominant_category"].replace(
            "_", " "
        )

        return html.Div(
            [
                html.H3(
                    f"Community {info['community_id']}"
                ),
                html.P(f"Total Papers: {info['size']}"),
                html.P(
                    f"Dominant Category: {dominant}"
                ),
                html.P(
                    "Dominant Percentage: "
                    f"{info['dominant_percentage']:.1f}%"
                ),
                dcc.Graph(
                    figure=make_category_chart(info),
                    config={"displayModeBar": False}
                )
            ],
            style={
                "flex": "1",
                "minWidth": "350px",
                "padding": "15px",
                "border": "1px solid #ddd",
                "borderRadius": "8px"
            }
        )

    # Explain the selected connection
    if row_index == col_index:
        relationship = (
            f"{link_count} internal citation links "
            f"within Community {row_index + 1}."
        )
    else:
        relationship = (
            f"{link_count} citation links connect "
            f"Community {row_index + 1} "
            f"and Community {col_index + 1}."
        )

    comparison = html.Div([

        html.H3(
            f"Community {row_index + 1} "
            f"vs. Community {col_index + 1}"
        ),

        html.P(
            relationship,
            style={
                "fontSize": "18px",
                "fontWeight": "bold"
            }
        ),

        html.Div(
            [
                make_summary(row_info),
                make_summary(col_info)
            ],
            style={
                "display": "flex",
                "gap": "20px",
                "flexWrap": "wrap"
            }
        )
    ])

    return comparison


# ============================================================
# 8. RUN APPLICATION
# ============================================================

if __name__ == "__main__":
    app.run(debug=True, port=8051)
