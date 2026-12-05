"""Wallpaper helpers for the ZN Optimizer (Windows desktop + app background)."""
import os
import ctypes
import time
from ctypes import wintypes

from PySide6.QtGui import QImage
from .common import APP, load, save, log

SPI_GETDESKWALLPAPER = 0x0073
SPI_SETDESKWALLPAPER = 0x0014
SPIF_UPDATEINIFILE = 0x01
SPIF_SENDCHANGE = 0x02

# (WallpaperStyle, TileWallpaper) usados pelo Windows.
STYLES = {
    'Preencher': ('10', '0'),
    'Ajustar': ('6', '0'),
    'Esticar': ('2', '0'),
    'Lado a lado': ('0', '1'),
    'Centralizar': ('0', '0'),
    'Estender (vários monitores)': ('22', '0'),
}


def _windows_api():
    if os.name != 'nt':
        raise OSError('Alterar o papel de parede da área de trabalho só funciona no Windows.')
    user32 = ctypes.WinDLL('user32', use_last_error=True)
    fn = user32.SystemParametersInfoW
    fn.argtypes = [wintypes.UINT, wintypes.UINT, ctypes.c_void_p, wintypes.UINT]
    fn.restype = wintypes.BOOL
    return fn


def current():
    """Return the current Windows desktop wallpaper path, or empty string."""
    try:
        fn = _windows_api()
        buf = ctypes.create_unicode_buffer(32768)
        ok = fn(SPI_GETDESKWALLPAPER, len(buf), ctypes.cast(buf, ctypes.c_void_p), 0)
        return buf.value if ok else ''
    except Exception:
        return ''


def _reg(set_=None):
    if os.name != 'nt':
        raise OSError('As configurações de papel de parede do Windows não estão disponíveis neste sistema.')
    import winreg
    key_path = r'Control Panel\Desktop'
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_READ | winreg.KEY_SET_VALUE) as key:
        if set_ is not None:
            for name, value in zip(('WallpaperStyle', 'TileWallpaper'), set_):
                winreg.SetValueEx(key, name, 0, winreg.REG_SZ, str(value))
            return None

        def get(name, default):
            try:
                return str(winreg.QueryValueEx(key, name)[0])
            except OSError:
                return default

        return [get('WallpaperStyle', '10'), get('TileWallpaper', '0')]


def _set(path):
    if not path or not os.path.isfile(path):
        raise FileNotFoundError('O arquivo da imagem de papel de parede não existe mais.')
    fn = _windows_api()
    wide_path = ctypes.c_wchar_p(os.path.abspath(path))
    ok = fn(
        SPI_SETDESKWALLPAPER,
        0,
        ctypes.cast(wide_path, ctypes.c_void_p),
        SPIF_UPDATEINIFILE | SPIF_SENDCHANGE,
    )
    if not ok:
        code = ctypes.get_last_error()
        raise ctypes.WinError(code) if code else OSError('O Windows recusou trocar o papel de parede.')


def apply(src, style):
    """Set Windows desktop wallpaper, retaining the previous wallpaper for restore."""
    if style not in STYLES:
        raise ValueError('Estilo de papel de parede inválido.')
    if not os.path.isfile(src):
        raise FileNotFoundError('A imagem selecionada não foi encontrada.')
    img = QImage(src)
    if img.isNull():
        raise ValueError('Não foi possível abrir essa imagem.')

    folder = os.path.join(APP, 'wallpapers')
    os.makedirs(folder, exist_ok=True)
    state = load('state.json', {})
    if 'wp_orig' not in state:
        original_path = current()
        if original_path and os.path.basename(original_path).lower().startswith('transcodedwallpaper'):
            original_image = QImage(original_path)
            if not original_image.isNull():
                backup_path = os.path.join(folder, 'original.jpg')
                if original_image.save(backup_path, 'JPG', 95):
                    original_path = backup_path
        state['wp_orig'] = {'path': original_path, 'style': _reg()}
        save('state.json', state)

    dest = os.path.join(folder, f"wallpaper_{time.time_ns()}.jpg")
    if not img.save(dest, 'JPG', 95):
        raise OSError('Falha ao salvar uma cópia da imagem selecionada.')

    old_style = _reg()
    try:
        _reg(STYLES[style])
        _set(dest)
    except Exception:
        try:
            _reg(old_style)
        except Exception:
            pass
        try:
            os.remove(dest)
        except OSError:
            pass
        raise

    log(f'Papel de parede do Windows alterado: {src} ({style})')
    return dest


def restore():
    state = load('state.json', {})
    original = state.get('wp_orig')
    if not original:
        return 'Ainda não há papel de parede original salvo. Primeiro aplique um papel de parede pelo ZN.'

    original_path = original.get('path', '')
    if not original_path or not os.path.isfile(original_path):
        return 'O Windows não informou um arquivo original recuperável. Escolha uma imagem para definir novamente o fundo da área de trabalho.'

    _reg(original.get('style', ['10', '0']))
    _set(original_path)
    state.pop('wp_orig', None)
    save('state.json', state)
    log('Papel de parede original do Windows restaurado')
    return 'Papel de parede original do Windows restaurado.'
