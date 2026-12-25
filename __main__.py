"""Command-line entry point: python -m integration_demo"""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

from integration_demo.client import ProductApiClient
from integration_demo.sync import fetch_all_products, save_products


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Fetch paginated product data from a public REST API and save JSON."
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/products.json"),
        help="Destination JSON file (default: data/products.json)",
    )
    parser.add_argument(
        "--page-size",
        type=int,
        default=30,
        help="Number of records requested per page (default: 30)",
    )
    return parser.parse_args()


def main() -> int:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s - %(message)s",
    )
    args = parse_args()

    try:
        client = ProductApiClient()
        products = fetch_all_products(client, page_size=args.page_size)
        save_products(products, args.output)
    except (ValueError, RuntimeError) as exc:
        logging.getLogger(__name__).error("Sync failed: %s", exc)
        return 1

    logging.getLogger(__name__).info("Sync completed successfully: %s records", len(products))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
