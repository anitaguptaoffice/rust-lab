"""Rebuild the editorial comparison from the checked-in data."""
import csv
from pathlib import Path

ROOT = Path(__file__).parent


def read(name):
    with (ROOT / name).open() as f:
        return {row["name"]: row for row in csv.DictReader(f)}


pool, search = read("pool.csv"), read("search.csv")
rows = []
for line in (ROOT / "assessment.tsv").read_text().splitlines():
    name, ratings, decision, note, link = line.split("\t")
    assert name in search and len(ratings) == 4
    count = int(pool[name]["requests"])
    reach = 1 + sum(count >= t for t in [30000, 60000, 120000, 250000])
    scores = [reach, *map(int, ratings)]
    assert all(1 <= v <= 5 for v in scores)
    score = sum(a*b for a, b in zip(scores, [5, 4, 5, 4, 2], strict=True))
    rows.append((score, name, count, scores, decision, note, link))
assert len({r[1] for r in rows}) == len(rows) == 30
lines = ["# R003 · 30 workflows to compare", "",
         "Research priority only. See [method and exclusions](README.md). Ratings are reach / frequency / gap / Rust benefit / feasibility.", "",
         "| Rank | Tool | Requests | Ratings | Score | Route | Experiment or reason to wait |",
         "|---:|---|---:|---|---:|---|---|"]
for i, (score, name, count, scores, route, note, link) in enumerate(
        sorted(rows, key=lambda x: (-x[0], -x[2])), 1):
    ratings = "/".join(map(str, scores))
    lines.append(f"| {i} | [{name}]({pool[name]['homepage']}) | {count:,} | {ratings} | {score} | {route} | {note} [Lead]({link}) |")
(ROOT / "ranking.md").write_text("\n".join(lines) + "\n")
