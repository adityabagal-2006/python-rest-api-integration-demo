"""Paginate through the API and save a local JSON snapshot."""

from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import Any

from integration_demo.client import ProductApiClient

LOGGER = logging.getLogger(__name__)


def fetch_all_products(client: ProductApiClient, *, page_size: int = 30) -> list[dict[str, Any]]:
    """Fetch every product page until the API's reported total is reached."""
    if page_size <= 0:
        raise ValueError("page_size must be greater than zero")

    products: list[dict[str, Any]] = []
    skip = 0
    expected_total: int | None = None

    while expected_total is None or skip < expected_total:
        page = client.fetch_products_page(limit=page_size, skip=skip)
        page_products = page["products"]
        expected_total = page["total"]

        if not page_products:
            LOGGER.warning("API returned an empty page before the reported total was reached")
            break

        products.extend(page_products)
        skip += len(page_products)
        LOGGER.info("Fetched %s of %s products", len(products), expected_total)

    return products


def save_products(products: list[dict[str, Any]], output_path: Path) -> None:
    """Write JSON atomically so an interrupted run won't leave a partial file."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = output_path.with_suffix(output_path.suffix + ".tmp")

    try:
        with temporary_path.open("w", encoding="utf-8") as file:
            json.dump(products, file, ensure_ascii=False, indent=2)
            file.write("\n")
        os.replace(temporary_path, output_path)
    finally:
        if temporary_path.exists():
            temporary_path.unlink()

    LOGGER.info("Saved %s products to %s", len(products), output_path)
