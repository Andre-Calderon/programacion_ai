"""Load the embedding model and build one vector per product."""

import torch
import torch.nn.functional as F
from sentence_transformers import SentenceTransformer

from support.data import ProductRecord, ReviewCorpus, catalog_text
from support.settings import Settings


def load_model(settings: Settings) -> SentenceTransformer:
    """Load the model named in the configuration (downloaded once, then cached)."""
    return SentenceTransformer(settings.model_name, device=settings.device)


def encode_texts(
    model: SentenceTransformer, texts: list[str], batch_size: int
) -> torch.Tensor:
    """Return unit-length vectors, one row per text and in the same order."""
    return model.encode(
        texts,
        batch_size=batch_size,
        convert_to_tensor=True,
        normalize_embeddings=True,
    )


def encode_query(model: SentenceTransformer, query: str) -> torch.Tensor:
    """Encode one query with the same model and normalization as the products."""
    vectors = model.encode(
        [query], convert_to_tensor=True, normalize_embeddings=True
    )
    return vectors[0]


def build_product_vectors(
    model: SentenceTransformer,
    settings: Settings,
    products: dict[str, ProductRecord],
    corpus: ReviewCorpus,
) -> tuple[list[str], torch.Tensor]:
    """Combine catalog and reviews: 50 % of each source, then normalize.

    Row i of the returned matrix belongs to product_ids[i].
    """
    product_ids = list(products)
    catalog_vectors = encode_texts(
        model,
        [catalog_text(products[product_id]) for product_id in product_ids],
        settings.batch_size,
    )
    review_vectors = encode_texts(model, corpus["texts"], settings.batch_size)

    positions_by_product: dict[str, list[int]] = {}
    for position, product_id in enumerate(corpus["review_product_ids"]):
        positions_by_product.setdefault(product_id, []).append(position)

    vectors: list[torch.Tensor] = []
    for row, product_id in enumerate(product_ids):
        catalog_vector = catalog_vectors[row]
        positions = positions_by_product.get(product_id)
        if not positions:
            # No review text: the catalog is the only source for this product.
            vectors.append(F.normalize(catalog_vector, dim=0))
            continue
        review_average = review_vectors[positions].mean(dim=0)
        review_summary = F.normalize(review_average, dim=0)
        combined = 0.5 * catalog_vector + 0.5 * review_summary
        vectors.append(F.normalize(combined, dim=0))
    return product_ids, torch.stack(vectors)
