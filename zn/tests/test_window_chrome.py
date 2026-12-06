import os
import sys
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
ROOT = os.path.dirname(os.path.dirname(__file__))
sys.path.insert(0, ROOT)

from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPainter, QColor
from PySide6.QtWidgets import QApplication, QMainWindow, QPushButton
from main import QSS, WindowTitleBar, window_hit_test, HTCLIENT, HTCAPTION, HTTOPLEFT, HTBOTTOMRIGHT, HTLEFT


class WindowChromeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        cls.app.setStyleSheet(QSS)

    def test_titlebar_renders_black_pixels(self):
        window = QMainWindow()
        window.setWindowTitle("ZN Optimizer")
        titlebar = WindowTitleBar(window)
        window.setCentralWidget(titlebar)
        window.resize(640, WindowTitleBar.HEIGHT)
        window.show()
        self.app.processEvents()

        image = QImage(titlebar.size(), QImage.Format_ARGB32)
        image.fill(Qt.transparent)
        painter = QPainter(image)
        titlebar.render(painter)
        painter.end()

        # Amostra um ponto vazio no fundo, longe do ícone, texto e botões.
        self.assertEqual(image.pixelColor(8, 16).name().lower(), "#09090d")
        self.assertEqual(titlebar.height(), 32)
        self.assertEqual(titlebar.title_label.text(), "ZN Optimizer")

        self.assertIsNotNone(titlebar.findChild(QPushButton, "windowControl"))
        self.assertIsNotNone(titlebar.findChild(QPushButton, "windowControlClose"))
        window.close()

    def test_drag_resize_and_control_hit_areas(self):
        self.assertEqual(window_hit_test(250, 16, 640, 400), HTCAPTION)
        self.assertEqual(window_hit_test(620, 16, 640, 400), HTCLIENT)
        self.assertEqual(window_hit_test(2, 2, 640, 400), HTTOPLEFT)
        self.assertEqual(window_hit_test(638, 398, 640, 400), HTBOTTOMRIGHT)
        self.assertEqual(window_hit_test(2, 200, 640, 400), HTLEFT)
        self.assertEqual(window_hit_test(250, 16, 640, 400, maximized=True), HTCAPTION)

    def test_window_controls_minimize_maximize_restore_and_close(self):
        window = QMainWindow()
        titlebar = WindowTitleBar(window)
        window.setCentralWidget(titlebar)
        window.resize(640, WindowTitleBar.HEIGHT)
        window.show()
        self.app.processEvents()

        titlebar.minimize_button.click()
        self.app.processEvents()
        self.assertTrue(window.isMinimized())

        window.showNormal()
        self.app.processEvents()
        titlebar.maximize_button.click()
        self.app.processEvents()
        self.assertTrue(window.isMaximized())
        self.assertEqual(titlebar.maximize_button.text(), "❐")

        titlebar.maximize_button.click()
        self.app.processEvents()
        self.assertFalse(window.isMaximized())
        self.assertEqual(titlebar.maximize_button.text(), "□")

        titlebar.close_button.click()
        self.app.processEvents()
        self.assertFalse(window.isVisible())

    def test_maximized_window_does_not_start_resize_at_edges(self):
        self.assertEqual(window_hit_test(2, 200, 640, 400, maximized=True), HTCLIENT)
        self.assertEqual(window_hit_test(638, 398, 640, 400, maximized=True), HTCLIENT)


if __name__ == "__main__":
    unittest.main(verbosity=2)
