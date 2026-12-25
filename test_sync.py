"""Unit tests for pagination and JSON export; no internet access required."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from integration_demo.sync import fetch_all_products, save_products


class FetchAllProductsTests(unittest.TestCase):
    def test_fetches_multiple_pages_until_total_is_reached(self) -> None:
        client = Mock()
        client.fetch_products_page.side_effect = [
            {"products": [{"id": 1}, {"id": 2}], "total": 3},
            {"products": [{"id": 3}], "total": 3},
        ]

        result = fetch_all_products(client, page_size=2)

        self.assertEqual(result, [{"id": 1}, {"id": 2}, {"id": 3}])
        self.assertEqual(client.fetch_products_page.call_count, 2)
        client.fetch_products_page.assert_any_call(limit=2, skip=0)
        client.fetch_products_page.assert_any_call(limit=2, skip=2)

    def test_rejects_non_positive_page_size(self) -> None:
        with self.assertRaises(ValueError):
            fetch_all_products(Mock(), page_size=0)


class SaveProductsTests(unittest.TestCase):
    def test_writes_valid_json_and_creates_parent_directory(self) -> None:
        products = [{"id": 1, "title": "Test product"}]
        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "nested" / "products.json"
            save_products(products, output)
            self.assertEqual(json.loads(output.read_text(encoding="utf-8")), products)
            self.assertFalse(output.with_suffix(".json.tmp").exists())


if __name__ == "__main__":
    unittest.main()
