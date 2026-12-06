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
        filename = 'ZN_Optimizer_Setup_1.2.2.exe'
        checksum = f'{hashlib.sha256(payload).hexdigest()}  {filename}\n'.encode()
        update = {'is_update': True, 'installable': True, 'installer_name': filename,
                  'installer_url': 'https://github.com/example/release/installer.exe',
                  'checksum_url': 'https://github.com/example/release/SHA256SUMS.txt'}
        with tempfile.TemporaryDirectory() as td, patch.object(updater, '_download_bytes', side_effect=[checksum, payload]):
            path = updater.download_verified_installer(update, td)
            with open(path, 'rb') as f: self.assertEqual(f.read(), payload)

    def test_bad_sha256_is_rejected(self):
        payload = b'wrong bytes'
        filename = 'ZN_Optimizer_Setup_1.2.2.exe'
        checksum = ('0' * 64 + '  ' + filename + '\n').encode()
        update = {'is_update': True, 'installable': True, 'installer_name': filename,
                  'installer_url': 'https://github.com/example/release/installer.exe',
                  'checksum_url': 'https://github.com/example/release/SHA256SUMS.txt'}
        with tempfile.TemporaryDirectory() as td, patch.object(updater, '_download_bytes', side_effect=[checksum, payload]):
            with self.assertRaises(updater.UpdateError): updater.download_verified_installer(update, td)

    def test_application_has_updates_page(self):
        with open(os.path.join(ROOT, 'main.py'), encoding='utf-8') as f:
            source = f.read()
        self.assertIn('s.p_updates, s.p_perf): s.pages.addWidget(b())', source)
        self.assertIn("add('↻', 'Atualizações', lambda: s.go(6), 6)", source)
        self.assertIn('def check_updates(s, show_errors=True):', source)
        self.assertIn("s.update_install_btn.setEnabled(True)", source)
        self.assertIn('nav_scroll = QScrollArea()', source)
        self.assertIn("'repository': 'ZN-oo/ZN-Optimizer'", source)
        self.assertIn('QTimer.singleShot(4500, s.auto_check_updates)', source)

    def test_custom_titlebar_replaces_windows_native_caption(self):
        with open(os.path.join(ROOT, 'main.py'), encoding='utf-8') as f:
            source = f.read()
        self.assertIn('Qt.Window | Qt.FramelessWindowHint', source)
        self.assertIn('s.title_bar = WindowTitleBar(s)', source)
        self.assertIn('class WindowTitleBar(QWidget):', source)
        self.assertIn('def nativeEvent(s, eventType, message):', source)
        self.assertNotIn('def apply_dark_titlebar(s):', source)


    def test_custom_titlebar_replaces_windows_native_caption(self):
        with open(os.path.join(ROOT, 'main.py'), encoding='utf-8') as f:
            source = f.read()
        self.assertIn('Qt.Window | Qt.FramelessWindowHint', source)
        self.assertIn('s.title_bar = WindowTitleBar(s)', source)
        self.assertIn('class WindowTitleBar(QWidget):', source)
        self.assertIn('def nativeEvent(s, eventType, message):', source)
        self.assertNotIn('def apply_dark_titlebar(s):', source)

if __name__ == '__main__': unittest.main(verbosity=2)
