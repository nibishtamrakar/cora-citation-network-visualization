
from pathlib import Path
import pandas as pd

# Dataset location
DATA_DIR = Path(__file__).resolve().parent / "data"


def load_cora_data():
    """
    Load the Cora citation network dataset.

    Returns:
        nodes: DataFrame containing paper information
        edges: DataFrame containing citation relationships
    """

    # Load paper information
    nodes = pd.read_csv(
        DATA_DIR / "cora.content",
        sep=r"\s+",
        header=None
    )

    # Load citation relationships
    edges = pd.read_csv(
        DATA_DIR / "cora.cites",
        sep=r"\s+",
        header=None,
        names=["source", "target"],
        dtype=str
    )

    # Rename columns in the nodes dataset
    feature_count = nodes.shape[1] - 2

    nodes.columns = (
        ["paper_id"]
        + [f"feature_{i}" for i in range(feature_count)]
        + ["category"]
    )

    # Keep paper IDs as strings for consistency
    nodes["paper_id"] = nodes["paper_id"].astype(str)

    return nodes, edges


if __name__ == "__main__":

    nodes, edges = load_cora_data()

    print("CORA CITATION NETWORK")
    print("---------------------")

    print(f"Total publications: {len(nodes)}")
    print(f"Total citation links: {len(edges)}")
    print(f"Total word features: {len(nodes.columns) - 2}")
    print(f"Research categories: {nodes['category'].nunique()}")

    print("\nResearch categories:")
    print(nodes["category"].value_counts())

    print("\nSample publications:")
    print(nodes[["paper_id", "category"]].head())

    print("\nSample citation relationships:")
    print(edges.head())
