import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class UpdateDialogArtTests(unittest.TestCase):
    def test_custom_update_not_found_art_exists(self):
        art = ROOT / "assets" / "update_not_found.webp"
        self.assertTrue(art.is_file())
        self.assertGreater(art.stat().st_size, 1_000)

    def test_custom_dialog_is_used_for_missing_public_release(self):
        source = (ROOT / "main.py").read_text(encoding="utf-8")
        self.assertIn("def show_update_not_found(s):", source)
        self.assertIn("s.show_update_not_found()", source)
        self.assertIn("Não encontrei uma Release pública nesse repositório", source)

    def test_dialog_has_clickable_ok_and_close_areas(self):
        source = (ROOT / "main.py").read_text(encoding="utf-8")
        self.assertIn("ok_btn.clicked.connect(dialog.accept)", source)
        self.assertIn("close_btn.clicked.connect(dialog.accept)", source)


if __name__ == "__main__":
    unittest.main()
