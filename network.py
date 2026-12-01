
import networkx as nx
from data import load_cora_data


def build_network():
    """Build an undirected citation network from the Cora dataset."""

    nodes, edges = load_cora_data()

    G = nx.Graph()

    # Add publications as nodes
    for _, paper in nodes.iterrows():
        G.add_node(
            paper["paper_id"],
            category=paper["category"]
        )

    # Add citation relationships
    for _, citation in edges.iterrows():
        G.add_edge(
            citation["source"],
            citation["target"]
        )

    return G


if __name__ == "__main__":
    G = build_network()

    print("CORA CITATION NETWORK")
    print("---------------------")
    print(f"Total nodes: {G.number_of_nodes()}")
    print(f"Total edges: {G.number_of_edges()}")
    print(f"Connected components: {nx.number_connected_components(G)}")
    print(f"Network density: {nx.density(G):.6f}")

    # Find the five most connected papers
    top_papers = sorted(
        G.degree,
        key=lambda item: item[1],
        reverse=True
    )[:5]

    print("\nTop 5 most connected papers:")
    for paper_id, degree in top_papers:
        print(f"Paper {paper_id}: {degree} connections")
