import json
import os
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = os.path.dirname(os.path.dirname(__file__))
sys.path.insert(0, ROOT)
from core import pc_market


class FakeResponse:
    def __init__(self, body):
        self.body = body
    def __enter__(self): return self
    def __exit__(self, *args): return False
    def read(self, size=-1): return self.body if size < 0 else self.body[:size]


class PcMarketTests(unittest.TestCase):
    def payload(self):
        return {
            "shopping_results": [
                {
                    "title": "Placa de vídeo RTX 4060 8GB modelo X",
                    "source": "Loja Mais Barata",
                    "price": "R$ 1.999,90",
                    "extracted_price": 1999.90,
                    "product_link": "https://www.google.com/shopping/product/1",
                    "delivery": "Frete calculado na loja",
                    "rating": 4.8,
                    "reviews": 120,
                },
                {
                    "title": "Placa de vídeo RTX 4060 8GB modelo X",
                    "source": "Loja Mais Cara",
                    "price": "R$ 2.499,90",
                    "extracted_price": 2499.90,
                    "product_link": "https://www.google.com/shopping/product/2",
                    "delivery": "Entrega em 5 dias",
                },
                {
                    "title": "Oferta sem link seguro",
                    "source": "Loja inválida",
                    "extracted_price": 1000,
                    "product_link": "http://example.com/item",
                },
                {
                    "title": "Oferta sem preço",
                    "source": "Loja sem preço",
                    "product_link": "https://example.com/item",
                },
            ],
            "search_metadata": {"google_url": "https://www.google.com/search?tbm=shop&q=rtx"},
        }

    def test_normalize_results_sort_extremes_and_drop_invalid_offers(self):
        result = pc_market.normalize_results(self.payload(), "RTX 4060")
        self.assertEqual(result["count"], 2)
        self.assertEqual(result["cheapest"]["store"], "Loja Mais Barata")
        self.assertEqual(result["most_expensive"]["store"], "Loja Mais Cara")
        self.assertEqual(result["cheapest"]["price_text"], "R$ 1.999,90")
        self.assertEqual(result["results"][0]["delivery"], "Frete calculado na loja")

    def test_empty_results_do_not_invent_price(self):
        result = pc_market.normalize_results({"shopping_results": []}, "produto inexistente")
        self.assertIsNone(result["cheapest"])
        self.assertIsNone(result["most_expensive"])
        self.assertEqual(result["count"], 0)
        self.assertIn("Não encontrei", pc_market.format_price_comparison(result))

    def test_format_comparison_warns_about_coverage(self):
        result = pc_market.normalize_results(self.payload(), "RTX 4060")
        formatted = pc_market.format_price_comparison(result)
        self.assertIn("Menor preço encontrado", formatted)
        self.assertIn("Maior preço encontrado", formatted)
        self.assertIn("não uma garantia", formatted)

    def test_price_intent_detection(self):
        self.assertTrue(pc_market.is_price_query("Onde está mais barato a RTX 4060?"))
        self.assertTrue(pc_market.is_price_query("Quanto custa um Ryzen 5 5600?"))
        self.assertFalse(pc_market.is_price_query("Como funciona um processador?"))

    def test_product_query_cleanup(self):
        self.assertIn("RTX 4060", pc_market.product_query_from_question("Quanto custa uma RTX 4060 8GB?"))

    def test_store_and_load_api_key_uses_encrypted_blob(self):
        def fake_transform(payload, protect):
            return b"enc:" + payload if protect else payload.removeprefix(b"enc:")
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "api.dpapi")
            with patch.dict(os.environ, {"SERPAPI_KEY": ""}), patch.object(pc_market, "_dpapi_transform", side_effect=fake_transform):
                pc_market.store_api_key(path, "sample-secret")
                with open(path, "rb") as saved:
                    self.assertTrue(saved.read().startswith(b"enc:"))
                self.assertEqual(pc_market.load_api_key(path), "sample-secret")
                pc_market.clear_api_key(path)
                self.assertEqual(pc_market.load_api_key(path), "")

    def test_environment_key_override(self):
        with patch.dict(os.environ, {"SERPAPI_KEY": "environment-key"}):
            self.assertEqual(pc_market.load_api_key("file-that-does-not-exist"), "environment-key")

    def test_online_search_uses_brazilian_google_shopping_parameters(self):
        body = json.dumps(self.payload()).encode("utf-8")
        with patch.object(pc_market, "urlopen", return_value=FakeResponse(body)) as mocked:
            result = pc_market.search_google_shopping("RTX 4060", "not-a-real-key")
        self.assertEqual(result["count"], 2)
        request = mocked.call_args.args[0]
        from urllib.parse import parse_qs, urlsplit
        params = parse_qs(urlsplit(request.full_url).query)
        self.assertEqual(params["engine"], ["google_shopping"])
        self.assertEqual(params["gl"], ["br"])
        self.assertEqual(params["hl"], ["pt-br"])
        self.assertEqual(params["q"], ["RTX 4060"])
        self.assertNotIn("not-a-real-key", result.get("query", ""))

    def test_price_search_is_limited_to_pc_components_and_peripherals(self):
        self.assertTrue(pc_market.is_pc_product_query("RTX 4060 8GB"))
        self.assertTrue(pc_market.is_pc_product_query("memória DDR5 32GB"))
        self.assertTrue(pc_market.is_pc_product_query("monitor gamer 144Hz"))
        self.assertFalse(pc_market.is_pc_product_query("produto aleatório"))
        with self.assertRaises(pc_market.MarketError):
            pc_market.search_google_shopping("produto aleatório", "not-a-real-key")

    def test_foreign_currency_offers_are_not_mixed_with_brl(self):
        payload = {
            "shopping_results": [
                {"title": "GPU USD", "source": "Foreign", "price": "$ 299.00",
                 "extracted_price": 299, "product_link": "https://example.com/gpu"},
                {"title": "GPU BRL", "source": "Brasil", "price": "R$ 1.999,00",
                 "extracted_price": 1999, "product_link": "https://example.com/gpu-br"},
            ]
        }
        result = pc_market.normalize_results(payload, "RTX")
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["cheapest"]["store"], "Brasil")

    def test_missing_api_key_stops_before_network(self):
        with self.assertRaises(pc_market.MarketError):
            pc_market.search_google_shopping("RTX 4060", "")

    def test_assistant_prompt_understands_market_results(self):
        from core import assistant
        self.assertIn("shopping_results", assistant.SYSTEM_PROMPT)
        self.assertIn("shopping_searched_at", assistant.SYSTEM_PROMPT)


if __name__ == "__main__":
    unittest.main(verbosity=2)
