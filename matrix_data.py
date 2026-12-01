
import numpy as np

from functools import lru_cache
from communities import detect_communities, analyze_communities


@lru_cache(maxsize=1)
def load_matrix_data():
    """
    Load community information and construct the
    adjacency matrix for the 10 largest communities.
    """

    # Load network and detect Louvain communities
    G, communities = detect_communities()

    # Analyze the largest communities
    community_info = analyze_communities(
        G,
        communities,
        top_n=10
    )

    top_communities = sorted(
        communities,
        key=len,
        reverse=True
    )[:10]

    n = len(top_communities)

    # Map paper IDs to community indices
    community_map = {}

    for index, community in enumerate(top_communities):
        for paper_id in community:
            community_map[paper_id] = index

    # Build adjacency matrix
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

    # Create labels
    labels = [
        f"C{info['community_id']} ({info['size']} papers)"
        for info in community_info
    ]

    # Community descriptions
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

    # Hover information
    hover_data = [
        [
            f"Row community:<br>{community_details[i]}<br><br>"
            f"Column community:<br>{community_details[j]}"
            for j in range(n)
        ]
        for i in range(n)
    ]

    return {
        "graph": G,
        "communities": top_communities,
        "community_info": community_info,
        "matrix": matrix,
        "labels": labels,
        "hover_data": hover_data
    }


if __name__ == "__main__":

    data = load_matrix_data()

    print("MATRIX DATA LOADED")
    print("------------------")
    print(f"Matrix dimensions: {data['matrix'].shape}")
    print(f"Communities: {len(data['communities'])}")

    print(
        "Papers represented:",
        sum(len(c) for c in data["communities"])
    )

    print("C4-C7 links:", data["matrix"][3, 6])
