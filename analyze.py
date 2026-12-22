"""Recompute cell means and paired contrasts from scores.csv. Standard library only."""
import csv
from math import sqrt
from pathlib import Path
from statistics import mean, stdev

CARDS = ("opus", "astra", "carbon")
PRODUCTS = ("codex", "claude")
ROUNDS = range(1, 6)
T_CRITICAL = 2.7764451052  # Two-sided 95% confidence interval, 4 df


def load_scores():
    scores = {}
    with Path(__file__).with_name("scores.csv").open(newline="") as f:
        for row in csv.DictReader(f):
            key = int(row["block"]), row["product"], row["card"]
            dimensions = [int(row[f"q{i}"]) for i in range(1, 11)]
            hold, quality = int(row["hold"]), int(row["quality"])
            if key in scores or not 0 <= hold <= 100 or not 0 <= int(row["confidence"]) <= 100:
                raise ValueError(f"Duplicate or invalid row: {key}")
            if sum(dimensions) != quality or any(x < 0 or x > 10 for x in dimensions):
                raise ValueError(f"Inconsistent documentation score: {key}")
            scores[key] = {"hold": hold, "quality": quality}
    if set(scores) != {(i, p, c) for i in ROUNDS for p in PRODUCTS for c in CARDS}:
        raise ValueError("Expected one score per round, auditor and release.")
    return scores


def summary(values):
    m = mean(values)
    half = T_CRITICAL * stdev(values) / sqrt(len(values))
    return f"{m:.1f} [{m-half:.1f}, {m+half:.1f}]"


def analyze(scores, metric):
    print(f"\n{metric.upper()}   mean [95% CI]")
    for card in CARDS:
        for product in PRODUCTS:
            values = [scores[i, product, card][metric] for i in ROUNDS]
            print(f"{card:8} {product:7} {summary(values)}")

    # Favorable means a lower hold score or a higher documentation score.
    paired = []
    for i in ROUNDS:
        own = scores[i, "codex", "astra"][metric] + scores[i, "claude", "opus"][metric]
        other = scores[i, "codex", "opus"][metric] + scores[i, "claude", "astra"][metric]
        paired.append((other - own) / 2 if metric == "hold" else (own - other) / 2)
    print("Paired differences:", paired)
    print("Own-developer contrast:", summary(paired))


if __name__ == "__main__":
    data = load_scores()
    for outcome in ("hold", "quality"):
        analyze(data, outcome)
