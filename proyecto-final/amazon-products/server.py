"""MCP server (Streamable HTTP) to search, analyze and compare Amazon products."""

import logging
from dataclasses import dataclass
from typing import Annotated, TypedDict

import torch
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from pydantic import Field
from sentence_transformers import SentenceTransformer

from support.analysis import (
    RatingSummary,
    mean_difference,
    rank_products,
    rating_summary,
)
from support.data import (
    DEFAULT_DATA_DIR,
    ProductRecord,
    load,
    ratings_by_product,
    review_corpus,
)
from support.encoder import build_product_vectors, encode_query, load_model
from support.settings import load_settings

HOST = "127.0.0.1"
PORT = 8000
MAX_TOP_K = 20

logger = logging.getLogger(__name__)
mcp = MCPServer("Amazon reviews")


class SearchHit(TypedDict):
    product_id: str
    title: str
    similarity: float
    review_count: int


class ProductAnalysis(RatingSummary):
    product_id: str
    title: str | None


class ComparedProduct(ProductAnalysis):
    mean_difference_from_first: float | None


class Comparison(TypedDict):
    reference_product_id: str
    products: list[ComparedProduct]


@dataclass
class AppState:
    """Everything prepared once at startup and reused by every call."""

    model: SentenceTransformer
    product_ids: list[str]
    matrix: torch.Tensor
    products: dict[str, ProductRecord]
    ratings: dict[str, list[float]]


_state: AppState | None = None


def prepare() -> AppState:
    """Read the data and build the (n_products, 384) product matrix."""
    settings = load_settings()
    records, products = load(DEFAULT_DATA_DIR)
    model = load_model(settings)
    product_ids, matrix = build_product_vectors(
        model, settings, products, review_corpus(records)
    )
    logger.info("Prepared %d products and %d reviews", len(product_ids), len(records))
    return AppState(
        model=model,
        product_ids=product_ids,
        matrix=matrix,
        products=products,
        ratings=ratings_by_product(records),
    )


def get_state() -> AppState:
    global _state
    if _state is None:
        _state = prepare()
    return _state


def _clean_id(product_id: str) -> str:
    cleaned = product_id.strip()
    if not cleaned:
        raise ToolError("product_id must not be empty")
    return cleaned


def _analyze(state: AppState, product_id: str) -> ProductAnalysis:
    summary = rating_summary(state.ratings.get(product_id, []))
    product = state.products.get(product_id)
    return {
        **summary,
        "product_id": product_id,
        "title": product["title"] if product else None,
    }


@mcp.tool()
def search_products(
    query: str, top_k: Annotated[int, Field(strict=True)] = 5
) -> list[SearchHit]:
    """Find the products closest to a query (cosine similarity, catalog + reviews)."""
    if not query.strip():
        raise ToolError("query must not be empty")
    if not 1 <= top_k <= MAX_TOP_K:
        raise ToolError(f"top_k must be an integer between 1 and {MAX_TOP_K}")
    state = get_state()
    query_vector = encode_query(state.model, query.strip())
    hits: list[SearchHit] = []
    for row, score in rank_products(state.matrix, query_vector, top_k):
        product_id = state.product_ids[row]
        hits.append(
            {
                "product_id": product_id,
                "title": state.products[product_id]["title"],
                "similarity": score,
                "review_count": len(state.ratings.get(product_id, [])),
            }
        )
    return hits


@mcp.tool()
def analyze_product(product_id: str) -> ProductAnalysis:
    """Summarize the selected star ratings of one product."""
    return _analyze(get_state(), _clean_id(product_id))


@mcp.tool()
def compare_products(product_ids: list[str]) -> Comparison:
    """Compare two or more different products; differences are against the first."""
    cleaned = [_clean_id(product_id) for product_id in product_ids]
    if len(cleaned) < 2:
        raise ToolError("Provide at least two product IDs")
    if len(set(cleaned)) != len(cleaned):
        raise ToolError("Product IDs must be different")
    state = get_state()
    analyses = [_analyze(state, product_id) for product_id in cleaned]
    first_mean = analyses[0]["mean"]
    products: list[ComparedProduct] = [
        {
            **analysis,
            "mean_difference_from_first": mean_difference(
                analysis["mean"], first_mean
            ),
        }
        for analysis in analyses
    ]
    return {"reference_product_id": cleaned[0], "products": products}


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
    get_state()
    mcp.run(transport="streamable-http", host=HOST, port=PORT)
