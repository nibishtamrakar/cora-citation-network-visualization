from collections import defaultdict
from functools import lru_cache
from statistics import mean

import networkx as nx
import plotly.graph_objects as go

from matrix_data import load_matrix_data
from paper_metadata import paper_hover

data = load_matrix_data()
G = data["graph"]
communities = data["communities"]


def community_links(community_a, community_b):
    """Return each link counted in the selected matrix cell once."""
    group_a = communities[community_a - 1]
    group_b = communities[community_b - 1]
    if community_a == community_b:
        links = [tuple(sorted(edge, key=int)) for edge in G.subgraph(group_a).edges()]
    else:
        links = [(source, target) for source in group_a for target in G[source] if target in group_b]
    return sorted(links, key=lambda edge: (int(edge[0]), int(edge[1])))


@lru_cache(maxsize=10)
def community_positions(community):
    """Compute a stable layout using only the links inside this community."""
    members = sorted(communities[community - 1], key=int)
    graph = nx.Graph()
    graph.add_nodes_from(members)
    graph.add_edges_from(community_links(community, community))
    return nx.spring_layout(graph, seed=42)


def separated_positions(community_a, community_b, links):
    left_layout = community_positions(community_a)
    right_layout = community_positions(community_b)
    positions = {
        paper: (x_offset + 0.44 * x, 0.9 * y)
        for layout, x_offset in ((left_layout, -0.93), (right_layout, 0.93))
        for paper, (x, y) in layout.items()
    }

    # Place cross-community endpoints on the facing sides of the groups.
    # Order the two sides by their neighbors' ranks to reduce line crossings.
    left_neighbors = defaultdict(list)
    right_neighbors = defaultdict(list)
    for left, right in links:
        left_neighbors[left].append(right)
        right_neighbors[right].append(left)

    left_order = sorted(left_neighbors, key=lambda paper: positions[paper][1])
    right_order = sorted(right_neighbors, key=lambda paper: positions[paper][1])
    for _ in range(2):
        left_ranks = {paper: rank for rank, paper in enumerate(left_order)}
        right_order.sort(key=lambda paper: mean(left_ranks[n] for n in right_neighbors[paper]))
        right_ranks = {paper: rank for rank, paper in enumerate(right_order)}
        left_order.sort(key=lambda paper: mean(right_ranks[n] for n in left_neighbors[paper]))

    for order, x in ((left_order, -0.40), (right_order, 0.40)):
        for rank, paper in enumerate(order):
            y = 0 if len(order) == 1 else -0.9 + 1.8 * rank / (len(order) - 1)
            positions[paper] = (x, y)

    return positions


def add_edges(figure, links, positions, name, color, width):
    if not links:
        return
    x, y = [], []
    for source, target in links:
        x0, y0 = positions[source]
        x1, y1 = positions[target]
        x.extend([x0, x1, None])
        y.extend([y0, y1, None])
    figure.add_trace(go.Scattergl(
        x=x, y=y, mode="lines", line=dict(color=color, width=width),
        hoverinfo="skip", name=name
    ))


def create_linked_network(community_a, community_b, selected_link=None):
    same_community = community_a == community_b
    links = community_links(community_a, community_b)
    internal_links = community_links(community_a, community_a)
    groups = [(community_a, "#0072B2", 0)]
    positions = community_positions(community_a)
    bridge_papers = set()

    if not same_community:
        internal_links.extend(community_links(community_b, community_b))
        positions = separated_positions(community_a, community_b, links)
        groups = [(community_a, "#0072B2", -0.93), (community_b, "#00805E", 0.93)]
        bridge_papers = {paper for link in links for paper in link}

    fig = go.Figure()
    add_edges(fig, internal_links, positions, "Within-community links", "rgba(100,116,139,0.18)", 0.7)
    if not same_community:
        add_edges(fig, links, positions, f"Between-community links ({len(links)})", "#B45309", 1.8)

    for community, color, label_x in groups:
        members = sorted(communities[community - 1], key=int)
        x, y = zip(*(positions[paper] for paper in members))
        fig.add_trace(go.Scattergl(
            x=x, y=y, customdata=members, mode="markers",
            marker=dict(size=[8 if paper in bridge_papers else 4 for paper in members], color=color),
            hovertext=[paper_hover(paper, f"Community: C{community}") for paper in members],
            hoverinfo="text", name=f"C{community} papers"
        ))
        fig.add_annotation(
            x=label_x, y=1.14, text=f"C{community} · {len(members)} papers",
            font=dict(color=color, size=14), showarrow=False
        )

    if selected_link in links:
        first, second = selected_link
        x, y = zip(positions[first], positions[second])
        fig.add_trace(go.Scattergl(
            x=x, y=y, mode="lines+markers",
            line=dict(color="#7C3AED", width=5),
            marker=dict(size=14, color="#7C3AED", line=dict(width=2, color="#FFFFFF")),
            hovertext=[
                paper_hover(first, f"Community: C{community_a}"),
                paper_hover(second, f"Community: C{community_b}")
            ],
            hoverinfo="text", name="Selected citation link"
        ))

    title = f"C{community_a} · {len(links)} internal citation links"
    if not same_community:
        title = f"C{community_a}–C{community_b} · {len(links)} cross-community citation links"
    fig.update_layout(
        title=dict(text=title, x=0, xref="paper", automargin=True),
        template="plotly_white",
        hovermode="closest",
        xaxis=dict(visible=False, range=[-1.45, 1.45] if not same_community else [-1.1, 1.1]),
        yaxis=dict(visible=False, range=[-1.05, 1.22]),
        margin=dict(l=20, r=20, t=55, b=70),
        legend=dict(orientation="h", x=0, y=-0.04, yanchor="top")
    )
    return fig
