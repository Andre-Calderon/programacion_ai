"""Rank products by similarity and summarize star ratings."""

from collections.abc import Sequence
from typing import TypedDict

import numpy as np
import torch

STARS = (1, 2, 3, 4, 5)


class RatingSummary(TypedDict):
    review_count: int
    counts: dict[str, int]
    proportions: dict[str, float]
    mean: float | None
    median: float | None


def rank_products(
    matrix: torch.Tensor, query_vector: torch.Tensor, top_k: int
) -> list[tuple[int, float]]:
    """Return (row, cosine similarity) for the best rows, highest first.

    Both inputs are normalized, so the dot product is the cosine similarity:
    (n, 384) @ (384,) -> (n,).
    """
    scores = matrix @ query_vector
    best_scores, best_rows = torch.topk(scores, k=min(top_k, scores.shape[0]))
    return [
        (int(row), float(score))
        for row, score in zip(best_rows.tolist(), best_scores.tolist(), strict=True)
    ]


def rating_summary(ratings: Sequence[float]) -> RatingSummary:
    """Count each star level and describe the mean and median of the ratings."""
    values = np.asarray(ratings, dtype=np.float64)
    total = int(values.size)
    star_counts = np.bincount(values.astype(np.int64), minlength=len(STARS) + 1)
    counts = {str(star): int(star_counts[star]) for star in STARS}
    proportions = {
        str(star): (counts[str(star)] / total if total else 0.0) for star in STARS
    }
    return {
        "review_count": total,
        "counts": counts,
        "proportions": proportions,
        "mean": float(values.mean()) if total else None,
        "median": float(np.median(values)) if total else None,
    }


def mean_difference(mean: float | None, reference: float | None) -> float | None:
    """Difference between two means; null when either mean is missing."""
    if mean is None or reference is None:
        return None
    return mean - reference
