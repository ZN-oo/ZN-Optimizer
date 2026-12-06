import hashlib
import json
import os
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch

ROOT = os.path.dirname(os.path.dirname(__file__))
sys.path.insert(0, ROOT)
from core import updater


class Response:
    def __init__(self, payload, url='https://api.github.com/repos/example/zn/releases/latest'):
        self.payload = payload
        self.url = url
    def __enter__(self): return self
    def __exit__(self, *args): return False
    def read(self, size=-1): return self.payload if size < 0 else self.payload[:size]
    def geturl(self): return self.url
    def close(self): pass


class UpdaterTests(unittest.TestCase):
    def release(self, tag='v1.2.0'):
        return {
            'tag_name': tag,
            'name': 'ZN Optimizer release',
            'body': 'Correções e melhorias.',
            'html_url': 'https://github.com/example/zn/releases/tag/' + tag,
            'assets': [
                {'name': f'ZN_Optimizer_Setup_{tag.lstrip("v")}.exe', 'browser_download_url': 'https://github.com/example/zn/releases/download/x/installer.exe'},
                {'name': 'SHA256SUMS.txt', 'browser_download_url': 'https://github.com/example/zn/releases/download/x/SHA256SUMS.txt'},
            ]
        }

    def test_semver_and_validation(self):
        self.assertGreater(updater._version_tuple('v1.2.0'), updater._version_tuple('1.1.9'))
        with self.assertRaises(updater.UpdateError): updater._repo_name('https://evil.example/repo')

    def test_detects_update(self):
        data = json.dumps(self.release()).encode()
        with patch.object(updater, '_request', return_value=Response(data)):
            result = updater.check_latest('example/zn', '1.1.0')
        self.assertTrue(result['is_update'])
        self.assertTrue(result['installable'])

    def test_no_update(self):
        data = json.dumps(self.release('v1.1.0')).encode()
        with patch.object(updater, '_request', return_value=Response(data)):
            result = updater.check_latest('example/zn', '1.1.0')
        self.assertFalse(result['is_update'])

    def test_missing_checksum_disables_install(self):
        rel = self.release(); rel['assets'] = rel['assets'][:1]
        with patch.object(updater, '_request', return_value=Response(json.dumps(rel).encode())):
            result = updater.check_latest('example/zn', '1.1.0')
        self.assertFalse(result['installable'])

    def test_download_requires_https_github_asset(self):
        with self.assertRaises(updater.UpdateError):
            updater._download_bytes('https://attacker.example/installer.exe', 100)

    def test_sha256_verification(self):
        payload = b'installer test bytes'
        filename = 'ZN_Optimizer_Setup_1.3.0.exe'
        checksum = f'{hashlib.sha256(payload).hexdigest()}  {filename}\n'.encode()
        update = {'is_update': True, 'installable': True, 'installer_name': filename,
                  'installer_url': 'https://github.com/example/release/installer.exe',
                  'checksum_url': 'https://github.com/example/release/SHA256SUMS.txt'}
        with tempfile.TemporaryDirectory() as td, patch.object(updater, '_download_bytes', side_effect=[checksum, payload]):
            path = updater.download_verified_installer(update, td)
            with open(path, 'rb') as f: self.assertEqual(f.read(), payload)

    def test_bad_sha256_is_rejected(self):
        payload = b'wrong bytes'
        filename = 'ZN_Optimizer_Setup_1.3.0.exe'
        checksum = ('0' * 64 + '  ' + filename + '\n').encode()
        update = {'is_update': True, 'installable': True, 'installer_name': filename,
                  'installer_url': 'https://github.com/example/release/installer.exe',
                  'checksum_url': 'https://github.com/example/release/SHA256SUMS.txt'}
        with tempfile.TemporaryDirectory() as td, patch.object(updater, '_download_bytes', side_effect=[checksum, payload]):
            with self.assertRaises(updater.UpdateError): updater.download_verified_installer(update, td)

    def test_app_uses_new_header_brand_assets(self):
        with open(os.path.join(ROOT, 'main.py'), encoding='utf-8') as f:
            source = f.read()
        self.assertIn("assets', 'zn_optimizer_icon.png", source)
        self.assertIn("assets', 'zn_optimizer_mascot.png", source)
        self.assertIn("Welcome to ZN Optimizer", source)
        self.assertIn("OPTIMIZER</span>", source)

    def test_dashboard_uses_red_purple_home_design_and_real_quick_actions(self):
        with open(os.path.join(ROOT, 'main.py'), encoding='utf-8') as f:
            source = f.read()
        self.assertIn("class BannerArt(QWidget):", source)
        self.assertIn("assets', 'zn_optimizer_banner.png", source)
        self.assertIn("#brandHeader", source)
        self.assertIn("QFrame#topMetric", source)
        self.assertIn("QPushButton#quickTile", source)
        self.assertIn("Monitoramento ativo", source)
        self.assertIn("Limpe arquivos", source)
        self.assertIn("Mais FPS", source)
        self.assertIn("Desenvolvido por", source)
        self.assertIn("add('⌂', 'Início', lambda: s.go(0), 0)", source)

    def test_dashboard_matches_reference_layout_with_live_metrics(self):
        with open(os.path.join(ROOT, 'main.py'), encoding='utf-8') as f:
            source = f.read()
        for phrase in (
            "class Hero(QWidget):", "class Gauge(QWidget):", "class Tile(QWidget):", "class Bars(QWidget):",
            "s.dash_hero = Hero()", "s.dash_health = Gauge(", "s.dash_cpu = Tile('CPU'",
            "s.dash_gpu = Tile('GPU'", "s.dash_ram = Tile('RAM'", "s.dash_disk = Tile('Disco (C:)'",
            "s.dash_bars = Bars()", "SEUS JOGOS FAVORITOS", "OTIMIZAR MEU PC", "GAME BOOSTER",
            "PC classe", "Sensor indisponível", "ZN Optimizer v{updater.APP_VERSION}",
            "add('⌂', 'Dashboard', lambda: s.go(0), 0)",
            "add('📊', 'Hardware Monitor', lambda: s.go(7), 7)",
        ):
            self.assertIn(phrase, source)
        self.assertIn("ZN</span>", source)
        self.assertIn("s.dash_network.set('Conectado'", source)
        self.assertIn("s.dash_temp_files.set(fmt(s.tmp)", source)

    def test_application_has_new_pc_market_ai_page(self):
        with open(os.path.join(ROOT, 'main.py'), encoding='utf-8') as f:
            source = f.read()
        self.assertIn("add('◈', 'ZN PC Market AI', lambda: s.go(8), 8)", source)
        self.assertIn("s.p_market", source)
        self.assertIn("def search_market_prices(s):", source)
        self.assertIn("def send_market_question(s, question=None):", source)
        self.assertIn("market_cheapest", source)
        self.assertIn("market_highest", source)
        self.assertIn("DPAPI", source)

    def test_application_has_updates_page(self):
        with open(os.path.join(ROOT, 'main.py'), encoding='utf-8') as f:
            source = f.read()
        self.assertIn('s.pages.addWidget(page_builder())', source)
        self.assertIn("add('↻', 'Atualizações', lambda: s.go(6), 6)", source)
        self.assertIn('def check_updates(s, show_errors=True):', source)
        self.assertIn("s.update_install_btn.setEnabled(True)", source)
        self.assertIn('nav_scroll = QScrollArea()', source)
        self.assertIn("'repository': 'ZN-oo/ZN-Optimizer'", source)
        self.assertIn('QTimer.singleShot(4500, s.auto_check_updates)', source)

    def test_update_restart_resets_pyinstaller_environment(self):
        with tempfile.TemporaryDirectory(prefix="ZN update ' test ") as td:
            installer = os.path.join(td, "ZN_Optimizer_Setup_1.3.0.exe")
            app_exe = os.path.join(td, "Program Files", "ZN Optimizer.exe")
            os.makedirs(os.path.dirname(app_exe), exist_ok=True)
            with open(installer, "wb") as f:
                f.write(b"test installer")

            popen = MagicMock()
            with patch.object(updater.sys, "platform", "win32"), \
                 patch.object(updater.sys, "frozen", True, create=True), \
                 patch.object(updater.sys, "executable", app_exe, create=True), \
                 patch.object(updater.os, "getpid", return_value=4321), \
                 patch.object(updater.subprocess, "Popen", popen):
                updater.launch_installer_after_exit(installer, parent_pid=4321)

            script = os.path.join(td, "zn_apply_update.ps1")
            self.assertTrue(os.path.isfile(script))
            with open(script, encoding="utf-8-sig") as f:
                content = f.read()

            self.assertIn("$env:PYINSTALLER_RESET_ENVIRONMENT = '1'", content)
            self.assertIn("Start-Process -FilePath $installerPath", content)
            self.assertIn("-Verb RunAs -Wait -PassThru", content)
            self.assertIn("Start-Process -FilePath $appPath", content)
            self.assertIn("while (Get-Process -Id $parentPid", content)
            self.assertIn("Program Files", content)
            self.assertIn("zn_update.log", content)
            self.assertIn("FALHA:", content)
            self.assertIn("Restart-ZN", content)
            self.assertIn("MessageBox]::Show", content)
            self.assertIn("''", content)  # apóstrofo no caminho temporário escapado
            self.assertFalse(os.path.exists(os.path.join(td, "zn_apply_update.cmd")))

            args, kwargs = popen.call_args
            self.assertEqual(args[0][0], "powershell.exe")
            self.assertEqual(args[0][-2], "-File")
            self.assertEqual(os.path.normcase(os.path.realpath(args[0][-1])), os.path.normcase(os.path.realpath(script)))
            self.assertEqual(os.path.normcase(os.path.realpath(kwargs["cwd"])), os.path.normcase(os.path.realpath(td)))
            self.assertTrue(kwargs["close_fds"])


    def test_custom_titlebar_replaces_windows_native_caption(self):
        with open(os.path.join(ROOT, 'main.py'), encoding='utf-8') as f:
            source = f.read()
        self.assertIn('Qt.Window | Qt.FramelessWindowHint', source)
        self.assertIn('s.title_bar = WindowTitleBar(s)', source)
        self.assertIn('class WindowTitleBar(QWidget):', source)
        self.assertIn('def nativeEvent(s, eventType, message):', source)
        self.assertIn('def enable_native_resize_frame(s):', source)
        self.assertIn('WS_THICKFRAME = 0x00040000', source)
        self.assertIn('style = (style | WS_THICKFRAME', source)
        self.assertNotIn('def apply_dark_titlebar(s):', source)



if __name__ == '__main__': unittest.main(verbosity=2)
