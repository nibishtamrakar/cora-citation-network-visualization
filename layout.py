
import json
from pathlib import Path


POSITIONS_FILE = (
    Path(__file__).resolve().parent
    / "data"
    / "network_positions.json"
)


def load_positions():
    if not POSITIONS_FILE.exists():
        raise FileNotFoundError(
            "Precomputed positions not found. "
            "Run: python precompute_layout.py"
        )

    with POSITIONS_FILE.open(
        "r",
        encoding="utf-8"
    ) as file:
        saved_positions = json.load(file)

    return {
        str(node): tuple(coords)
        for node, coords in saved_positions.items()
    }
