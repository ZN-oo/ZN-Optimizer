import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(__file__))
sys.path.insert(0, ROOT)
from core.performance import diagnose


class PerformanceDiagnosisTests(unittest.TestCase):
    def test_gpu_limited_guidance(self):
        result = diagnose({"cpu_percent": 45, "ram_percent": 50,
                           "ram_available_gb": 8,
                           "gpu": {"util": 99, "temp": 70, "mem_used": 4000, "mem_total": 8000}})
        self.assertTrue(any("GPU perto do limite" in item for item in result))

    def test_cpu_limited_guidance(self):
        result = diagnose({"cpu_percent": 95, "ram_percent": 50,
                           "ram_available_gb": 8, "gpu": {"util": 40, "temp": 70}})
        self.assertTrue(any("limite de CPU" in item for item in result))

    def test_ram_guidance(self):
        result = diagnose({"cpu_percent": 30, "ram_percent": 93,
                           "ram_available_gb": 1.2, "gpu": None})
        self.assertTrue(any("Pouca RAM disponível" in item for item in result))

    def test_gpu_temperature_guidance(self):
        result = diagnose({"cpu_percent": 30, "ram_percent": 50,
                           "ram_available_gb": 8, "gpu": {"util": 40, "temp": 89}})
        self.assertTrue(any("Temperatura da GPU elevada" in item for item in result))

    def test_missing_gpu_data_is_not_treated_as_failure(self):
        result = diagnose({"cpu_percent": 20, "ram_percent": 40,
                           "ram_available_gb": 8, "gpu": None})
        self.assertTrue(any("Telemetria dedicada da GPU não disponível" in item for item in result))

    def test_malformed_values_do_not_crash(self):
        result = diagnose({"cpu_percent": "n/a", "ram_percent": None,
                           "ram_available_gb": "?", "gpu": {"util": "N/A"}})
        self.assertTrue(result)


    def test_profile_does_not_offer_automatic_game_cache_deletion(self):
        from core import optimizer
        hw = {"cpu": "CPU", "cores": 6, "threads": 12, "ram_gb": 16,
              "gpus": ["GPU"], "vram_gb": 4,
              "disks": [{"name": "SSD", "type": "SSD"}], "tier": "mid"}
        games = optimizer.library()
        game = next(g for g in games if g["name"] == "FiveM")
        profile = optimizer.plan(hw, game, "desempenho")
        self.assertNotIn("cache", profile["actions"])

    def test_fps_lab_exposes_verified_optimization_catalog(self):
        with open(os.path.join(ROOT, "main.py"), encoding="utf-8") as f:
            source = f.read()
        self.assertIn("OTIMIZAÇÕES PESQUISADAS E VERIFICADAS", source)
        self.assertIn("def refresh_verified_optimizations(s):", source)
        self.assertIn("PESQUISA NA COMUNIDADE", source)
        self.assertIn("AJUSTES POPULARES QUE O ZN NÃO APLICA", source)
        self.assertIn("optimizations.get_recommendations", source)
        self.assertIn("optimizations.get_excluded_tweaks", source)
        self.assertIn("optimizations.get_community_sources", source)
        self.assertIn("refresh_verified_optimizations", source)
        self.assertIn("source_links", source)

    def test_app_exposes_fps_lab(self):
        with open(os.path.join(ROOT, "main.py"), encoding="utf-8") as f:
            source = f.read()
        self.assertIn("def p_perf(s):", source)
        self.assertIn("Hardware Monitor", source)
        self.assertIn("ZN FPS LAB", source)
        self.assertIn("def compare_fps(s):", source)
        self.assertIn("def analyze_perf(s):", source)


if __name__ == "__main__":
    unittest.main(verbosity=2)
