import json
from html import escape

from data import DATA_DIR


with (DATA_DIR / "paper_metadata.json").open(encoding="utf-8") as file:
    PAPER_METADATA = json.load(file)


def paper_label(paper_id):
    title, year = PAPER_METADATA.get(paper_id, (None, None))
    label = f"Paper {paper_id}"
    if title:
        label = f"{title} · {label}"
    if year:
        label = f"{label} · {year}"
    return label


def paper_hover(paper_id, context):
    title, year = PAPER_METADATA.get(paper_id, (None, None))
    lines = [title, f"Paper {paper_id}", str(year) if year else None, context]
    return "<br>".join(escape(line) for line in lines if line)
