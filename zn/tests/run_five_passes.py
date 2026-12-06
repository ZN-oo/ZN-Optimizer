"""Repetitive, offline smoke tests for ZN Optimizer. Run: py tests\\run_five_passes.py"""
from __future__ import annotations
import compileall
import ctypes
import importlib
import os
import shutil
import sys
import tempfile
import types
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

# PySide6 is a runtime dependency. Use a tiny image stub only when testing on
# machines without the GUI package; Windows API behavior is separately mocked.
try:
    from PySide6.QtGui import QImage  # noqa: F401
except Exception:
    pyside = types.ModuleType('PySide6')
    qtgui = types.ModuleType('PySide6.QtGui')
    class QImage:
        def __init__(self, path=''):
            self.path = str(path)
        def isNull(self):
            return not os.path.isfile(self.path)
        def save(self, dest, fmt=None, quality=None):
            if self.isNull():
                return False
            shutil.copyfile(self.path, dest)
            return True
    qtgui.QImage = QImage
    pyside.QtGui = qtgui
    sys.modules['PySide6'] = pyside
    sys.modules['PySide6.QtGui'] = qtgui

from core import common, hardware, cleaner, optimizer


def check(ok, message):
    if not ok:
        raise AssertionError(message)


def test_syntax_and_archive_sources():
    check(compileall.compile_dir(str(ROOT), quiet=1), 'Falha de sintaxe Python')
    src = (ROOT / 'main.py').read_text(encoding='utf-8')
    check("root.set_bg(_st.get('app_bg')" in src, 'Fundo do app não carrega ao iniciar')
    check("st['app_bg'] = dest" in src, 'Fundo do app não é salvo')
    check("QWidget#mainArea" in src and "QScrollArea::viewport" in src, 'Conteúdo ainda pode cobrir o fundo')
    check('WA_TranslucentBackground' in src, 'Transparência de páginas não configurada')


def test_hardware_detection(temp_app):
    common.APP = temp_app
    h = hardware.detect()
    required = ('cpu', 'cores', 'threads', 'ram_gb', 'gpus', 'vram_gb', 'disks', 'tier')
    check(all(k in h for k in required), 'Detecção de hardware retornou campos faltando')
    check(h['tier'] in ('low', 'mid', 'high'), 'Tier de hardware inválido')
    check(hardware.saved() is not None, 'Perfil de hardware não foi salvo')


def test_game_profiles():
    games = optimizer.library()
    names = {g['name'] for g in games}
    check('FiveM' in names, 'Perfil FiveM ausente')
    check('Free Fire (emulador)' in names, 'Perfil Free Fire ausente')
    check('Valorant' in names, 'Perfil Valorant ausente')
    hw = {'cpu': 'CPU de teste', 'cores': 6, 'threads': 12, 'ram_gb': 16,
          'gpus': ['GPU de teste'], 'vram_gb': 4, 'disks': [{'name': 'SSD teste', 'type': 'SSD'}], 'tier': 'mid'}
    for target in ('FiveM', 'Free Fire (emulador)', 'Valorant'):
        game = next(g for g in games if g['name'] == target)
        plan = optimizer.plan(hw, game, 'equilibrado')
        check(plan.get('settings'), f'Perfil {target} sem recomendações')
        check('bottlenecks' in plan and 'actions' in plan, f'Plano {target} incompleto')


def test_optimizer_apply_restore(temp_app):
    common.APP = temp_app
    os.makedirs(os.path.join(temp_app, 'backups'), exist_ok=True)
    os.makedirs(os.path.join(temp_app, 'games'), exist_ok=True)
    games = optimizer.library()
    game = next(g for g in games if g['name'] == 'FiveM')
    result = optimizer.apply(game, ['priority'])
    check(any('Prioridade acima do normal' in line for line in result), 'Ação de prioridade não retornou status')
    state = common.load('state.json', {})
    check(bool(state.get('active')), 'Backup da otimização não foi marcado como ativo')
    restored = optimizer.restore()
    check('restaurados' in restored.lower(), 'Função desfazer não confirmou restauração')
    check(common.load('state.json', {}).get('active') is None, 'Estado ativo não foi limpo após desfazer')


def test_system_metrics():
    import psutil
    vm = psutil.virtual_memory()
    check(vm.total > 0 and 0 <= vm.percent <= 100, 'Leitura de memória inválida')
    check(psutil.cpu_count() is not None, 'Contagem de CPU indisponível')
    check(psutil.disk_usage(str(ROOT)).total > 0, 'Leitura do disco indisponível')


def test_cleaner_safety(temp_app):
    common.APP = temp_app
    base = Path(temp_app) / 'safe-target'
    base.mkdir(parents=True)
    inside = base / 'old.tmp'
    inside.write_text('temporary data', encoding='utf-8')
    outside = Path(temp_app) / 'keep.txt'
    outside.write_text('must remain', encoding='utf-8')
    with patch.object(cleaner, 'targets', return_value=[('Teste', str(base), '')]):
        found = cleaner.scan()
        check(any(Path(item[1]) == inside for item in found), 'Scanner não encontrou arquivo de teste')
        freed, fails = cleaner.delete([str(inside), str(outside), str(base)])
    check(freed > 0 and fails == 0, 'Limpeza não retornou resultado esperado')
    check(not inside.exists(), 'Arquivo temporário não foi removido')
    check(outside.exists(), 'Limpeza removeu arquivo fora da pasta permitida')
    check(base.exists(), 'Limpeza removeu a pasta alvo em si')



def test_app_wallpaper_state(temp_app):
    common.APP = temp_app
    os.makedirs(os.path.join(temp_app, 'backups'), exist_ok=True)
    os.makedirs(os.path.join(temp_app, 'games'), exist_ok=True)
    bg_dir = Path(temp_app) / 'wallpapers'
    bg_dir.mkdir(parents=True, exist_ok=True)
    image = bg_dir / 'appbg.jpg'
    image.write_bytes(b'image placeholder for persistence test')
    common.save('state.json', {'app_bg': str(image), 'bg_dim': 42})
    loaded = common.load('state.json', {})
    check(loaded.get('app_bg') == str(image), 'Caminho do fundo do aplicativo não persistiu')
    check(loaded.get('bg_dim') == 42, 'Nível de escurecimento não persistiu')
    check(image.is_file(), 'Arquivo de fundo não foi preservado')


def test_wallpaper_apply_restore(temp_app):
    """Mock Win32 and registry to test Windows wallpaper selection/restore flow."""
    common.APP = temp_app
    wp = importlib.import_module('core.wallpaper')
    class FakeImage:
        def __init__(self, path=''): self.path = str(path)
        def isNull(self): return not os.path.isfile(self.path)
        def save(self, dest, fmt=None, quality=None):
            if self.isNull(): return False
            shutil.copyfile(self.path, dest); return True
    wp.QImage = FakeImage
    wp.APP = temp_app
    src = Path(temp_app) / 'source.jpg'
    original = Path(temp_app) / 'original.jpg'
    src.write_bytes(b'new fake image')
    original.write_bytes(b'old fake image')
    registry = {'WallpaperStyle': '10', 'TileWallpaper': '0'}
    current_path = {'value': str(original)}

    class FakeKey:
        def __enter__(self): return self
        def __exit__(self, *args): return False
    fake_reg = types.ModuleType('winreg')
    fake_reg.HKEY_CURRENT_USER = 1
    fake_reg.KEY_READ = 1
    fake_reg.KEY_SET_VALUE = 2
    fake_reg.REG_SZ = 1
    fake_reg.OpenKey = lambda *a, **k: FakeKey()
    def set_value(_key, name, _reserved, _kind, value): registry[name] = str(value)
    def query_value(_key, name): return registry[name], fake_reg.REG_SZ
    fake_reg.SetValueEx = set_value
    fake_reg.QueryValueEx = query_value

    class FakeFunction:
        argtypes = None
        restype = None
        def __call__(self, action, size, ptr, flags):
            if action == wp.SPI_GETDESKWALLPAPER:
                data = (current_path['value'] + '\0').encode('utf-16-le')
                ctypes.memmove(ptr, data, len(data))
                return 1
            if action == wp.SPI_SETDESKWALLPAPER:
                path = ctypes.wstring_at(ptr)
                if not os.path.isfile(path):
                    return 0
                current_path['value'] = path
                return 1
            return 0
    fake_user32 = types.SimpleNamespace(SystemParametersInfoW=FakeFunction())

    with patch.object(wp.os, 'name', 'nt'), patch.dict(sys.modules, {'winreg': fake_reg}), \
         patch.object(wp, 'current', lambda: str(original)), \
         patch.object(ctypes, 'WinDLL', lambda *a, **k: fake_user32, create=True):
        new_path = wp.apply(str(src), 'Preencher')
        check(os.path.isfile(new_path), 'Cópia do novo papel de parede não foi criada')
        check(current_path['value'] == new_path, 'Windows API mock não recebeu a nova imagem')
        check(registry['WallpaperStyle'] == '10', 'Estilo de papel de parede não aplicado')
        message = wp.restore()
        check('restaurado' in message.lower(), 'Restauração não confirmou sucesso: ' + message)
        check(current_path['value'] == str(original), 'Papel de parede original não foi restaurado')
        check('wp_orig' not in common.load('state.json', {}), 'Estado de restauração não foi limpo')


def test_wallpaper_styles_and_invalid_input():
    wp = importlib.import_module('core.wallpaper')
    check(set(wp.STYLES) >= {'Preencher', 'Ajustar', 'Esticar', 'Centralizar'}, 'Estilos de fundo incompletos')
    try:
        wp.apply('/arquivo/inexistente.png', 'Preencher')
    except (FileNotFoundError, OSError):
        pass
    else:
        raise AssertionError('Imagem inexistente deveria ser rejeitada')


def main():
    tests = [
        ('sintaxe + transparência + persistência do fundo', test_syntax_and_archive_sources),
        ('hardware', None),
        ('perfis de jogos', test_game_profiles),
        ('persistência do papel de parede do aplicativo', None),
        ('aplicar e desfazer otimização', None),
        ('métricas do sistema', test_system_metrics),
        ('segurança da limpeza', None),
        ('papel de parede Windows: aplicar/restaurar', None),
        ('estilos e validação de imagem', test_wallpaper_styles_and_invalid_input),
    ]
    passes = 5
    total = 0
    for round_no in range(1, passes + 1):
        with tempfile.TemporaryDirectory(prefix='zn_test_') as temp_app:
            for name, fn in tests:
                if name == 'hardware': fn_call = lambda: test_hardware_detection(temp_app)
                elif name == 'persistência do papel de parede do aplicativo': fn_call = lambda: test_app_wallpaper_state(temp_app)
                elif name == 'aplicar e desfazer otimização': fn_call = lambda: test_optimizer_apply_restore(temp_app)
                elif name == 'segurança da limpeza': fn_call = lambda: test_cleaner_safety(temp_app)
                elif name == 'papel de parede Windows: aplicar/restaurar': fn_call = lambda: test_wallpaper_apply_restore(temp_app)
                else: fn_call = fn
                fn_call()
                total += 1
        print(f'PASSAGEM {round_no}/{passes}: {len(tests)}/{len(tests)} testes aprovados')
    print(f'RESULTADO: {total}/{passes * len(tests)} verificações aprovadas.')

if __name__ == '__main__':
    main()
