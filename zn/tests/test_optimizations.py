import os
import sys
import unittest
from urllib.parse import urlparse

ROOT = os.path.dirname(os.path.dirname(__file__))
sys.path.insert(0, ROOT)

from core import optimizations


class VerifiedOptimizationsTests(unittest.TestCase):
    def test_general_catalog_exists_for_any_pc(self):
        items = optimizations.get_recommendations(
            {"gpus": [], "cpu": "Generic CPU"}, windows11=False
        )
        ids = {item["id"] for item in items}
        self.assertIn("game_mode", ids)
        self.assertIn("startup_apps", ids)
        self.assertIn("power_mode", ids)
        self.assertIn("storage_sense", ids)
        self.assertIn("refresh_rate", ids)
        self.assertIn("fps_cap", ids)
        self.assertNotIn("windowed_optimizations", ids)

    def test_windows_11_only_recommendation_is_gated(self):
        win10 = optimizations.get_recommendations({"gpus": []}, windows11=False)
        win11 = optimizations.get_recommendations({"gpus": []}, windows11=True)
        self.assertNotIn("windowed_optimizations", {x["id"] for x in win10})
        self.assertIn("windowed_optimizations", {x["id"] for x in win11})

    def test_high_performance_gpu_preference_only_for_hybrid_systems(self):
        single = optimizations.get_recommendations(
            {"gpus": ["NVIDIA GeForce RTX 4060"]}, windows11=True
        )
        hybrid = optimizations.get_recommendations(
            {"gpus": ["Intel UHD Graphics", "NVIDIA GeForce RTX 4060"]}, windows11=True
        )
        self.assertNotIn("gpu_per_app", {x["id"] for x in single})
        self.assertIn("gpu_per_app", {x["id"] for x in hybrid})

    def test_nvidia_items_only_appear_for_nvidia_hardware(self):
        nvidia = optimizations.get_recommendations(
            {"gpus": ["NVIDIA GeForce RTX 4060"]}, windows11=True
        )
        amd = optimizations.get_recommendations(
            {"gpus": ["AMD Radeon RX 7600"]}, windows11=True
        )
        nvidia_ids = {x["id"] for x in nvidia}
        amd_ids = {x["id"] for x in amd}
        self.assertIn("nvidia_reflex", nvidia_ids)
        self.assertIn("nvidia_driver_low_latency", nvidia_ids)
        self.assertIn("nvidia_shader_cache", nvidia_ids)
        self.assertNotIn("nvidia_reflex", amd_ids)
        self.assertNotIn("nvidia_shader_cache", amd_ids)

    def test_amd_items_only_appear_for_amd_hardware(self):
        amd = optimizations.get_recommendations(
            {"gpus": ["AMD Radeon RX 7600"]}, windows11=False
        )
        nvidia = optimizations.get_recommendations(
            {"gpus": ["NVIDIA GeForce RTX 4060"]}, windows11=False
        )
        amd_ids = {x["id"] for x in amd}
        nvidia_ids = {x["id"] for x in nvidia}
        self.assertTrue({"amd_anti_lag", "amd_boost", "amd_chill"}.issubset(amd_ids))
        self.assertFalse(any(x.startswith("amd_") for x in nvidia_ids))

    def test_each_item_has_effect_tradeoff_and_official_source(self):
        for vendor in (
            [],
            ["NVIDIA GeForce RTX 4060"],
            ["AMD Radeon RX 7600"],
            ["Intel Arc A770"],
        ):
            items = optimizations.get_recommendations({"gpus": vendor}, windows11=True)
            self.assertTrue(items)
            for item in items:
                self.assertTrue(item["title"])
                self.assertTrue(item["effect"])
                self.assertTrue(item["tradeoff"])
                self.assertTrue(item["validation"])
                self.assertTrue(item["source_label"])
                parsed = urlparse(item["source_url"])
                self.assertEqual(parsed.scheme, "https")
                self.assertTrue(parsed.netloc)
                for link in item.get("source_links", []):
                    source_url = urlparse(link["url"])
                    self.assertEqual(source_url.scheme, "https")
                    self.assertTrue(source_url.netloc)
                self.assertIn(item["level"], ("DOCUMENTADO", "CONDICIONAL"))

    def test_community_references_are_labelled_as_non_proof(self):
        sources = optimizations.get_community_sources()
        self.assertTrue(any(x["platform"] == "YouTube" for x in sources))
        self.assertTrue(any(x["platform"] == "Reddit" for x in sources))
        self.assertTrue(all(x["title"] and x["note"] and x["url"].startswith("https://") for x in sources))

    def test_risky_or_universal_tweaks_are_excluded(self):
        excluded = optimizations.get_excluded_tweaks()
        titles = " ".join(x["title"].lower() for x in excluded)
        self.assertIn("debloat", titles)
        self.assertIn("hpet", titles)
        self.assertIn("hags", titles)
        self.assertIn("defender", titles)
        self.assertTrue(all(x["reason"] for x in excluded))

    def test_catalog_is_descriptive_and_does_not_apply_settings(self):
        source = open(os.path.join(ROOT, "core", "optimizations.py"), encoding="utf-8").read()
        self.assertNotIn("subprocess.run(", source)
        self.assertNotIn("winreg.SetValue", source)
        self.assertNotIn("os.system(", source)


if __name__ == "__main__":
    unittest.main(verbosity=2)
