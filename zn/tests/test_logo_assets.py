from pathlib import Path
import os
import unittest

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import QApplication

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'

class LogoIntegrationTests(unittest.TestCase):
    def test_required_logo_assets_exist(self):
        for name in (
            'zn_optimizer_logo_full.webp',
            'zn_optimizer_wordmark.png',
            'zn_optimizer_icon.png',
            'zn_optimizer_mascot.png',
            'zn_optimizer.ico',
        ):
            with self.subTest(asset=name):
                self.assertTrue((ASSETS / name).is_file())
                self.assertGreater((ASSETS / name).stat().st_size, 1000)

    def test_application_loads_logo_and_window_icon(self):
        source = (ROOT / 'main.py').read_text(encoding='utf-8')
        self.assertIn('QIcon', source)
        self.assertIn("'zn_optimizer.ico'", source)
        self.assertIn("brand = QLabel(", source)
        self.assertIn("OPTIMIZER</span>", source)
        self.assertIn("add('⌂', 'Dashboard', lambda: s.go(0), 0)", source)
        self.assertIn('class WindowTitleBar(QWidget):', source)
        self.assertIn('Qt.FramelessWindowHint', source)
        self.assertIn('enable_native_resize_frame', source)
        self.assertNotIn('DwmSetWindowAttribute', source)
        self.assertNotIn('apply_dark_titlebar', source)
        self.assertIn('resource_path(', source)

    def test_logo_and_ico_are_decodable_by_qt(self):
        app = QApplication.instance() or QApplication([])
        mascot = QPixmap(str(ASSETS / 'zn_optimizer_mascot.png'))
        self.assertFalse(mascot.isNull(), 'O PNG da marca precisa ser decodificável pelo Qt')
        self.assertGreater(mascot.width(), 0)
        self.assertGreater(mascot.height(), 0)

        icon = QIcon(str(ASSETS / 'zn_optimizer.ico'))
        self.assertFalse(icon.isNull(), 'O ícone do Windows precisa ser decodificável pelo Qt')
        self.assertFalse(icon.pixmap(32, 32).isNull())

    def test_build_embeds_windows_icon(self):
        build = (ROOT / 'build.bat').read_text(encoding='utf-8')
        self.assertIn('--icon "assets\\zn_optimizer.ico"', build)
        self.assertIn('--add-data "assets;assets"', build)

if __name__ == '__main__':
    unittest.main()
