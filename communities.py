
import networkx as nx

from network import build_network


def detect_communities():
    """
    Detect communities using the Louvain algorithm.
    """

    G = build_network()

    communities = nx.community.louvain_communities(
        G,
        seed=42,
        resolution=1
    )

    # Assign each paper a community ID
    community_map = {}

    for community_id, members in enumerate(communities):
        for paper_id in members:
            community_map[paper_id] = community_id

    nx.set_node_attributes(
        G,
        community_map,
        "community"
    )

    return G, communities


from collections import Counter


def analyze_communities(G, communities, top_n=10):
    """
    Analyze the research categories within
    the largest Louvain communities.
    """

    # Sort communities by size
    top_communities = sorted(
        communities,
        key=len,
        reverse=True
    )[:top_n]

    results = []

    for index, community in enumerate(top_communities, start=1):

        # Get the category of each paper
        categories = [
            G.nodes[paper_id]["category"]
            for paper_id in community
        ]

        # Count papers in each category
        category_counts = Counter(categories)

        # Find the most common category
        dominant_category, dominant_count = (
            category_counts.most_common(1)[0]
        )

        dominant_percentage = (
            dominant_count / len(community)
        ) * 100

        results.append({
            "community_id": index,
            "size": len(community),
            "dominant_category": dominant_category,
            "dominant_percentage": dominant_percentage,
            "category_distribution": dict(category_counts)
        })

    return results



if __name__ == "__main__":

    G, communities = detect_communities()

    print("CORA COMMUNITY DETECTION")
    print("------------------------")

    print(f"Total papers: {G.number_of_nodes()}")
    print(f"Detected communities: {len(communities)}")

    modularity = nx.community.modularity(
        G,
        communities
    )

    print(f"Modularity score: {modularity:.4f}")

    largest = sorted(
        communities,
        key=len,
        reverse=True
    )[:10]

    print("\n10 largest communities:")

    for i, community in enumerate(largest, start=1):
        print(f"{i}. {len(community)} papers")
        
    # Analyze community research categories
    results = analyze_communities(G, communities)

    print("\nCOMMUNITY RESEARCH CATEGORIES")
    print("-----------------------------")

    for result in results:
        print(
            f"\nCommunity {result['community_id']}"
        )

        print(f"Papers: {result['size']}")

        print(
            f"Dominant category: "
            f"{result['dominant_category']}"
        )

        print(
            f"Dominant percentage: "
            f"{result['dominant_percentage']:.1f}%"
        )

        print("Category breakdown:")

        for category, count in sorted(
            result["category_distribution"].items(),
            key=lambda item: item[1],
            reverse=True
        ):
            print(f"  {category}: {count}")

