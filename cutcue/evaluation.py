"""Evaluate ranked candidates against accepted shot IDs."""

from collections import defaultdict


def evaluate(rows, rank, queries):
    ids = {r["id"] for r in rows}
    if len(ids) != len(rows):
        raise ValueError("Duplicate cut IDs")
    if not queries:
        raise ValueError("Expected at least one query")
    results = []
    for item in queries:
        gold = set(item["acceptable"])
        if not gold or not gold <= ids:
            raise ValueError(f"Invalid target IDs {gold}")
        found = [r["id"] for _, r in rank(item["query"])]
        position = next((i for i, k in enumerate(found, 1) if k in gold), None)
        results.append({**item, "top3": found[:3], "first_relevant": position})
    return results


def report(results):
    groups = defaultdict(list)
    for r in results:
        groups[r["language"]].append(r["first_relevant"])
        groups["all"].append(r["first_relevant"])
    for name, group in sorted(groups.items()):
        hits = sum(1 for i in group if i and i <= 3)
        mrr = sum(1 / i for i in group if i) / len(group)
        print(f"{name:10}  Hit@3 {hits}/{len(group)}   MRR {mrr:.3f}")
