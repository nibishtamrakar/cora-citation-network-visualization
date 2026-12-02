
import json
from pathlib import Path

import networkx as nx

from network import build_network


OUTPUT_FILE = (
    Path(__file__).resolve().parent
    / "data"
    / "network_positions.json"
)


def main():
    print("Loading Cora citation network...")

    G = build_network()

    print("Calculating network layout...")

    positions = nx.spring_layout(
        G,
        seed=42,
        iterations=50
    )

    # Convert NumPy coordinates into JSON values
    serializable_positions = {
        str(node): [
            float(coords[0]),
            float(coords[1])
        ]
        for node, coords in positions.items()
    }

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with OUTPUT_FILE.open(
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(serializable_positions, file)

    print(f"Saved {len(positions)} node positions.")
    print(f"Output: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
