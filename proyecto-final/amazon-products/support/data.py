"""Read the provided datasets and prepare texts, IDs and ratings."""

import gzip
import json
from collections.abc import Iterator
from pathlib import Path
from typing import Any, TypedDict

DEFAULT_DATA_DIR = Path(__file__).resolve().parents[1] / "datasets"


class ReviewRecord(TypedDict):
    review_id: str
    product_id: str
    text: str
    rating: float


class ProductRecord(TypedDict):
    product_id: str
    title: str
    features: list[str]
    description: list[str]
    categories: list[str]
    family: str


class ReviewCorpus(TypedDict):
    """Reviews with text; position i is the same review in all three lists."""

    texts: list[str]
    review_ids: list[str]
    review_product_ids: list[str]


def rows(path: Path) -> Iterator[tuple[int, dict[str, Any]]]:
    """Yield (line number, JSON object) for each line of a gzipped JSONL file."""
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        for line_number, text in enumerate(stream, start=1):
            if text.strip():
                yield line_number, json.loads(text)


def _string_list(value: Any, what: str, line_number: int) -> list[str]:
    items = value or []
    if not isinstance(items, list) or any(not isinstance(item, str) for item in items):
        raise ValueError(f"Invalid {what} at line {line_number}")
    return items


def load_products(directory: Path) -> dict[str, ProductRecord]:
    """Read the catalog; the order of the dictionary is the file order."""
    products: dict[str, ProductRecord] = {}
    for line_number, product in rows(directory / "products.jsonl.gz"):
        product_id = product.get("parent_asin")
        title = product.get("title") or ""
        if not isinstance(product_id, str) or not product_id.strip():
            raise ValueError(f"Invalid product ID at line {line_number}")
        if not isinstance(title, str):
            raise ValueError(f"Invalid product title at line {line_number}")
        if product_id in products:
            raise ValueError(f"Duplicate product ID at line {line_number}")
        family = product.get("family")
        if not isinstance(family, str) or not family:
            raise ValueError(f"Invalid family at line {line_number}")
        products[product_id] = {
            "product_id": product_id,
            "title": title,
            "features": _string_list(product.get("features"), "features", line_number),
            "description": _string_list(
                product.get("description"), "description", line_number
            ),
            "categories": _string_list(
                product.get("categories"), "categories", line_number
            ),
            "family": family,
        }
    return products


def load_reviews(directory: Path) -> list[ReviewRecord]:
    """Read the reviews and build a stable review ID from the original line."""
    records: list[ReviewRecord] = []
    for line_number, review in rows(directory / "reviews.jsonl.gz"):
        product_id = review.get("parent_asin")
        rating = review.get("rating")
        text = review.get("text") or ""
        if not isinstance(product_id, str) or not product_id.strip():
            raise ValueError(f"Invalid product ID at review line {line_number}")
        if isinstance(rating, bool) or not isinstance(rating, (int, float)):
            raise ValueError(f"Invalid rating at review line {line_number}")
        if rating not in (1, 2, 3, 4, 5) or not isinstance(text, str):
            raise ValueError(f"Invalid review at line {line_number}")
        source_line = review.get("source_line")
        if (
            isinstance(source_line, bool)
            or not isinstance(source_line, int)
            or source_line < 1
        ):
            raise ValueError(f"Invalid original line at review line {line_number}")
        records.append(
            {
                "review_id": f"Electronics:{source_line}",
                "product_id": product_id,
                "text": text,
                "rating": float(rating),
            }
        )
    return records


def load(directory: Path) -> tuple[list[ReviewRecord], dict[str, ProductRecord]]:
    """Load both files and check that every review belongs to a catalog product."""
    products = load_products(directory)
    records = load_reviews(directory)
    unknown = {r["product_id"] for r in records} - products.keys()
    if unknown:
        raise ValueError(f"Reviews of products missing from the catalog: {len(unknown)}")
    return records, products


def catalog_text(product: ProductRecord) -> str:
    """Title + features + description; an empty list contributes an empty string."""
    return (
        product["title"].strip()
        + " "
        + " ".join(product["features"])
        + " "
        + " ".join(product["description"])
    ).strip()


def review_corpus(records: list[ReviewRecord]) -> ReviewCorpus:
    """Keep the reviews with text, in file order, with their IDs side by side."""
    texts: list[str] = []
    review_ids: list[str] = []
    review_product_ids: list[str] = []
    for record in records:
        text = record["text"].strip()
        if text:
            texts.append(text)
            review_ids.append(record["review_id"])
            review_product_ids.append(record["product_id"])
    return {
        "texts": texts,
        "review_ids": review_ids,
        "review_product_ids": review_product_ids,
    }


def ratings_by_product(records: list[ReviewRecord]) -> dict[str, list[float]]:
    """Group the star ratings of the selected reviews by product ID."""
    grouped: dict[str, list[float]] = {}
    for record in records:
        grouped.setdefault(record["product_id"], []).append(record["rating"])
    return grouped
