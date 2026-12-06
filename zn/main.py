import sys, os, time, html, platform, psutil
from collections import deque
from PySide6.QtWidgets import (QApplication, QButtonGroup, QCheckBox, QComboBox, QDialog, QFileDialog, QFrame, QGridLayout, QHBoxLayout, QHeaderView, QLabel, QLineEdit, QListWidget, QListWidgetItem, QMainWindow, QMessageBox, QPushButton, QSlider, QStackedWidget, QTableWidget, QTableWidgetItem, QTextEdit, QVBoxLayout, QWidget, QScrollArea)
from PySide6.QtCore import Qt, QTimer, QThread, Signal, QRectF, QPoint, QUrl
from PySide6.QtGui import QPainter, QColor, QPen, QBrush, QLinearGradient, QPainterPath, QPixmap, QImage, QFont, QRadialGradient, QIcon, QPalette, QDesktopServices
from core import hardware, cleaner, optimizer, wallpaper, assistant as ai_assistant, updater, performance, pc_market, optimizations
from core.common import load, save, log, fmt, APP

TIER = {'low': 'Entrada', 'mid': 'Intermediário', 'high': 'Avançado'}
MODES = ['seguro', 'equilibrado', 'desempenho']
PROTECT = {'system', 'registry', 'smss.exe', 'csrss.exe', 'wininit.exe', 'winlogon.exe', 'services.exe', 'lsass.exe',
           'svchost.exe', 'dwm.exe', 'explorer.exe', 'msmpeng.exe', 'fontdrvhost.exe', 'system idle process', 'memory compression'}
GRAD = 'qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #F51E3F,stop:1 #B51BE3)'
QSS = f"""
* {{font-family:'Segoe UI'; color:#F7F2FA; font-size:13px}}
#root {{background:#070509}}
QWidget#mainArea, QStackedWidget, QStackedWidget>QWidget {{background:transparent}}
QScrollArea {{background:transparent;border:none}}
QScrollArea::viewport {{background:transparent}}
QScrollArea>QWidget>QWidget {{background:transparent}}
#side {{background:#0A0910; border-right:1px solid #31152A}}
#brandHeader {{background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #10050B,stop:.48 #210710,stop:1 #0A0712); border-bottom:1px solid #7A183D}}
#appFooter {{background:#08060C; border-top:1px solid #71153A}}
#windowShell {{background:#070509}}
#windowTitleBar {{background:#070509; border-bottom:1px solid #2D1225}}
QLabel#windowTitleLabel {{background:transparent; color:#F7F2FA; font-size:12px; font-weight:600}}
QPushButton#windowControl {{background:transparent; border:0; border-radius:0; color:#E5DDE9; padding:0; font-size:15px; font-weight:500}}
QPushButton#windowControl:hover {{background:#3B1832; color:#FFFFFF}}
QPushButton#windowControlClose {{background:transparent; border:0; border-radius:0; color:#E5DDE9; padding:0; font-size:18px; font-weight:500}}
QPushButton#windowControlClose:hover {{background:#C51D42; color:#FFFFFF}}
#h1 {{font-size:25px; font-weight:900; color:#FFFFFF}}
#card {{background:#0D0A12; border:1px solid #3A1836; border-radius:15px; padding:12px; color:#B7A8BA}}
QFrame#panel {{background:rgba(10,8,14,238); border:1px solid #45203D; border-top:1px solid #9B235E; border-radius:13px}}
#panel QLabel {{background:transparent}}
QFrame#topMetric {{background:rgba(21,8,24,225); border:1px solid #72215D; border-radius:13px}}
QLabel#metricCaption {{background:transparent; color:#D5B9D9; font-size:10px; font-weight:700}}
QLabel#metricValue {{background:transparent; color:#FFFFFF; font-size:22px; font-weight:900}}
QPushButton {{background:#17101A; border:1px solid #5A2453; border-radius:10px; padding:9px 14px}}
QPushButton:hover {{background:#30102B; border-color:#E23F83}}
QPushButton:pressed {{background:#4A1238}}
#nav {{border:1px solid transparent; text-align:left; padding:9px 12px; color:#BEB4C5; background:transparent; font-size:12px; margin:2px 5px; border-radius:9px}}
#nav:hover {{color:#FFFFFF; background:rgba(180,25,75,55); border:1px solid #612045}}
#nav:checked {{color:#FFFFFF; background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #BA123C,stop:1 #8621CB); border:1px solid #D72A7A; font-weight:800}}
#cta {{background:{GRAD}; border:none; font-weight:900; padding:14px; font-size:14px; border-radius:12px}}
#ctaR {{background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #A81739,stop:1 #4B174A); border:1px solid #EF4168; border-radius:12px}}
#ctaP {{background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #4B175A,stop:1 #8D20A9); border:1px solid #D54BE6; border-radius:12px}}
#ctaR:hover,#ctaP:hover {{border-color:#FFFFFF}}
QPushButton#quickTile {{background:qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #130D19,stop:1 #09070D); border:1px solid #482044; border-bottom:3px solid #72205D; border-radius:16px; padding:12px; text-align:center}}
QPushButton#quickTile:hover {{background:#211022; border:1px solid #D62C8B; border-bottom:3px solid #E13C95}}
#fav {{background:#17101C; border:1px solid #56204D; border-radius:12px; padding:0}}
#fav:hover {{border-color:#E23F83; background:#28102B}}
QLineEdit,QComboBox,QTextEdit,QListWidget,QTableWidget {{background:#100C15; border:1px solid #48213F; border-radius:9px; padding:8px; gridline-color:#09070C; selection-background-color:#9227A8}}
QCheckBox {{spacing:8px; color:#F0E5F2}}
QScrollArea {{border:none; background:transparent}}
QScrollBar:vertical {{background:transparent; width:9px; margin:0}}
QScrollBar:horizontal {{background:transparent; height:9px; margin:0}}
QScrollBar::handle:vertical,QScrollBar::handle:horizontal {{background:#74305F; border-radius:4px; min-height:24px; min-width:24px}}
QScrollBar::handle:vertical:hover,QScrollBar::handle:horizontal:hover {{background:#D23C98}}
QScrollBar::add-line,QScrollBar::sub-line {{width:0; height:0}}
QScrollBar::add-page,QScrollBar::sub-page {{background:transparent}}
QHeaderView::section {{background:#110A14; color:#D7C1D8; border:none; padding:9px}}
QListWidget::item:selected,QTableWidget::item:selected {{background:#72208A}}
"""

class Root(QWidget):
    # janela principal: desenha a imagem de fundo (se houver) e escurece por cima
    def __init__(s):
        super().__init__(); s.pm = None; s._sc = None; s._k = None; s.dim = 65
        s.setAttribute(Qt.WA_OpaquePaintEvent, True)
    def set_bg(s, path, dim):
        s.dim = dim; s._k = None; im = QImage(path) if path and os.path.isfile(path) else None
        s.pm = QPixmap.fromImage(im) if im is not None and not im.isNull() else None
        s._sc = None; s._k = None
        s.update()
    def paintEvent(s, e):
        p = QPainter(s); p.setRenderHint(QPainter.SmoothPixmapTransform, True); p.fillRect(s.rect(), QColor('#09090D'))
        if s.pm:
            if s._k != s.size(): s._sc = s.pm.scaled(s.size(), Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation); s._k = s.size()
            p.drawPixmap((s.width() - s._sc.width()) // 2, (s.height() - s._sc.height()) // 2, s._sc)
            p.fillRect(s.rect(), QColor(9, 9, 13, int(255 * s.dim / 100)))

def cpu_ghz():
    try: f = psutil.cpu_freq(); return f.current / 1000 if f else None
    except Exception: return None

SYSDRIVE = os.environ.get('SystemDrive', 'C:') + os.sep

def resource_path(relative):
    """Resolve assets both in source runs and in a PyInstaller bundle."""
    base = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, relative)

FAV = {'FiveM': ('FM', 'FiveM'), 'Free Fire (emulador)': ('FF', 'Free Fire'), 'GTA V': ('V', 'GTA V'), 'Roblox': ('RB', 'Roblox'), 'Valorant': ('VL', 'Valorant')}

class Hero(QWidget):
    def __init__(s): super().__init__(); s.setFixedHeight(176); s.info = ''
    def paintEvent(s, e):
        p = QPainter(s); p.setRenderHint(QPainter.Antialiasing); w, h = s.width(), s.height()
        cp = QPainterPath(); cp.addRoundedRect(QRectF(0, 0, w, h), 16, 16); p.setClipPath(cp)
        g = QLinearGradient(0, 0, w, 0); g.setColorAt(0, QColor(40, 4, 14, 235)); g.setColorAt(.55, QColor(78, 6, 30, 225)); g.setColorAt(1, QColor(58, 14, 110, 235)); p.fillRect(s.rect(), g)
        for cx, cy, col in ((.72, .25, QColor(255, 23, 68)), (.96, .85, QColor(176, 38, 255))):
            rg = QRadialGradient(w * cx, h * cy, h * 1.3); c0 = QColor(col); c0.setAlpha(150); c1 = QColor(col); c1.setAlpha(0); rg.setColorAt(0, c0); rg.setColorAt(1, c1); p.fillRect(s.rect(), rg)
        f = QFont('Segoe UI'); f.setPixelSize(150); f.setBold(True); f.setItalic(True); p.setFont(f); p.setPen(QColor(255, 255, 255, 26)); p.drawText(QRectF(0, 0, w - 30, h), Qt.AlignRight | Qt.AlignVCenter, 'ZN')
        f = QFont('Segoe UI'); f.setPixelSize(22); f.setBold(True); f.setItalic(True); p.setFont(f); p.setPen(QColor('#FFFFFF')); p.drawText(32, 46, 'Bem-vindo ao')
        f = QFont('Segoe UI'); f.setPixelSize(54); f.setBold(True); f.setItalic(True); tp = QPainterPath(); tp.addText(30, 104, f, 'ZN OPTIMIZER')
        lg = QLinearGradient(30, 0, 520, 0); lg.setColorAt(0, QColor('#FF1744')); lg.setColorAt(1, QColor('#E040A0')); p.fillPath(tp, QBrush(lg))
        f = QFont('Segoe UI'); f.setPixelSize(15); p.setFont(f); p.setPen(QColor('#EADCF2')); p.drawText(34, 132, 'Seu PC sempre no máximo desempenho!')
        f.setPixelSize(12); p.setFont(f); p.setPen(QColor('#B8B0C4')); p.drawText(34, 156, s.info)
        p.setClipping(False); p.setBrush(Qt.NoBrush); p.setPen(QPen(QColor(176, 38, 255, 130), 1.2)); p.drawRoundedRect(QRectF(.6, .6, w - 1.2, h - 1.2), 16, 16)


class BannerArt(QWidget):
    """Arte principal do dashboard, recortada sem distorcer a imagem."""
    def __init__(s, path):
        super().__init__()
        s.pm = QPixmap(path)
        s.setObjectName('dashboardBanner')
        s.setMinimumHeight(270)
        s.setMinimumWidth(520)

    def paintEvent(s, event):
        p = QPainter(s)
        p.setRenderHint(QPainter.Antialiasing, True)
        p.setRenderHint(QPainter.SmoothPixmapTransform, True)
        clip = QPainterPath()
        clip.addRoundedRect(QRectF(0, 0, s.width(), s.height()), 17, 17)
        p.setClipPath(clip)
        if not s.pm.isNull():
            scaled = s.pm.scaled(s.size(), Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
            x = (s.width() - scaled.width()) // 2
            y = (s.height() - scaled.height()) // 2
            p.drawPixmap(x, y, scaled)
            p.fillRect(s.rect(), QColor(9, 3, 9, 26))
        else:
            g = QLinearGradient(0, 0, s.width(), s.height())
            g.setColorAt(0, QColor('#350914'))
            g.setColorAt(.55, QColor('#170914'))
            g.setColorAt(1, QColor('#260C31'))
            p.fillRect(s.rect(), g)
            f = QFont('Segoe UI')
            f.setPixelSize(42)
            f.setBold(True)
            p.setFont(f)
            p.setPen(QColor('#FFFFFF'))
            p.drawText(s.rect(), Qt.AlignCenter, 'ZN OPTIMIZER')
        p.setClipping(False)
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(QColor('#9B275F'), 1.4))
        p.drawRoundedRect(QRectF(.7, .7, s.width() - 1.4, s.height() - 1.4), 17, 17)


class Tile(QWidget):
    def __init__(s, title, icon, hist=True, scale=None):
        super().__init__(); s.title, s.icon, s.hist, s.scale = title, icon, hist, scale
        s.val, s.sub, s.vc = '—', '', QColor('#FFFFFF'); s.d = deque([0] * 40, maxlen=40); s.setMinimumHeight(118)
    def set(s, val, sub='', push=None, color=None):
        s.val, s.sub, s.vc = val, sub, QColor(color or '#FFFFFF')
        if push is not None: s.d.append(push)
        s.update()
    def paintEvent(s, e):
        p = QPainter(s); p.setRenderHint(QPainter.Antialiasing); w, h = s.width(), s.height()
        p.setBrush(QColor(21, 21, 29, 185)); p.setPen(QPen(QColor(255, 23, 68, 110), 1.2)); p.drawRoundedRect(QRectF(1, 1, w - 2, h - 2), 12, 12)
        f = QFont('Segoe UI Emoji'); f.setPixelSize(26); p.setFont(f); p.setPen(QColor('#FFFFFF')); p.drawText(QRectF(12, 10, 36, 36), Qt.AlignCenter, s.icon)
        f = QFont('Segoe UI'); f.setPixelSize(13); p.setFont(f); p.setPen(QColor('#E8E0F0')); p.drawText(52, 24, p.fontMetrics().elidedText(s.title, Qt.ElideRight, w - 60))
        f.setPixelSize(22); f.setBold(True); p.setFont(f); p.setPen(s.vc); p.drawText(52, 54, p.fontMetrics().elidedText(s.val, Qt.ElideRight, w - 60))
        f = QFont('Segoe UI'); f.setPixelSize(12); p.setFont(f); p.setPen(QColor('#A0A0AD')); p.drawText(52, 73, p.fontMetrics().elidedText(s.sub, Qt.ElideRight, w - 60))
        if s.hist:
            top = s.scale or max(max(s.d), 1); n = len(s.d); y0, hh = h - 40, 28; path = QPainterPath()
            for i, v in enumerate(s.d):
                x = 12 + i * (w - 24) / (n - 1); y = y0 + hh - hh * min(v, top) / top
                path.moveTo(x, y) if i == 0 else path.lineTo(x, y)
            lg = QLinearGradient(0, 0, w, 0); lg.setColorAt(0, QColor('#FF1744')); lg.setColorAt(1, QColor('#B026FF'))
            p.setPen(QPen(QBrush(lg), 2)); p.setBrush(Qt.NoBrush); p.drawPath(path)

class Gauge(QWidget):
    def __init__(s, span=270, start=225, cap=''):
        super().__init__(); s.span, s.start, s.cap = span, start, cap; s.pct = 0; s.text = ''; s.badge = ''; s.bc = QColor('#4cd964')
    def set(s, pct, text=None, badge='', color='#4cd964'):
        s.pct = pct; s.text = f'{pct:.0f}%' if text is None else text; s.badge = badge; s.bc = QColor(color); s.update()
    def paintEvent(s, e):
        p = QPainter(s); p.setRenderHint(QPainter.Antialiasing); w, h = s.width(), s.height()
        d = max(40, min(w, h - (60 if (s.cap or s.badge) else 0)) - 28); x = (w - d) / 2; r = QRectF(x, 14, d, d); lw = max(8, d * 0.09)
        p.setBrush(Qt.NoBrush); p.setPen(QPen(QColor(255, 255, 255, 28), lw, Qt.SolidLine, Qt.RoundCap)); p.drawArc(r, int(s.start * 16), -int(s.span * 16))
        g = QLinearGradient(x, 0, x + d, 0); g.setColorAt(0, QColor('#FF1744')); g.setColorAt(1, QColor('#B026FF'))
        p.setPen(QPen(QBrush(g), lw, Qt.SolidLine, Qt.RoundCap)); p.drawArc(r, int(s.start * 16), -int(s.span * min(s.pct, 100) / 100 * 16))
        f = QFont('Segoe UI'); f.setBold(True); f.setPixelSize(int(d * 0.24)); p.setFont(f); p.setPen(QColor('#FFFFFF')); p.drawText(r, Qt.AlignCenter, s.text)
        if s.cap: f = QFont('Segoe UI'); f.setPixelSize(15); p.setFont(f); p.drawText(QRectF(0, d + 24, w, 22), Qt.AlignCenter, s.cap)
        if s.badge: f = QFont('Segoe UI'); f.setBold(True); f.setPixelSize(17); p.setFont(f); p.setPen(s.bc); p.drawText(QRectF(0, d + 48, w, 24), Qt.AlignCenter, '● ' + s.badge)

class Bars(QWidget):
    def __init__(s): super().__init__(); s.d = deque([0] * 32, maxlen=32); s.setMinimumHeight(110)
    def push(s, v): s.d.append(v); s.update()
    def paintEvent(s, e):
        p = QPainter(s); p.setRenderHint(QPainter.Antialiasing); w, h = s.width(), s.height(); bw = (w - 8) / len(s.d); p.setPen(Qt.NoPen)
        for i, v in enumerate(s.d):
            bh = max(3, (h - 12) * v / 100); g = QLinearGradient(0, h - 6 - bh, 0, h - 6); g.setColorAt(0, QColor('#B026FF')); g.setColorAt(1, QColor('#FF1744'))
            p.setBrush(QBrush(g)); p.drawRoundedRect(QRectF(4 + i * bw + 2, h - 6 - bh, bw - 4, bh), 2, 2)

def panel(title, *items):
    f = QFrame(); f.setObjectName('panel'); l = QVBoxLayout(f); l.setContentsMargins(16, 12, 16, 12)
    if title: t = QLabel(title); t.setStyleSheet('font-weight:700; font-size:14px'); l.addWidget(t)
    for x in items: l.addWidget(x) if isinstance(x, QWidget) else l.addLayout(x)
    return f

def bigbtn(title, sub, emoji, obj, fn):
    b = QPushButton(); b.setObjectName(obj); b.setMinimumHeight(92); b.clicked.connect(fn); l = QHBoxLayout(b); l.setContentsMargins(16, 8, 16, 8)
    ic = QLabel(emoji); ic.setStyleSheet('font-size:34px')
    tx = QLabel(f'<span style="font-size:19px;font-weight:800;font-style:italic">{title}</span><br><span style="font-size:12px;color:#ffe3ea">{sub}</span>')
    for x in (ic, tx): x.setAttribute(Qt.WA_TransparentForMouseEvents); l.addWidget(x)
    l.insertStretch(0); l.addStretch(); return b

class Worker(QThread):
    done = Signal(object)
    def __init__(s, fn): super().__init__(); s.fn = fn
    def run(s):
        try: s.done.emit(s.fn())
        except Exception as e: log(f'Erro: {e}'); s.done.emit(None)

def disks_txt():
    out = []
    for p in psutil.disk_partitions():
        try: u = psutil.disk_usage(p.mountpoint); out.append(f'{p.device} {fmt(u.used)}/{fmt(u.total)} ({u.percent:.0f}%)')
        except Exception: pass
    return '   |   '.join(out)

def page(title):
    w = QWidget(); w.setAttribute(Qt.WA_TranslucentBackground, True); w.setStyleSheet('background: transparent;')
    v = QVBoxLayout(w); v.setContentsMargins(28, 24, 28, 24)
    t = QLabel(title); t.setObjectName('h1'); v.addWidget(t); return w, v

# Valores HT* usados pelo Windows em WM_NCHITTEST.
HTCLIENT = 1
HTCAPTION = 2
HTLEFT = 10
HTRIGHT = 11
HTTOP = 12
HTTOPLEFT = 13
HTTOPRIGHT = 14
HTBOTTOM = 15
HTBOTTOMLEFT = 16
HTBOTTOMRIGHT = 17

def window_hit_test(x, y, width, height, titlebar_height=32, controls_width=138,
                    resize_margin=7, maximized=False):
    """Calcula áreas de arraste, redimensionamento e botões da moldura customizada."""
    if not maximized:
        left = x < resize_margin
        right = x >= width - resize_margin
        top = y < resize_margin
        bottom = y >= height - resize_margin
        if top and left: return HTTOPLEFT
        if top and right: return HTTOPRIGHT
        if bottom and left: return HTBOTTOMLEFT
        if bottom and right: return HTBOTTOMRIGHT
        if left: return HTLEFT
        if right: return HTRIGHT
        if top: return HTTOP
        if bottom: return HTBOTTOM
    if y < titlebar_height and x < width - controls_width:
        return HTCAPTION
    return HTCLIENT


class WindowTitleBar(QWidget):
    """Barra superior própria: não depende do tema claro/escuro do Windows."""
    HEIGHT = 42
    CONTROL_WIDTH = 46
    CONTROLS_WIDTH = CONTROL_WIDTH * 3

    def __init__(s, window):
        super().__init__(window)
        s.window = window
        s.setObjectName('windowTitleBar')
        s.setFixedHeight(s.HEIGHT)
        s.setAttribute(Qt.WA_StyledBackground, True)
        # Fundo explícito na paleta além do QSS: o tom não depende do tema do Windows.
        bar_palette = s.palette()
        bar_palette.setColor(QPalette.ColorRole.Window, QColor('#09090D'))
        s.setPalette(bar_palette)
        s.setAutoFillBackground(True)

        layout = QHBoxLayout(s)
        layout.setContentsMargins(10, 0, 0, 0)
        layout.setSpacing(8)

        s.app_icon = QLabel()
        s.app_icon.setFixedSize(16, 16)
        s.app_icon.setAlignment(Qt.AlignCenter)
        s.app_icon.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        icon = window.windowIcon()
        if not icon.isNull():
            s.app_icon.setPixmap(icon.pixmap(16, 16))
        layout.addWidget(s.app_icon)

        s.title_label = QLabel(window.windowTitle())
        s.title_label.setObjectName('windowTitleLabel')
        s.title_label.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        layout.addWidget(s.title_label)
        layout.addStretch(1)

        s.minimize_button = QPushButton('—')
        s.minimize_button.setObjectName('windowControl')
        s.minimize_button.setToolTip('Minimizar')
        s.minimize_button.setAccessibleName('Minimizar janela')
        s.minimize_button.setFixedSize(s.CONTROL_WIDTH, s.HEIGHT)
        s.minimize_button.clicked.connect(window.showMinimized)
        layout.addWidget(s.minimize_button)

        s.maximize_button = QPushButton('□')
        s.maximize_button.setObjectName('windowControl')
        s.maximize_button.setToolTip('Maximizar')
        s.maximize_button.setAccessibleName('Maximizar ou restaurar janela')
        s.maximize_button.setFixedSize(s.CONTROL_WIDTH, s.HEIGHT)
        s.maximize_button.clicked.connect(s.toggle_maximize)
        layout.addWidget(s.maximize_button)

        s.close_button = QPushButton('×')
        s.close_button.setObjectName('windowControlClose')
        s.close_button.setToolTip('Fechar')
        s.close_button.setAccessibleName('Fechar janela')
        s.close_button.setFixedSize(s.CONTROL_WIDTH, s.HEIGHT)
        s.close_button.clicked.connect(window.close)
        layout.addWidget(s.close_button)

    def toggle_maximize(s):
        if s.window.isMaximized():
            s.window.showNormal()
        else:
            s.window.showMaximized()
        s.update_maximize_button()

    def update_maximize_button(s):
        maximized = s.window.isMaximized()
        s.maximize_button.setText('❐' if maximized else '□')
        s.maximize_button.setToolTip('Restaurar' if maximized else 'Maximizar')


class App(QMainWindow):
    def __init__(s):
        super().__init__()
        # A moldura e a barra de título são desenhadas pelo próprio Qt; o tema do Windows
        # deixa de poder transformar a faixa superior em branca.
        s.setWindowFlags(Qt.Window | Qt.FramelessWindowHint)
        s.setWindowTitle('ZN Optimizer'); s.resize(1500, 900); s.setMinimumSize(1120, 720)
        # Ícone oficial do ZN na barra de título, janela e taskbar do Windows.
        app_icon = QIcon(resource_path(os.path.join('assets', 'zn_optimizer.ico')))
        if not app_icon.isNull():
            s.setWindowIcon(app_icon)
            app = QApplication.instance()
            if app is not None: app.setWindowIcon(app_icon)
        s._ws = []; s.tmp = None; s.ping = False; s._io = None; s._busy = set(); s.latest_gpu = None; s.cpuh = deque(maxlen=30); s.items = []; s.shown = []; s.active = bool(load('state.json', {}).get('active')); s.n = 0
        s.lib = optimizer.library(); s.hw = hardware.saved()
        root = Root(); root.setObjectName('root'); root.setAttribute(Qt.WA_StyledBackground, False); s.root = root
        shell = QWidget(); shell.setObjectName('windowShell')
        shell_layout = QVBoxLayout(shell); shell_layout.setContentsMargins(0, 0, 0, 0); shell_layout.setSpacing(0)
        s.title_bar = WindowTitleBar(s)
        shell_layout.addWidget(s.title_bar)
        shell_layout.addWidget(root, 1)
        s.setCentralWidget(shell)
        _st = load('state.json', {})
        root.set_bg(_st.get('app_bg'), _st.get('bg_dim', 58))
        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)


        body = QWidget()
        body_layout = QHBoxLayout(body)
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(0)

        side = QWidget()
        side.setObjectName('side')
        side.setFixedWidth(258)
        sl = QVBoxLayout(side)
        sl.setContentsMargins(9, 12, 9, 12)
        sl.setSpacing(4)

        brand = QLabel('<span style="font-size:40px;font-weight:1000;font-style:italic;color:#F32155">ZN</span> <span style="font-size:12px;font-weight:900;font-style:italic;color:#F6EDF6;letter-spacing:1px">OPTIMIZER</span>')
        brand.setTextFormat(Qt.RichText)
        brand.setMinimumHeight(57)
        brand.setAlignment(Qt.AlignVCenter | Qt.AlignLeft)
        brand.setStyleSheet('background:transparent;padding-left:5px;')
        sl.addWidget(brand)

        brand_line = QFrame()
        brand_line.setFixedHeight(1)
        brand_line.setStyleSheet('background:#3B1832;border:0;')
        sl.addWidget(brand_line)

        nav_content = QWidget()
        nav_layout = QVBoxLayout(nav_content)
        nav_layout.setContentsMargins(0, 5, 0, 5)
        nav_layout.setSpacing(2)
        nav_scroll = QScrollArea()
        nav_scroll.setObjectName('sideNavScroll')
        nav_scroll.setWidgetResizable(True)
        nav_scroll.setFrameShape(QFrame.NoFrame)
        nav_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        nav_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        nav_scroll.setStyleSheet('QScrollArea#sideNavScroll{background:transparent;border:0;} QScrollArea#sideNavScroll QWidget{background:transparent;} QScrollBar:vertical{background:#100810;width:6px;margin:2px 0;border-radius:3px;} QScrollBar::handle:vertical{background:#8C285F;min-height:24px;border-radius:3px;} QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical{height:0;}')
        nav_scroll.setWidget(nav_content)
        sl.addWidget(nav_scroll, 1)

        s.pages = QStackedWidget()
        s.pages.setObjectName('pages')
        s.pages.setAttribute(Qt.WA_TranslucentBackground, True)
        s.pages.setStyleSheet('background:transparent;')
        s.nav = QButtonGroup(s)
        for page_builder in (s.p_dash, s.p_clean, s.p_game, s.p_proc, s.p_wall, s.p_help, s.p_updates, s.p_perf, s.p_market):
            s.pages.addWidget(page_builder())

        def section(text):
            label = QLabel(text.upper())
            label.setStyleSheet('color:#806D83;font-size:9px;font-weight:900;letter-spacing:1.8px;padding:11px 12px 3px;background:transparent;')
            nav_layout.addWidget(label)

        def add(icon, name, fn, page=None):
            btn = QPushButton(f'{icon}   {name}')
            btn.setObjectName('nav')
            btn.setMinimumHeight(39)
            btn.setCursor(Qt.PointingHandCursor)
            nav_layout.addWidget(btn)
            if page is not None:
                btn.setCheckable(True)
                s.nav.addButton(btn, page)
            btn.clicked.connect(lambda _=False, f=fn: f())

        section('Principal')
        add('⌂', 'Dashboard', lambda: s.go(0), 0)
        add('🚀', 'Otimização Inteligente', s.smart)
        add('🧹', 'Limpeza', lambda: s.go(1), 1)

        section('Jogos')
        add('🎮', 'Game Booster', lambda: s.go(2), 2)
        add('🔺', 'FiveM Optimizer', lambda: s.open_game('FiveM', True))
        add('🔥', 'Free Fire Optimizer', lambda: s.open_game('Free Fire (emulador)', True))

        section('Monitoramento')
        add('📊', 'Hardware Monitor', lambda: s.go(7), 7)
        add('▦', 'Processos', lambda: s.go(3), 3)

        section('Personalização')
        add('🖼', 'Papel de parede', lambda: s.go(4), 4)

        section('Inteligência artificial')
        add('✦', 'Central de Ajuda IA', lambda: s.go(5), 5)
        add('◈', 'ZN PC Market AI', lambda: s.go(8), 8)

        section('Sistema')
        add('↻', 'Atualizações', lambda: s.go(6), 6)

        nav_layout.addStretch()
        s.nav.button(0).setChecked(True)

        rd = QPushButton('↻  Redetectar hardware')
        rd.setObjectName('nav')
        rd.setMinimumHeight(39)
        rd.clicked.connect(lambda: s.run(hardware.detect, s.set_hw))
        sl.addWidget(rd)

        version_label = QLabel(f'ZN Optimizer v{updater.APP_VERSION}')
        version_label.setStyleSheet('color:#8C7A91;font-size:9px;padding:5px 12px;background:transparent;')
        sl.addWidget(version_label)
        body_layout.addWidget(side)
        main_area = QWidget()
        main_area.setObjectName('mainArea')
        main_area.setAttribute(Qt.WA_TranslucentBackground, True)
        main_area.setStyleSheet('background:transparent;')
        main_l = QVBoxLayout(main_area)
        main_l.setContentsMargins(0, 0, 0, 0)
        main_l.setSpacing(0)
        main_l.addWidget(s.pages, 1)
        body_layout.addWidget(main_area, 1)
        root_layout.addWidget(body, 1)

        s.run(cleaner.scan, s.got_tmp)
        if s.hw: s.set_hw(s.hw)
        else: s.run(hardware.detect, s.set_hw)
        psutil.cpu_percent(); s.t = QTimer(s); s.t.timeout.connect(s.tick); s.t.start(1000)
        QTimer.singleShot(4500, s.auto_check_updates)

    def showEvent(s, event):
        super().showEvent(event)
        if sys.platform == 'win32':
            QTimer.singleShot(0, s.enable_native_resize_frame)

    def enable_native_resize_frame(s):
        # Reativa somente o estilo de redimensionamento do Windows, sem restaurar o título nativo.
        if sys.platform != 'win32':
            return
        try:
            import ctypes
            from ctypes import wintypes
            user32 = ctypes.WinDLL('user32', use_last_error=True)
            hwnd = wintypes.HWND(int(s.winId()))
            get_style = user32.GetWindowLongPtrW
            get_style.argtypes = [wintypes.HWND, ctypes.c_int]
            get_style.restype = ctypes.c_ssize_t
            set_style = user32.SetWindowLongPtrW
            set_style.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_ssize_t]
            set_style.restype = ctypes.c_ssize_t

            GWL_STYLE = -16
            WS_THICKFRAME = 0x00040000
            WS_SYSMENU = 0x00080000
            WS_MINIMIZEBOX = 0x00020000
            WS_MAXIMIZEBOX = 0x00010000
            WS_CAPTION = 0x00C00000

            style = int(get_style(hwnd, GWL_STYLE))
            style = (style | WS_THICKFRAME | WS_SYSMENU | WS_MINIMIZEBOX | WS_MAXIMIZEBOX) & ~WS_CAPTION
            set_style(hwnd, GWL_STYLE, style)

            user32.SetWindowPos(
                hwnd, None, 0, 0, 0, 0,
                0x0027  # SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER | SWP_FRAMECHANGED
            )
        except Exception as exc:
            log(f'Não foi possível ativar o redimensionamento nativo: {exc}')

    def nativeEvent(s, eventType, message):
        # A moldura continua redimensionável e arrastável apesar de ser personalizada.
        # WM_NCHITTEST permite ao Windows tratar bordas, cantos e a área de arraste.
        if sys.platform == 'win32':
            try:
                import ctypes
                from ctypes import wintypes
                msg = ctypes.cast(int(message), ctypes.POINTER(wintypes.MSG)).contents
                if msg.message == 0x0084:  # WM_NCHITTEST
                    packed = int(msg.lParam)
                    screen_x = ctypes.c_short(packed & 0xFFFF).value
                    screen_y = ctypes.c_short((packed >> 16) & 0xFFFF).value
                    local = s.mapFromGlobal(QPoint(screen_x, screen_y))
                    hit = window_hit_test(
                        local.x(), local.y(), s.width(), s.height(),
                        s.title_bar.height(), s.title_bar.CONTROLS_WIDTH,
                        resize_margin=7, maximized=s.isMaximized()
                    )
                    if hit != HTCLIENT:
                        return True, hit
            except Exception as exc:
                log(f'Falha no teste de borda da janela: {exc}')
        return super().nativeEvent(eventType, message)

    def run(s, fn, cb): s._ws = [x for x in s._ws if x.isRunning()]; w = Worker(fn); w.done.connect(cb); s._ws.append(w); w.start()
    def go(s, i): s.pages.setCurrentIndex(i); s.nav.button(i).setChecked(True)

    # ---- Central de Ajuda com IA
    def p_help(s):
        w, v = page('Central de Ajuda com IA')
        intro = QFrame()
        intro.setObjectName('panel')
        il = QHBoxLayout(intro)
        il.setContentsMargins(16, 12, 16, 12)
        icon = QLabel('✦')
        icon.setStyleSheet('font-size:34px;color:#D34CDB;font-weight:900;background:transparent;')
        il.addWidget(icon)
        intro_text = QVBoxLayout()
        h = QLabel('ZN PC ASSISTANT')
        h.setStyleSheet('font-size:17px;font-weight:900;color:#F7EFFF;letter-spacing:1px;background:transparent;')
        d = QLabel('Um assistente para dúvidas sobre computadores, peças, upgrades, desempenho e custo-benefício.')
        d.setWordWrap(True)
        d.setStyleSheet('font-size:11px;color:#B8AEC9;background:transparent;')
        intro_text.addWidget(h)
        intro_text.addWidget(d)
        il.addLayout(intro_text, 1)
        s.help_status = QLabel('● Base offline pronta')
        s.help_status.setStyleSheet('color:#45D6A0;font-weight:700;font-size:11px;background:transparent;')
        il.addWidget(s.help_status)
        v.addWidget(intro)

        scope = QFrame()
        scope.setObjectName('panel')
        scope_layout = QVBoxLayout(scope)
        scope_layout.setContentsMargins(13, 10, 13, 10)
        scope_layout.setSpacing(7)
        scope_title = QLabel('POSSO AJUDAR COM')
        scope_title.setStyleSheet('font-size:10px;font-weight:900;letter-spacing:1px;color:#DABEE3;background:transparent;')
        scope_layout.addWidget(scope_title)
        scope_text = QLabel('CPU • GPU • RAM • Placa-mãe • Fonte • SSD • Compatibilidade • Montagem de PC • Upgrades • Temperaturas • Windows • Drivers • Rede • Jogos • Custos e benefícios')
        scope_text.setWordWrap(True)
        scope_text.setStyleSheet('font-size:11px;color:#CBB9D0;background:transparent;')
        scope_layout.addWidget(scope_text)
        v.addWidget(scope)

        mode_panel = QFrame()
        mode_panel.setObjectName('panel')
        ml = QHBoxLayout(mode_panel)
        ml.setContentsMargins(12, 9, 12, 9)
        ml.addWidget(QLabel('Modo do assistente:'))
        ai_settings = load('state.json', {}).get('ai_settings', {})
        s.help_mode = QComboBox()
        s.help_mode.addItems(['Ajuda integrada (offline)', 'IA generativa local (Ollama)'])
        s.help_mode.setCurrentIndex(1 if ai_settings.get('mode') == 'ollama' else 0)
        s.help_mode.currentIndexChanged.connect(s.help_mode_changed)
        s.help_mode.setMinimumWidth(220)
        ml.addWidget(s.help_mode)
        ml.addWidget(QLabel('Modelo:'))
        s.help_model = QLineEdit(ai_settings.get('model', 'qwen2.5:3b'))
        s.help_model.setMaximumWidth(150)
        ml.addWidget(s.help_model)
        ml.addWidget(QLabel('Servidor local:'))
        s.help_endpoint = QLineEdit(ai_settings.get('endpoint', 'http://127.0.0.1:11434/api/chat'))
        s.help_endpoint.setMinimumWidth(240)
        ml.addWidget(s.help_endpoint, 1)
        s.help_test = QPushButton('Testar Ollama')
        s.help_test.clicked.connect(lambda: s.send_help('Teste de conexão: responda apenas "Conexão local funcionando".', test=True))
        ml.addWidget(s.help_test)
        v.addWidget(mode_panel)

        note = QLabel('Offline: oferece respostas integradas para dúvidas comuns. Ollama: usa um modelo de IA instalado no seu PC para conversas mais abertas. A IA local não consulta preços ao vivo; para comparar compras, informe seu orçamento e os preços ou links das peças.')
        note.setWordWrap(True)
        note.setStyleSheet('font-size:10px;color:#A99BB8;padding:2px 4px;background:transparent;')
        v.addWidget(note)

        chat = QFrame()
        chat.setObjectName('panel')
        cl = QVBoxLayout(chat)
        cl.setContentsMargins(12, 12, 12, 12)
        ch = QHBoxLayout()
        label = QLabel('CONVERSA')
        label.setStyleSheet('font-size:12px;font-weight:800;color:#EAD5F4;letter-spacing:1px;background:transparent;')
        ch.addWidget(label)
        ch.addStretch()
        clear = QPushButton('Limpar conversa')
        clear.clicked.connect(s.help_clear)
        ch.addWidget(clear)
        cl.addLayout(ch)

        s.help_history = []
        s.help_chat = QTextEdit()
        s.help_chat.setReadOnly(True)
        s.help_chat.setMinimumHeight(240)
        s.help_chat.setPlaceholderText('Sua conversa sobre computadores aparecerá aqui.')
        s.help_chat.append('<p style="color:#D9B2F2"><b>ZN PC Assistant</b> · Olá! Pergunte sobre qualquer assunto de PC: montagem, compatibilidade, peças, upgrades, desempenho, temperaturas, jogos, Windows, rede ou custo-benefício. Para recomendações de compra, informe seu orçamento e as peças que está considerando.</p>')
        cl.addWidget(s.help_chat, 1)

        quick_title = QLabel('PERGUNTAS RÁPIDAS')
        quick_title.setStyleSheet('font-size:10px;font-weight:900;letter-spacing:1px;color:#CDB5D7;background:transparent;')
        cl.addWidget(quick_title)
        quick = QGridLayout()
        quick.setHorizontalSpacing(7)
        quick.setVerticalSpacing(7)
        quick_prompts = [
            ('PC lento', 'Meu PC está lento. Como descubro se o gargalo é CPU, GPU, RAM ou disco?'),
            ('Upgrade custo-benefício', 'Qual upgrade tem melhor custo-benefício para meu PC? Que informações você precisa?'),
            ('Compatibilidade', 'Como verificar se processador, placa-mãe, RAM e placa de vídeo são compatíveis?'),
            ('Montar PC', 'Me ajude a montar um PC para jogos dentro de um orçamento.'),
            ('CPU x GPU', 'Como saber se vale mais a pena trocar o processador ou a placa de vídeo?'),
            ('Temperatura', 'Quais temperaturas devo acompanhar e como investigar aquecimento?'),
            ('Custo de energia', 'Como calcular quanto meu PC gasta de energia por mês?'),
            ('Wi-Fi e ping', 'Como diagnosticar internet lenta e ping alto em jogos?')
        ]
        for index, (caption, question) in enumerate(quick_prompts):
            button = QPushButton(caption)
            button.setObjectName('fav')
            button.setMinimumHeight(35)
            button.clicked.connect(lambda _=False, q=question: s.send_help(q))
            quick.addWidget(button, index // 4, index % 4)
        cl.addLayout(quick)

        entry = QHBoxLayout()
        s.help_input = QLineEdit()
        s.help_input.setPlaceholderText('Pergunte sobre PC, peças, compatibilidade, preços, custos ou desempenho...')
        s.help_input.returnPressed.connect(s.send_help)
        entry.addWidget(s.help_input, 1)
        s.help_send = QPushButton('Enviar  ➤')
        s.help_send.setObjectName('cta')
        s.help_send.setMinimumWidth(120)
        s.help_send.clicked.connect(lambda: s.send_help())
        entry.addWidget(s.help_send)
        cl.addLayout(entry)
        v.addWidget(chat, 1)
        s.help_mode_changed(s.help_mode.currentIndex())
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll.setWidget(w)
        return scroll

    def help_mode_changed(s, index):
        ollama = index == 1
        if hasattr(s, 'help_model'):
            s.help_model.setEnabled(ollama); s.help_endpoint.setEnabled(ollama); s.help_test.setEnabled(ollama)
            s.help_status.setText('● Ollama local selecionado' if ollama else '● Ajuda offline pronta')
            s.help_status.setStyleSheet('color:#D34CDB;font-weight:700;font-size:11px' if ollama else 'color:#45D6A0;font-weight:700;font-size:11px')

    def help_context(s):
        ctx = {}
        try:
            if s.hw:
                ctx['cpu'] = s.hw.get('cpu')
                ctx['gpus'] = s.hw.get('gpus', [])
                ctx['cores'] = s.hw.get('cores')
                ctx['disks'] = s.hw.get('disks', [])
                ctx['tier'] = s.hw.get('tier')
                ctx['ram_total_gb'] = round(psutil.virtual_memory().total / (1024 ** 3), 1)
            ctx['windows'] = platform.platform()
            ctx['ram_usage_percent'] = round(psutil.virtual_memory().percent, 1)
            ctx['cpu_usage_percent'] = round(psutil.cpu_percent(interval=None), 1)
        except Exception:
            pass
        return ctx

    def help_clear(s):
        s.help_history = []
        s.help_chat.clear()
        s.help_chat.append('<p style="color:#D9B2F2"><b>ZN Assistant</b> · Conversa limpa. Em que posso ajudar?</p>')

    def send_help(s, question=None, test=False):
        q = (question if question is not None else s.help_input.text()).strip()
        if not q: return
        if not test:
            s.help_input.clear()
            s.help_chat.append(f'<p style="color:#F0D9FF"><b>Você</b><br>{html.escape(q)}</p>')
        s.help_status.setText('● Consultando...')
        s.help_send.setEnabled(False)
        mode = 'ollama' if s.help_mode.currentIndex() == 1 else 'offline'
        model = s.help_model.text().strip()
        endpoint = s.help_endpoint.text().strip()
        st = load('state.json', {}); st['ai_settings'] = {'mode': mode, 'model': model, 'endpoint': endpoint}; save('state.json', st)
        context = s.help_context()
        history = list(s.help_history)
        def job():
            try:
                return ai_assistant.ask(q, mode, context, endpoint, model, history)
            except Exception as exc:
                return {'answer': f'Não consegui usar o assistente selecionado. {exc}\n\nVocê pode voltar para Ajuda integrada (offline), que funciona sem conexão.', 'mode': 'Aviso de conexão'}
        worker = Worker(job); worker.done.connect(lambda result: s.help_received(result, test, q, mode)); s._ws.append(worker); worker.start()

    def help_received(s, result, test=False, question=None, mode=None):
        s.help_send.setEnabled(True)
        if not result:
            result = {'answer': 'Não foi possível obter uma resposta. Tente novamente no modo offline.', 'mode': 'Ajuda integrada'}
        answer_text = str(result.get('answer', ''))
        if not test and question and mode == 'ollama':
            s.help_history.extend([{'role': 'user', 'content': question}, {'role': 'assistant', 'content': answer_text}])
            s.help_history = s.help_history[-10:]
        body = html.escape(answer_text).replace('\n', '<br>')
        label = html.escape(str(result.get('mode', 'ZN Assistant')))
        s.help_chat.append(f'<p style="color:#D9B2F2"><b>ZN Assistant</b> <span style="color:#8F829F;font-size:10px">· {label}</span><br>{body}</p>')
        s.help_status.setText('● Resposta pronta')
        s.help_status.setStyleSheet('color:#45D6A0;font-weight:700;font-size:11px')
        if test and 'Aviso de conexão' not in result.get('mode', ''):
            s.help_chat.append('<p style="color:#45D6A0"><b>Teste concluído:</b> o Ollama respondeu.</p>')
        s.help_chat.verticalScrollBar().setValue(s.help_chat.verticalScrollBar().maximum())

    # ---- ZN PC Market AI
    def p_market(s):
        w, v = page('ZN PC Market AI')
        intro = QFrame(); intro.setObjectName('panel')
        il = QHBoxLayout(intro); il.setContentsMargins(15, 11, 15, 11)
        icon = QLabel('◈'); icon.setStyleSheet('font-size:34px;font-weight:900;color:#D34CDB;background:transparent;'); il.addWidget(icon)
        col = QVBoxLayout()
        title = QLabel('ZN PC MARKET AI'); title.setStyleSheet('font-size:18px;font-weight:900;color:#F7EFFF;background:transparent;')
        desc = QLabel('Assistente de PC, hardware, upgrades, compatibilidade, custos e ofertas.')
        desc.setWordWrap(True); desc.setStyleSheet('font-size:11px;color:#B8AEC9;background:transparent;')
        col.addWidget(title); col.addWidget(desc); il.addLayout(col, 1)
        s.market_status = QLabel('● Pronto'); s.market_status.setStyleSheet('font-size:10px;font-weight:800;color:#45D6A0;background:transparent;')
        il.addWidget(s.market_status); v.addWidget(intro)

        s.market_key_path = os.path.join(APP, 'serpapi.key.dpapi')
        key_panel = QFrame(); key_panel.setObjectName('panel')
        kl = QVBoxLayout(key_panel); kl.setContentsMargins(12, 9, 12, 9)
        key_title = QLabel('FONTE DE PREÇOS ONLINE · GOOGLE SHOPPING BRASIL')
        key_title.setStyleSheet('font-size:10px;font-weight:900;letter-spacing:1px;color:#E6C6F0;background:transparent;')
        kl.addWidget(key_title)
        kr = QHBoxLayout()
        s.market_key_input = QLineEdit(); s.market_key_input.setEchoMode(QLineEdit.Password)
        s.market_key_input.setPlaceholderText('Chave SerpApi (não será exibida depois de salva)')
        kr.addWidget(s.market_key_input, 1)
        save_key = QPushButton('Salvar chave'); save_key.setObjectName('ctaP'); save_key.clicked.connect(s.save_market_key); kr.addWidget(save_key)
        clear_key = QPushButton('Remover chave'); clear_key.clicked.connect(s.clear_market_key); kr.addWidget(clear_key)
        provider = QPushButton('Sobre o serviço'); provider.clicked.connect(s.open_market_provider); kr.addWidget(provider)
        kl.addLayout(kr)
        s.market_key_status = QLabel(''); s.market_key_status.setStyleSheet('font-size:10px;color:#AFA0B8;background:transparent;')
        kl.addWidget(s.market_key_status)
        key_note = QLabel('A chave fica protegida pelo Windows (DPAPI) neste usuário. A SerpApi informa 250 pesquisas grátis por mês; planos pagos são opcionais. Não insira dados de pagamento no ZN e peça autorização de um responsável antes de criar conta ou contratar serviço.')
        key_note.setWordWrap(True); key_note.setStyleSheet('font-size:10px;color:#A99BB8;background:transparent;')
        kl.addWidget(key_note); v.addWidget(key_panel)

        prices = QFrame(); prices.setObjectName('panel')
        pv = QVBoxLayout(prices); pv.setContentsMargins(12, 10, 12, 10)
        price_title = QLabel('COMPARAR PREÇOS DE PEÇAS')
        price_title.setStyleSheet('font-size:11px;font-weight:900;letter-spacing:1px;color:#F0D9F5;background:transparent;')
        pv.addWidget(price_title)
        search_row = QHBoxLayout()
        s.market_price_query = QLineEdit()
        s.market_price_query.setPlaceholderText('Ex.: RTX 4060 8GB MSI Ventus 2X, Ryzen 5 5600, Kingston Fury DDR4...')
        s.market_price_query.setMinimumHeight(40); s.market_price_query.returnPressed.connect(s.search_market_prices)
        search_row.addWidget(s.market_price_query, 1)
        s.market_search_btn = QPushButton('⌕  Comparar preços'); s.market_search_btn.setObjectName('cta')
        s.market_search_btn.setMinimumHeight(40); s.market_search_btn.clicked.connect(s.search_market_prices)
        search_row.addWidget(s.market_search_btn); pv.addLayout(search_row)
        s.market_price_status = QLabel('Informe o modelo exato para comparar as ofertas encontradas.')
        s.market_price_status.setStyleSheet('font-size:10px;color:#B6A6C0;background:transparent;'); pv.addWidget(s.market_price_status)
        extremes = QHBoxLayout()
        s.market_cheapest = QLabel('MENOR PREÇO ENCONTRADO\n—')
        s.market_cheapest.setWordWrap(True)
        s.market_cheapest.setStyleSheet('font-size:11px;font-weight:800;color:#45D6A0;background:#0D1712;border:1px solid #1C6B45;border-radius:10px;padding:10px;')
        s.market_highest = QLabel('MAIOR PREÇO ENCONTRADO\n—')
        s.market_highest.setWordWrap(True)
        s.market_highest.setStyleSheet('font-size:11px;font-weight:800;color:#F3A4B7;background:#1A0D14;border:1px solid #7A2D4C;border-radius:10px;padding:10px;')
        extremes.addWidget(s.market_cheapest, 1); extremes.addWidget(s.market_highest, 1); pv.addLayout(extremes)
        s.market_table = QTableWidget(0, 5)
        s.market_table.setHorizontalHeaderLabels(['Produto / modelo', 'Loja', 'Preço', 'Entrega / frete', 'Nota'])
        s.market_table.verticalHeader().setVisible(False)
        s.market_table.setEditTriggers(QTableWidget.NoEditTriggers)
        s.market_table.setSelectionBehavior(QTableWidget.SelectRows)
        s.market_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        s.market_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        s.market_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        s.market_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch)
        s.market_table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeToContents)
        s.market_table.setMinimumHeight(170); s.market_table.cellDoubleClicked.connect(s.open_market_result)
        pv.addWidget(s.market_table)
        s.market_price_foot = QLabel('Duplo clique em uma oferta para abrir o anúncio. Confira modelo, condição, vendedor, frete, prazo e garantia.')
        s.market_price_foot.setWordWrap(True); s.market_price_foot.setStyleSheet('font-size:10px;color:#A99BB8;background:transparent;')
        pv.addWidget(s.market_price_foot); v.addWidget(prices)

        chat_panel = QFrame(); chat_panel.setObjectName('panel')
        cv = QVBoxLayout(chat_panel); cv.setContentsMargins(12, 10, 12, 10)
        header = QHBoxLayout()
        chat_title = QLabel('CONVERSE COM A IA SOBRE QUALQUER ASSUNTO DE PC')
        chat_title.setStyleSheet('font-size:11px;font-weight:900;color:#E6C6F0;background:transparent;')
        header.addWidget(chat_title); header.addStretch()
        cfg = load('state.json', {}).get('ai_settings', {})
        s.market_mode = QComboBox()
        s.market_mode.addItems(['Ajuda integrada (offline)', 'IA generativa local (Ollama)', 'IA online (HuggingChat)'])
        saved_mode = cfg.get('mode', 'offline')
        s.market_mode.setCurrentIndex({'offline': 0, 'ollama': 1, 'huggingchat': 2}.get(saved_mode, 0))
        s.market_mode.setMinimumWidth(190)
        header.addWidget(s.market_mode)
        s.market_model = QLineEdit(cfg.get('model', 'qwen2.5:3b'))
        s.market_model.setMaximumWidth(120)
        header.addWidget(s.market_model)
        s.market_endpoint = QLineEdit(cfg.get('endpoint', 'http://127.0.0.1:11434/api/chat'))
        s.market_endpoint.setMaximumWidth(220)
        header.addWidget(s.market_endpoint)
        s.market_online_btn = QPushButton('Abrir IA online')
        s.market_online_btn.setObjectName('ctaP')
        s.market_online_btn.clicked.connect(s.open_market_online)
        header.addWidget(s.market_online_btn)
        s.market_online_btn.hide()
        cv.addLayout(header)
        s.market_ai_note = QLabel('Offline: usa a base integrada. Ollama: executa um modelo no seu PC. IA online: abre o HuggingChat no navegador e copia sua pergunta; a resposta fica no site e não retorna automaticamente ao ZN. As buscas de preços continuam no painel acima.')
        s.market_ai_note.setWordWrap(True)
        s.market_ai_note.setStyleSheet('font-size:10px;color:#A99BB8;background:transparent;')
        cv.addWidget(s.market_ai_note)
        s.market_mode.currentIndexChanged.connect(s.market_ai_mode_changed)
        s.market_ai_mode_changed(s.market_mode.currentIndex())
        s.market_history = []
        s.market_chat = QTextEdit(); s.market_chat.setReadOnly(True); s.market_chat.setMinimumHeight(180)
        s.market_chat.append('<p style="color:#D9B2F2"><b>ZN PC Market AI</b> · Pergunte sobre CPU, GPU, RAM, placa-mãe, fonte, SSD, montagem, upgrades, compatibilidade, Windows, jogos, temperatura, rede, custo-benefício ou preços de peças.</p>')
        cv.addWidget(s.market_chat, 1)
        quick = QHBoxLayout()
        for caption, question in (
            ('Montar PC', 'Me ajude a montar um PC para jogos dentro do meu orçamento.'),
            ('Melhor upgrade', 'Qual upgrade faria mais diferença no meu PC?'),
            ('Compatibilidade', 'Como verificar se CPU, placa-mãe, RAM e GPU são compatíveis?'),
            ('Preço de peça', 'Pesquise o menor e o maior preço encontrado para RTX 4060 8GB.'),
        ):
            b = QPushButton(caption); b.setObjectName('fav'); b.setMinimumHeight(31)
            b.clicked.connect(lambda _=False, q=question: s.send_market_question(q)); quick.addWidget(b)
        cv.addLayout(quick)
        entry = QHBoxLayout()
        s.market_input = QLineEdit(); s.market_input.setPlaceholderText('Pergunte qualquer coisa sobre PC ou sobre o preço de uma peça...')
        s.market_input.returnPressed.connect(s.send_market_question); entry.addWidget(s.market_input, 1)
        s.market_send_btn = QPushButton('Perguntar  ➤'); s.market_send_btn.setObjectName('cta'); s.market_send_btn.setMinimumWidth(120)
        s.market_send_btn.clicked.connect(s.send_market_question); entry.addWidget(s.market_send_btn)
        cv.addLayout(entry); v.addWidget(chat_panel, 1)
        key = pc_market.load_api_key(s.market_key_path)
        s.market_key_status.setText('● Chave protegida encontrada.' if key else '● Preços online não configurados. O chat de PC continua disponível.')
        s.market_key_status.setStyleSheet('font-size:10px;color:#45D6A0;background:transparent;' if key else 'font-size:10px;color:#E7B3CB;background:transparent;')
        scroll = QScrollArea(); scroll.setWidgetResizable(True); scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded); scroll.setWidget(w)
        return scroll

    def save_market_key(s):
        key = s.market_key_input.text().strip()
        if not key:
            return QMessageBox.information(s, 'ZN PC Market AI', 'Cole uma chave SerpApi antes de salvar.')
        try:
            pc_market.store_api_key(s.market_key_path, key)
            s.market_key_input.clear()
            s.market_key_status.setText('● Chave salva com proteção do Windows (DPAPI).')
            s.market_key_status.setStyleSheet('font-size:10px;color:#45D6A0;background:transparent;')
            QMessageBox.information(s, 'ZN PC Market AI', 'Chave salva de forma protegida neste usuário do Windows.')
        except Exception as exc:
            QMessageBox.warning(s, 'ZN PC Market AI', str(exc))

    def clear_market_key(s):
        try:
            pc_market.clear_api_key(s.market_key_path)
            s.market_key_input.clear()
            s.market_key_status.setText('● Chave removida. A IA geral continua disponível.')
            s.market_key_status.setStyleSheet('font-size:10px;color:#E7B3CB;background:transparent;')
        except Exception as exc:
            QMessageBox.warning(s, 'ZN PC Market AI', str(exc))

    def open_market_provider(s):
        QDesktopServices.openUrl(QUrl(pc_market.SERPAPI_SIGNUP_URL))

    def search_market_prices(s):
        query = s.market_price_query.text().strip()
        if not query:
            return QMessageBox.information(s, 'Comparar preços', 'Digite o modelo completo da peça, incluindo marca e capacidade.')
        key = pc_market.load_api_key(s.market_key_path)
        if not key:
            s.market_price_status.setText('Configure uma chave SerpApi para habilitar preços automáticos.')
            return QMessageBox.information(s, 'Preços online', 'A comparação automática precisa de uma chave SerpApi. A conversa de PC continua funcionando sem ela.')
        s.market_search_btn.setEnabled(False)
        s.market_price_status.setText('● Pesquisando ofertas no Google Shopping Brasil...')
        def job():
            try:
                return {'result': pc_market.search_google_shopping(query, key), 'error': ''}
            except Exception as exc:
                return {'result': None, 'error': str(exc)}
        s.run(job, s.market_prices_received)

    def market_prices_received(s, payload):
        s.market_search_btn.setEnabled(True)
        if not payload:
            s.market_display_prices(None, 'A consulta não retornou uma resposta.')
            return
        s.market_display_prices(payload.get('result'), payload.get('error', ''))

    def market_display_prices(s, result=None, error=''):
        s.market_table.setRowCount(0)
        if error:
            s.market_price_status.setText('● ' + error)
            s.market_cheapest.setText('MENOR PREÇO ENCONTRADO\n—')
            s.market_highest.setText('MAIOR PREÇO ENCONTRADO\n—')
            return
        if not result:
            s.market_price_status.setText('Nenhuma oferta verificável foi recebida.')
            return
        offers = result.get('results') or []
        s.market_price_status.setText(f"● {len(offers)} oferta(s) com preço e link · consulta: {result.get('fetched_at', 'horário não disponível')}")
        low, high = result.get('cheapest'), result.get('most_expensive')
        s.market_cheapest.setText(f"MENOR PREÇO ENCONTRADO\n{low['price_text']}\n{low['store']}" if low else 'MENOR PREÇO ENCONTRADO\n—')
        s.market_highest.setText(f"MAIOR PREÇO ENCONTRADO\n{high['price_text']}\n{high['store']}" if high else 'MAIOR PREÇO ENCONTRADO\n—')
        s.market_table.setRowCount(len(offers))
        for row, offer in enumerate(offers):
            rating = offer.get('rating')
            reviews = offer.get('reviews')
            cells = (offer.get('title', ''), offer.get('store', ''), offer.get('price_text', ''),
                     offer.get('delivery', 'Frete não informado'),
                     f"{rating} ({reviews})" if rating not in (None, '') else '—')
            for col, value in enumerate(cells):
                item = QTableWidgetItem(str(value))
                if col == 0:
                    item.setData(Qt.UserRole, offer.get('link', ''))
                if col == 2 and offer is low:
                    item.setForeground(QBrush(QColor('#45D6A0')))
                s.market_table.setItem(row, col, item)
        s.market_price_foot.setText('Duplo clique em uma oferta para abrir o anúncio. Compare o modelo exato, condição, vendedor, frete, prazo e garantia. Os resultados são apenas os anúncios retornados nesta consulta, não todas as lojas do mercado.')

    def open_market_result(s, row, column):
        first = s.market_table.item(row, 0)
        link = first.data(Qt.UserRole) if first else ''
        if link:
            QDesktopServices.openUrl(QUrl(str(link)))

    def market_ai_mode_changed(s, index):
        online = index == 2
        local = index == 1
        s.market_model.setVisible(local)
        s.market_endpoint.setVisible(local)
        s.market_online_btn.setVisible(online)
        if online:
            s.market_ai_note.setText('IA online pelo HuggingChat: ao enviar sua pergunta, o ZN copia o texto e abre o chat no navegador. Cole a pergunta no site. A conversa e a resposta ficam no HuggingChat; não são importadas automaticamente para esta janela. Não envie senhas, tokens ou dados pessoais.')
            s.market_status.setText('● IA online disponível no navegador')
        elif local:
            s.market_ai_note.setText('Ollama: a IA é executada localmente no seu PC. Confirme se o Ollama está aberto e se o modelo informado já foi baixado. As buscas de preços continuam no painel acima.')
            s.market_status.setText('● Modo local selecionado')
        else:
            s.market_ai_note.setText('Ajuda integrada: responde usando a base offline do ZN. As buscas de preços continuam no painel acima.')
            s.market_status.setText('● Modo offline selecionado')

    def open_market_online(s, question=None):
        q = (question if question is not None else s.market_input.text()).strip()
        if q:
            QApplication.clipboard().setText(q)
            s.market_chat.append('<p style="color:#D9B2F2"><b>ZN PC Market AI</b><br>Pergunta copiada para a área de transferência. O HuggingChat vai abrir no navegador; cole o texto no campo da conversa. A resposta permanece no site e não é importada automaticamente para o ZN.</p>')
        QDesktopServices.openUrl(QUrl('https://huggingface.co/chat/'))

    def send_market_question(s, question=None):
        q = (question if question is not None else s.market_input.text()).strip()
        if not q:
            return
        selected_mode = s.market_mode.currentIndex()
        if selected_mode == 2:
            state = load('state.json', {})
            state['ai_settings'] = {'mode': 'huggingchat'}
            save('state.json', state)
            s.market_input.clear()
            s.market_chat.append(f'<p style="color:#F0D9FF"><b>Você</b><br>{html.escape(q)}</p>')
            s.market_status.setText('● Abrindo IA online no navegador')
            s.open_market_online(q)
            return
        s.market_input.clear()
        s.market_chat.append(f'<p style="color:#F0D9FF"><b>Você</b><br>{html.escape(q)}</p>')
        s.market_status.setText('● Consultando...')
        s.market_send_btn.setEnabled(False)
        s.market_mode.setEnabled(False)
        mode = 'ollama' if selected_mode == 1 else 'offline'
        model = s.market_model.text().strip()
        endpoint = s.market_endpoint.text().strip()
        state = load('state.json', {})
        state['ai_settings'] = {'mode': mode, 'model': model, 'endpoint': endpoint}
        save('state.json', state)
        context = s.help_context()
        history = list(s.market_history)
        key = pc_market.load_api_key(s.market_key_path)
        wants_prices = pc_market.is_price_query(q)

        def job():
            price_result, price_error = None, ''
            if wants_prices:
                if not key:
                    price_error = 'Para pesquisar preços atuais, configure a chave SerpApi na parte de preços online desta página.'
                else:
                    try:
                        product_query = pc_market.product_query_from_question(q)
                        price_result = pc_market.search_google_shopping(product_query, key)
                        context['shopping_searched_at'] = price_result.get('fetched_at')
                        context['shopping_results'] = [
                            {k: item.get(k) for k in ('title', 'store', 'price_text', 'delivery', 'condition', 'link')}
                            for item in (price_result.get('results') or [])[:20]
                        ]
                    except Exception as exc:
                        price_error = str(exc)
            try:
                if mode == 'ollama':
                    answer = ai_assistant.ollama_answer(q, context, endpoint, model, history=history)
                    label = 'IA generativa local (Ollama)'
                else:
                    answer = ai_assistant.offline_answer(q, context)
                    label = 'Ajuda integrada (offline)'
            except Exception as exc:
                answer = f'Não consegui obter resposta da IA selecionada. {exc}\n\nVocê pode trocar para Ajuda integrada (offline) ou verificar se o Ollama e o modelo estão instalados e iniciados.'
                label = 'Aviso de conexão'
            if price_result:
                answer += '\n\n' + pc_market.format_price_comparison(price_result)
            elif price_error:
                answer += '\n\n' + price_error
            return {'answer': answer, 'mode': label, 'prices': price_result, 'price_error': price_error}

        def received(result):
            s.market_send_btn.setEnabled(True)
            s.market_mode.setEnabled(True)
            if not result:
                s.market_status.setText('● Não foi possível concluir a pergunta.')
                s.market_chat.append('<p style="color:#F0A5B8">A consulta falhou. Confira o Ollama ou tente Ajuda integrada.</p>')
                return
            if result.get('prices'):
                s.market_display_prices(result['prices'])
            elif result.get('price_error'):
                s.market_display_prices(None, result['price_error'])
            answer = str(result.get('answer', ''))
            s.market_history.extend([{'role': 'user', 'content': q}, {'role': 'assistant', 'content': answer}])
            s.market_history = s.market_history[-10:]
            body = html.escape(answer).replace('\n', '<br>')
            label = html.escape(str(result.get('mode', 'ZN PC Market AI')))
            s.market_chat.append(f'<p style="color:#D9B2F2"><b>ZN PC Market AI</b> <span style="color:#8F829F;font-size:10px">· {label}</span><br>{body}</p>')
            s.market_status.setText('● Resposta pronta' if result.get('mode') != 'Aviso de conexão' else '● Verifique o modo de IA')
            s.market_status.setStyleSheet('font-size:10px;font-weight:800;color:#45D6A0;background:transparent;' if result.get('mode') != 'Aviso de conexão' else 'font-size:10px;font-weight:800;color:#E7B3CB;background:transparent;')
            s.market_chat.verticalScrollBar().setValue(s.market_chat.verticalScrollBar().maximum())

        worker = Worker(job)
        worker.done.connect(received)
        s._ws.append(worker)
        worker.start()

    # ---- Atualizações pelo GitHub Releases
    def p_updates(s):
        cfg = load('updates.json', {'repository': 'ZN-oo/ZN-Optimizer', 'auto_check': True})
        w, v = page('Atualizações do ZN Optimizer')
        hero = QFrame(); hero.setObjectName('panel'); hl = QHBoxLayout(hero); hl.setContentsMargins(18, 16, 18, 16)
        badge = QLabel('↻'); badge.setStyleSheet('font-size:38px;color:#D34CDB;font-weight:900'); hl.addWidget(badge)
        col = QVBoxLayout(); title = QLabel('ZN UPDATE CENTER'); title.setStyleSheet('font-size:18px;font-weight:900;color:#F7EFFF;letter-spacing:1px')
        subtitle = QLabel('Verifique, baixe e instale novas versões sem reinstalar manualmente o aplicativo.')
        subtitle.setWordWrap(True); subtitle.setStyleSheet('font-size:11px;color:#B8AEC9')
        col.addWidget(title); col.addWidget(subtitle); hl.addLayout(col, 1)
        s.update_version = QLabel('VERSÃO INSTALADA  ' + updater.APP_VERSION); s.update_version.setStyleSheet('font-size:11px;font-weight:800;color:#E9B9FF'); hl.addWidget(s.update_version)
        v.addWidget(hero)

        config = QFrame(); config.setObjectName('panel'); cv = QVBoxLayout(config); cv.setContentsMargins(16, 14, 16, 14)
        ch = QLabel('FONTE DAS ATUALIZAÇÕES'); ch.setStyleSheet('font-weight:800;letter-spacing:1px;color:#EAD5F4'); cv.addWidget(ch)
        help_repo = QLabel('Informe o repositório público do GitHub no formato usuario/nome-do-repositorio. Ele será usado somente para consultar Releases oficiais do ZN.')
        help_repo.setWordWrap(True); help_repo.setStyleSheet('font-size:10px;color:#A99BB8'); cv.addWidget(help_repo)
        repo_row = QHBoxLayout(); repo_row.addWidget(QLabel('GitHub:'))
        s.update_repo = QLineEdit(str(cfg.get('repository', ''))); s.update_repo.setPlaceholderText('ex.: seuusuario/ZN-Optimizer'); repo_row.addWidget(s.update_repo, 1)
        s.update_save_btn = QPushButton('Salvar configuração'); s.update_save_btn.clicked.connect(s.save_update_settings); repo_row.addWidget(s.update_save_btn)
        cv.addLayout(repo_row)
        s.update_auto = QCheckBox('Verificar atualizações automaticamente ao abrir o ZN')
        s.update_auto.setChecked(bool(cfg.get('auto_check', True))); cv.addWidget(s.update_auto)
        v.addWidget(config)

        status_panel = QFrame(); status_panel.setObjectName('panel'); sv = QVBoxLayout(status_panel); sv.setContentsMargins(16, 14, 16, 14)
        s.update_status = QLabel('● Aguardando configuração do repositório')
        s.update_status.setStyleSheet('font-size:13px;font-weight:800;color:#D34CDB'); sv.addWidget(s.update_status)
        s.update_latest = QLabel('Última versão encontrada: ainda não verificada')
        s.update_latest.setStyleSheet('font-size:11px;color:#B8AEC9'); sv.addWidget(s.update_latest)
        s.update_notes = QTextEdit(); s.update_notes.setReadOnly(True); s.update_notes.setMinimumHeight(160)
        s.update_notes.setPlaceholderText('As notas da versão aparecerão aqui depois da verificação.')
        sv.addWidget(s.update_notes)
        actions = QHBoxLayout()
        s.update_check_btn = QPushButton('VERIFICAR AGORA'); s.update_check_btn.setObjectName('cta'); s.update_check_btn.clicked.connect(lambda: s.check_updates(True)); actions.addWidget(s.update_check_btn)
        s.update_install_btn = QPushButton('BAIXAR E INSTALAR'); s.update_install_btn.setObjectName('ctaP'); s.update_install_btn.setEnabled(False); s.update_install_btn.clicked.connect(s.download_update); actions.addWidget(s.update_install_btn)
        sv.addLayout(actions); v.addWidget(status_panel, 1)

        note = QLabel('Como funciona: o atualizador consulta a API pública do GitHub, baixa o Setup.exe de uma Release e confere o SHA-256 antes de executar. Para publicar uma versão, a Release precisa conter o instalador ZN_Optimizer_Setup_versao.exe e o arquivo SHA256SUMS.txt. A instalação é feita pelo Inno Setup e preserva os dados em %APPDATA%\\ZN.')
        note.setWordWrap(True); note.setStyleSheet('font-size:10px;color:#988BA6;padding:4px'); v.addWidget(note)
        s.update_info = None
        return w

    def save_update_settings(s):
        repo = s.update_repo.text().strip()
        if repo:
            try: updater._repo_name(repo)
            except Exception as exc: return QMessageBox.warning(s, 'GitHub inválido', str(exc))
        save('updates.json', {'repository': repo, 'auto_check': s.update_auto.isChecked()})
        s.update_status.setText('● Configuração salva')
        s.update_status.setStyleSheet('font-size:13px;font-weight:800;color:#45D6A0')

    def auto_check_updates(s):
        cfg = load('updates.json', {'repository': 'ZN-oo/ZN-Optimizer', 'auto_check': True})
        if cfg.get('auto_check') and cfg.get('repository'):
            s.check_updates(False)

    def check_updates(s, show_errors=True):
        repo = s.update_repo.text().strip()
        if not repo:
            s.update_status.setText('● Configure seu repositório GitHub primeiro')
            if show_errors: QMessageBox.information(s, 'Atualizações', 'Informe o repositório público do GitHub no formato usuario/nome-do-repositorio e salve a configuração.')
            return
        try: updater._repo_name(repo)
        except Exception as exc:
            s.update_status.setText('● Repositório inválido')
            if show_errors: QMessageBox.warning(s, 'GitHub inválido', str(exc))
            return
        s.save_update_settings(); s.update_check_btn.setEnabled(False); s.update_install_btn.setEnabled(False)
        s.update_status.setText('● Consultando GitHub Releases...')
        def job():
            try: return {'ok': True, 'data': updater.check_latest(repo, updater.APP_VERSION)}
            except Exception as exc: return {'ok': False, 'error': str(exc)}
        s.run(job, lambda result: s.update_checked(result, show_errors))

    def show_update_not_found(s):
        """Exibe a arte personalizada quando o repositório ainda não tem Release pública."""
        dialog = QDialog(s)
        dialog.setWindowTitle('Atualizações')
        dialog.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint)
        dialog.setAttribute(Qt.WA_TranslucentBackground, False)
        dialog.setFixedSize(599, 172)
        dialog.setStyleSheet('QDialog{background:#090610;border:1px solid #542078;}')

        art = QLabel(dialog)
        art.setGeometry(0, 0, 599, 172)
        pix = QPixmap(resource_path(os.path.join('assets', 'update_not_found.webp')))
        if not pix.isNull():
            art.setPixmap(pix.scaled(599, 172, Qt.IgnoreAspectRatio, Qt.SmoothTransformation))
        else:
            art.setText('Atualizações\\nNão encontrou uma Release pública nesse repositório!')
            art.setAlignment(Qt.AlignCenter)
            art.setStyleSheet('color:#F4F0FA;background:#090610;')

        # Áreas clicáveis alinhadas aos controles que já aparecem na arte.
        close_btn = QPushButton('', dialog)
        close_btn.setGeometry(552, 0, 47, 42)
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.setStyleSheet('QPushButton{background:transparent;border:0;padding:0;} QPushButton:hover{background:rgba(190,80,230,35);border-radius:8px;}')
        close_btn.clicked.connect(dialog.accept)

        ok_btn = QPushButton('', dialog)
        ok_btn.setGeometry(486, 109, 99, 59)
        ok_btn.setCursor(Qt.PointingHandCursor)
        ok_btn.setStyleSheet('QPushButton{background:transparent;border:0;padding:0;} QPushButton:hover{background:rgba(190,80,230,25);border:1px solid rgba(190,80,230,100);border-radius:18px;}')
        ok_btn.clicked.connect(dialog.accept)

        dialog.exec()

    def update_checked(s, result, show_errors=True):
        s.update_check_btn.setEnabled(True)
        if not result or not result.get('ok'):
            message = (result or {}).get('error', 'Não foi possível verificar atualizações.')
            s.update_status.setText('● Falha ao verificar atualizações')
            s.update_status.setStyleSheet('font-size:13px;font-weight:800;color:#FF6B83')
            if show_errors:
                if 'Não encontrei uma Release pública nesse repositório' in message:
                    s.show_update_not_found()
                else:
                    QMessageBox.warning(s, 'Atualizações', message)
            return
        info = result['data']; s.update_info = info
        s.update_latest.setText('Última versão encontrada: ' + str(info.get('latest_version', '—')))
        s.update_notes.setPlainText(info.get('notes') or 'Sem notas de versão.')
        if not info.get('is_update'):
            s.update_status.setText('● Você já está usando a versão mais recente (' + updater.APP_VERSION + ')')
            s.update_status.setStyleSheet('font-size:13px;font-weight:800;color:#45D6A0')
        elif info.get('installable'):
            s.update_status.setText('● Nova versão disponível: ' + str(info.get('latest_version')))
            s.update_status.setStyleSheet('font-size:13px;font-weight:800;color:#D34CDB')
            s.update_install_btn.setEnabled(True)
        else:
            s.update_status.setText('● Nova versão encontrada, mas falta o pacote de segurança')
            s.update_status.setStyleSheet('font-size:13px;font-weight:800;color:#FFB45C')
            s.update_notes.append('\n\n' + str(info.get('warning', '')))
            if show_errors: QMessageBox.information(s, 'Release incompleta', str(info.get('warning', 'A Release não contém os arquivos necessários.')))

    def download_update(s):
        info = s.update_info or {}
        if not info.get('installable'): return
        s.update_install_btn.setEnabled(False); s.update_status.setText('● Baixando e verificando integridade...')
        target_dir = os.path.join(APP, 'updates')
        def job():
            try: return {'ok': True, 'path': updater.download_verified_installer(info, target_dir)}
            except Exception as exc: return {'ok': False, 'error': str(exc)}
        s.run(job, s.update_downloaded)

    def update_downloaded(s, result):
        if not result or not result.get('ok'):
            s.update_status.setText('● Download/validação não concluído')
            s.update_install_btn.setEnabled(bool((s.update_info or {}).get('installable')))
            QMessageBox.warning(s, 'Atualização não instalada', (result or {}).get('error', 'Falha inesperada.'))
            return
        path = result['path']
        answer = QMessageBox.question(s, 'Instalar atualização', 'O instalador foi baixado e a verificação SHA-256 foi aprovada.\n\nO ZN será fechado. O Windows solicitará permissão de administrador para instalar a atualização. Confirme a janela do Controle de Conta de Usuário para continuar. Se a instalação falhar ou a solicitação for cancelada, o ZN tentará reabrir a versão atual. Deseja continuar?')
        if answer != QMessageBox.Yes:
            s.update_status.setText('● Atualização baixada; instalação aguardando sua autorização')
            return
        try:
            updater.launch_installer_after_exit(path, os.getpid())
            s.update_status.setText('● Aguardando autorização do Windows e instalação. Log: %APPDATA%\\ZN\\updates\\zn_update.log')
            QTimer.singleShot(250, QApplication.quit)
        except Exception as exc:
            QMessageBox.warning(s, 'Não foi possível iniciar a instalação', str(exc))
            s.update_install_btn.setEnabled(True)

    # ---- Laboratório de desempenho
    def p_perf(s):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setStyleSheet('QScrollArea{background:transparent;border:none;} QScrollArea::viewport{background:transparent;}')
        w = QWidget(); w.setAttribute(Qt.WA_TranslucentBackground, True); w.setStyleSheet('background:transparent;')
        v = QVBoxLayout(w); v.setContentsMargins(22, 18, 22, 20); v.setSpacing(12)

        intro = QLabel(
            '<b>ZN FPS LAB</b><br>'
            '<span style="color:#B8AEC9">Diagnóstico real do seu PC para descobrir o que limita o jogo. '
            'O ZN não promete FPS que o hardware não consegue entregar.</span>'
        )
        intro.setWordWrap(True); intro.setStyleSheet('font-size:13px;padding:12px;background:#171326;border:1px solid #44265E;border-radius:10px;')
        v.addWidget(intro)

        grid = QGridLayout(); grid.setSpacing(10)
        def metric(caption, initial):
            f = QFrame(); f.setObjectName('panel'); z = QVBoxLayout(f); z.setContentsMargins(14, 10, 14, 10)
            a = QLabel(caption.upper()); a.setStyleSheet('font-size:10px;font-weight:800;color:#A99BB8;letter-spacing:1px')
            b = QLabel(initial); b.setStyleSheet('font-size:23px;font-weight:900;color:#E6B7FF')
            z.addWidget(a); z.addWidget(b); return f, b
        cards = [
            metric('CPU do sistema', '—'),
            metric('RAM em uso', '—'),
            metric('GPU', 'Sem leitura'),
            metric('Temperatura GPU', '—')
        ]
        s.perf_cpu, s.perf_cpu_value = cards[0]
        s.perf_ram, s.perf_ram_value = cards[1]
        s.perf_gpu, s.perf_gpu_value = cards[2]
        s.perf_temp, s.perf_temp_value = cards[3]
        for i, (f, _) in enumerate(cards): grid.addWidget(f, 0, i)
        v.addLayout(grid)

        action_panel = QFrame(); action_panel.setObjectName('panel'); av = QVBoxLayout(action_panel)
        heading = QLabel('ANÁLISE DE GARGALOS'); heading.setStyleSheet('font-weight:900;color:#F1E8F7;letter-spacing:1px')
        av.addWidget(heading)
        s.perf_results = QTextEdit(); s.perf_results.setReadOnly(True); s.perf_results.setMinimumHeight(125)
        s.perf_results.setPlainText('Clique em “Analisar meu PC” para receber recomendações com base nas métricas atuais.')
        av.addWidget(s.perf_results)
        analyze_btn = QPushButton('ANALISAR MEU PC'); analyze_btn.setObjectName('cta'); analyze_btn.clicked.connect(s.analyze_perf)
        av.addWidget(analyze_btn)
        v.addWidget(action_panel)

        settings_panel = QFrame(); settings_panel.setObjectName('panel'); sv = QVBoxLayout(settings_panel)
        st = QLabel('AJUSTES DO WINDOWS'); st.setStyleSheet('font-weight:900;color:#F1E8F7;letter-spacing:1px'); sv.addWidget(st)
        info = QLabel(
            'Abra as configurações oficiais do Windows para revisar opções por jogo. '
            'Em PCs com duas GPUs, escolha “Alto desempenho” para o executável do jogo. '
            'Ative o Modo de Jogo e desative gravação em segundo plano somente se você não usa esse recurso.'
        )
        info.setWordWrap(True); info.setStyleSheet('color:#B8AEC9;font-size:11px'); sv.addWidget(info)
        buttons = QHBoxLayout()
        for label, uri in [
            ('MODO DE JOGO', 'ms-settings:gaming-gamemode'),
            ('GPU POR APLICATIVO', 'ms-settings:display-graphics'),
            ('CAPTURAS', 'ms-settings:gaming-captures')
        ]:
            b = QPushButton(label); b.clicked.connect(lambda _=False, target=uri: s.open_perf_settings(target)); buttons.addWidget(b)
        sv.addLayout(buttons)
        v.addWidget(settings_panel)

        # Catálogo curado: cada item identifica alcance, benefício, limite e fonte.
        verified_panel = QFrame(); verified_panel.setObjectName('panel')
        vv = QVBoxLayout(verified_panel); vv.setContentsMargins(13, 11, 13, 11); vv.setSpacing(8)
        verified_header = QHBoxLayout()
        verified_title = QLabel('OTIMIZAÇÕES PESQUISADAS E VERIFICADAS')
        verified_title.setStyleSheet('font-weight:900;color:#F1E8F7;letter-spacing:1px')
        verified_header.addWidget(verified_title); verified_header.addStretch()
        s.optimization_count = QLabel('Analisando hardware…')
        s.optimization_count.setStyleSheet('font-size:10px;font-weight:800;color:#D8B3E8;background:#211329;border:1px solid #5A2B64;border-radius:8px;padding:5px 8px;')
        verified_header.addWidget(s.optimization_count)
        refresh_catalog = QPushButton('Atualizar lista')
        refresh_catalog.clicked.connect(s.refresh_verified_optimizations)
        verified_header.addWidget(refresh_catalog)
        vv.addLayout(verified_header)
        verified_note = QLabel(
            'A lista combina documentação oficial e pesquisa pública em YouTube/Reddit. '
            '“Documentado” confirma que o recurso existe; “Condicional” significa que o efeito depende do jogo e do hardware. '
            'O ZN não ativa estes ajustes sozinho: abre a tela oficial ou o guia para você revisar.'
        )
        verified_note.setWordWrap(True); verified_note.setStyleSheet('color:#B8AEC9;font-size:10px')
        vv.addWidget(verified_note)
        s.optimization_cards = QVBoxLayout()
        s.optimization_cards.setSpacing(8)
        vv.addLayout(s.optimization_cards)
        v.addWidget(verified_panel)

        # O que ficou de fora e por quê: transparência sobre tweaks populares sem benefício universal.
        excluded_panel = QFrame(); excluded_panel.setObjectName('panel')
        ev = QVBoxLayout(excluded_panel); ev.setContentsMargins(13, 10, 13, 10)
        excluded_title = QLabel('AJUSTES POPULARES QUE O ZN NÃO APLICA')
        excluded_title.setStyleSheet('font-weight:900;color:#F0A5B8;letter-spacing:1px')
        ev.addWidget(excluded_title)
        s.excluded_text = QTextEdit(); s.excluded_text.setReadOnly(True); s.excluded_text.setMaximumHeight(150)
        s.excluded_text.setPlainText('\n'.join(
            f"• {item['title']}: {item['reason']}"
            for item in optimizations.get_excluded_tweaks()
        ))
        ev.addWidget(s.excluded_text)
        v.addWidget(excluded_panel)

        # Fontes sociais: são referências para avaliar ideias, não prova automática.
        community_panel = QFrame(); community_panel.setObjectName('panel')
        sv = QVBoxLayout(community_panel); sv.setContentsMargins(13, 10, 13, 10)
        community_title = QLabel('PESQUISA NA COMUNIDADE · YOUTUBE E REDDIT')
        community_title.setStyleSheet('font-weight:900;color:#F1E8F7;letter-spacing:1px')
        sv.addWidget(community_title)
        community_note = QLabel(
            'Os vídeos e posts abaixo ajudam a encontrar ideias e experiências. '
            'Visualizações, comentários ou um benchmark de um único computador não comprovam ganho universal. '
            'Conteúdo não público, protegido por login ou bloqueado para indexação (por exemplo, alguns posts de redes sociais) '
            'não pôde ser validado e não foi usado como evidência.'
        )
        community_note.setWordWrap(True); community_note.setStyleSheet('font-size:10px;color:#B8AEC9')
        sv.addWidget(community_note)
        s.community_links = QVBoxLayout(); s.community_links.setSpacing(5)
        sv.addLayout(s.community_links)
        v.addWidget(community_panel)

        compare_panel = QFrame(); compare_panel.setObjectName('panel'); cv = QVBoxLayout(compare_panel)
        ct = QLabel('COMPARAR FPS ANTES E DEPOIS'); ct.setStyleSheet('font-weight:900;color:#F1E8F7;letter-spacing:1px'); cv.addWidget(ct)
        note = QLabel('Digite os valores vistos no contador do próprio jogo, usando a mesma cena e as mesmas configurações.')
        note.setWordWrap(True); note.setStyleSheet('color:#B8AEC9;font-size:11px'); cv.addWidget(note)
        row = QHBoxLayout()
        s.perf_before = QLineEdit(); s.perf_before.setPlaceholderText('FPS antes')
        s.perf_after = QLineEdit(); s.perf_after.setPlaceholderText('FPS depois')
        compare = QPushButton('CALCULAR'); compare.clicked.connect(s.compare_fps)
        row.addWidget(s.perf_before); row.addWidget(s.perf_after); row.addWidget(compare); cv.addLayout(row)
        s.perf_compare_result = QLabel('A comparação aparecerá aqui.'); s.perf_compare_result.setStyleSheet('font-weight:800;color:#E6B7FF')
        cv.addWidget(s.perf_compare_result)
        v.addWidget(compare_panel)

        recommendations = QLabel(
            '<b>Boas práticas para testar:</b><br>'
            '• GPU em 95–100%: teste reduzir resolução/escala, ray tracing, sombras e anti-aliasing; '
            'use DLSS, FSR ou XeSS quando o jogo oferecer suporte.<br>'
            '• CPU muito ocupada com GPU pouco usada: reduza distância de visão, NPCs, tráfego e física.<br>'
            '• RAM quase cheia: feche aplicativos pesados que não precisa. Não encerre processos do Windows.<br>'
            '• Atualize drivers pelo site/aplicativo oficial do fabricante. Evite “driver boosters” desconhecidos.<br>'
            '• Não apague cache de jogo nem desative serviços essenciais para tentar ganhar FPS.'
        )
        recommendations.setWordWrap(True); recommendations.setStyleSheet('font-size:11px;color:#C7BED2;padding:12px;background:#171326;border:1px solid #44265E;border-radius:10px;')
        v.addWidget(recommendations)
        s.refresh_verified_optimizations()
        scroll.setWidget(w)
        return scroll

    def refresh_perf_page(s, cpu=None, vm=None, gpu=None):
        if not hasattr(s, 'perf_cpu_value'): return
        cpu = psutil.cpu_percent(interval=None) if cpu is None else cpu
        vm = psutil.virtual_memory() if vm is None else vm
        gpu = s.latest_gpu if gpu is None else gpu
        s.perf_cpu_value.setText(f'{cpu:.0f}%')
        s.perf_ram_value.setText(f'{vm.percent:.0f}% · {vm.available / 2**30:.1f} GB livres')
        if gpu and gpu.get('util') is not None:
            s.perf_gpu_value.setText(f"{gpu['util']:.0f}% (NVIDIA)")
        else:
            s.perf_gpu_value.setText('Sensor indisponível')
        if gpu and gpu.get('temp') is not None:
            s.perf_temp_value.setText(f"{gpu['temp']:.0f} °C")
        else:
            s.perf_temp_value.setText('Sem leitura')

    def analyze_perf(s):
        vm = psutil.virtual_memory()
        snapshot = {
            'cpu_percent': psutil.cpu_percent(interval=None),
            'ram_percent': vm.percent,
            'ram_available_gb': vm.available / 2**30,
            'gpu': s.latest_gpu
        }
        tips = performance.diagnose(snapshot)
        s.perf_results.setPlainText('\n\n'.join('• ' + tip for tip in tips))
        s.refresh_perf_page(snapshot['cpu_percent'], vm, s.latest_gpu)

    def compare_fps(s):
        try:
            before = float(s.perf_before.text().strip().replace(',', '.'))
            after = float(s.perf_after.text().strip().replace(',', '.'))
            if before <= 0 or after < 0: raise ValueError
        except ValueError:
            QMessageBox.information(s, 'Comparar FPS', 'Digite dois valores numéricos válidos. O FPS “antes” deve ser maior que zero.')
            return
        delta = after - before
        pct = delta / before * 100
        word = 'aumento' if delta > 0 else 'queda' if delta < 0 else 'sem mudança'
        s.perf_compare_result.setText(f'{word.capitalize()}: {delta:+.1f} FPS ({pct:+.1f}%).')

    def open_perf_settings(s, uri):
        try:
            if sys.platform != 'win32': raise OSError('Disponível somente no Windows.')
            os.startfile(uri)
        except Exception as exc:
            QMessageBox.warning(s, 'Configurações do Windows', f'Não foi possível abrir essa tela automaticamente. Abra-a manualmente nas Configurações do Windows.\n\n{exc}')

    def is_windows_11(s):
        try:
            return sys.platform == 'win32' and sys.getwindowsversion().build >= 22000
        except Exception:
            return False

    def open_optimization_link(s, url):
        if url:
            QDesktopServices.openUrl(QUrl(str(url)))

    def open_optimization_action(s, item):
        target = item.get('settings_uri')
        if target:
            s.open_perf_settings(target)
        else:
            s.open_optimization_link(item.get('source_url'))

    def refresh_verified_optimizations(s):
        if not hasattr(s, 'optimization_cards'):
            return
        while s.optimization_cards.count():
            child = s.optimization_cards.takeAt(0)
            widget = child.widget()
            if widget:
                widget.deleteLater()

        hw = getattr(s, 'hw', None)
        items = optimizations.get_recommendations(hw, windows11=s.is_windows_11())
        vendors = []
        if hw:
            vendors = [str(x) for x in hw.get('gpus', [])]
        s.optimization_count.setText(f'{len(items)} recomendações · ' + (', '.join(vendors[:2]) if vendors else 'GPU ainda não identificada'))

        for item in items:
            card = QFrame(); card.setObjectName('panel')
            layout = QVBoxLayout(card); layout.setContentsMargins(11, 9, 11, 9); layout.setSpacing(5)
            header = QHBoxLayout()
            title = QLabel(item['title'])
            title.setStyleSheet('font-size:12px;font-weight:900;color:#F4E8F7;background:transparent')
            header.addWidget(title, 1)
            level_color = '#45D6A0' if item['level'] == 'DOCUMENTADO' else '#E8C16A'
            tag = QLabel(f"{item['level']} · {item['category']}")
            tag.setStyleSheet(f'font-size:9px;font-weight:900;color:{level_color};background:#17101D;border:1px solid #53304E;border-radius:7px;padding:4px 6px')
            header.addWidget(tag)
            layout.addLayout(header)

            applies = QLabel('Aplica-se a: ' + item['applies'])
            applies.setWordWrap(True); applies.setStyleSheet('font-size:10px;color:#BBAAC5;background:transparent')
            layout.addWidget(applies)

            effect = QLabel('Benefício esperado: ' + item['effect'])
            effect.setWordWrap(True); effect.setStyleSheet('font-size:10px;color:#D8CEDD;background:transparent')
            layout.addWidget(effect)

            tradeoff = QLabel('Limite / cuidado: ' + item['tradeoff'])
            tradeoff.setWordWrap(True); tradeoff.setStyleSheet('font-size:10px;color:#E5B6C3;background:transparent')
            layout.addWidget(tradeoff)

            validation = QLabel('Validação: ' + item['validation'])
            validation.setWordWrap(True); validation.setStyleSheet('font-size:9px;color:#A99AAF;background:transparent')
            layout.addWidget(validation)

            buttons = QHBoxLayout()
            action = QPushButton(item.get('action_label') or 'Abrir guia')
            action.setObjectName('ctaP')
            action.clicked.connect(lambda _=False, data=item: s.open_optimization_action(data))
            buttons.addWidget(action)
            source_links = item.get('source_links') or [{'label': item['source_label'], 'url': item['source_url']}]
            for source_link in source_links:
                source = QPushButton('Fonte: ' + source_link['label'])
                source.clicked.connect(lambda _=False, url=source_link['url']: s.open_optimization_link(url))
                buttons.addWidget(source)
            buttons.addStretch()
            layout.addLayout(buttons)
            s.optimization_cards.addWidget(card)

        if not items:
            empty = QLabel('Nenhuma recomendação disponível para o hardware atual.')
            empty.setStyleSheet('color:#B8AEC9;font-size:11px')
            s.optimization_cards.addWidget(empty)

        while s.community_links.count():
            child = s.community_links.takeAt(0)
            widget = child.widget()
            if widget:
                widget.deleteLater()
        for source in optimizations.get_community_sources():
            row = QHBoxLayout()
            button = QPushButton(f"{source['platform']} · {source['title']}")
            button.setObjectName('fav')
            button.setMinimumHeight(32)
            button.clicked.connect(lambda _=False, url=source['url']: s.open_optimization_link(url))
            note = QLabel(source['note'])
            note.setWordWrap(True)
            note.setStyleSheet('font-size:9px;color:#A99AAF;background:transparent')
            row.addWidget(button, 2)
            row.addWidget(note, 5)
            container = QWidget()
            container.setLayout(row)
            s.community_links.addWidget(container)


    # ---- Dashboard
    def p_dash(s):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll.setStyleSheet('QScrollArea{background:transparent;border:none;} QScrollArea::viewport{background:transparent;}')
        scroll.viewport().setAutoFillBackground(False)

        w = QWidget()
        w.setAttribute(Qt.WA_TranslucentBackground, True)
        w.setStyleSheet('background:transparent;')
        v = QVBoxLayout(w)
        v.setContentsMargins(17, 15, 17, 16)
        v.setSpacing(12)

        # Banner principal no mesmo estilo da referência.
        s.dash_hero = Hero()
        s.dash_hero.setFixedHeight(176)
        s.dash_hero.setMinimumWidth(650)
        v.addWidget(s.dash_hero)

        # Saúde geral à esquerda e cartões compactos de telemetria à direita.
        metrics_row = QHBoxLayout()
        metrics_row.setSpacing(11)

        health_panel = QFrame()
        health_panel.setObjectName('panel')
        health_panel.setMinimumWidth(215)
        health_panel.setMaximumWidth(255)
        health_layout = QVBoxLayout(health_panel)
        health_layout.setContentsMargins(8, 8, 8, 8)
        health_layout.setSpacing(2)
        s.dash_health = Gauge(span=270, start=225, cap='Saúde do PC')
        s.dash_health.setMinimumSize(190, 225)
        s.dash_health.setMaximumHeight(245)
        health_layout.addWidget(s.dash_health, 1)
        s.dash_health_note = QLabel('Indicador estimado com base em CPU, RAM, disco e armazenamento.')
        s.dash_health_note.setWordWrap(True)
        s.dash_health_note.setAlignment(Qt.AlignCenter)
        s.dash_health_note.setStyleSheet('font-size:9px;color:#A99AAF;background:transparent;padding:0 5px 5px;')
        health_layout.addWidget(s.dash_health_note)
        metrics_row.addWidget(health_panel, 1)

        grid = QGridLayout()
        grid.setHorizontalSpacing(9)
        grid.setVerticalSpacing(9)
        for col in range(5):
            grid.setColumnStretch(col, 1)

        s.dash_cpu = Tile('CPU', '▥', True, 100)
        s.dash_gpu = Tile('GPU', '▤', True, 100)
        s.dash_ram = Tile('RAM', '🧩', True, 100)
        s.dash_disk = Tile('Disco (C:)', '▰', True, 100)
        s.dash_games = Tile('Jogos na biblioteca', '🎮', False)
        s.dash_cpu_temp = Tile('Temp. da CPU', '🌡', False)
        s.dash_gpu_temp = Tile('Temp. da GPU', '🌡', False)
        s.dash_network = Tile('Internet', '▥', True, 200)
        s.dash_temp_files = Tile('Arquivos temp.', '🧹', False)

        for tile in (s.dash_cpu, s.dash_gpu, s.dash_ram, s.dash_disk, s.dash_games,
                     s.dash_cpu_temp, s.dash_gpu_temp, s.dash_network, s.dash_temp_files):
            tile.setMinimumHeight(126)
            tile.setMinimumWidth(112)

        grid.addWidget(s.dash_cpu, 0, 0)
        grid.addWidget(s.dash_gpu, 0, 1)
        grid.addWidget(s.dash_ram, 0, 2)
        grid.addWidget(s.dash_disk, 0, 3)
        grid.addWidget(s.dash_games, 0, 4)
        grid.addWidget(s.dash_cpu_temp, 1, 0)
        grid.addWidget(s.dash_gpu_temp, 1, 1)
        grid.addWidget(s.dash_network, 1, 2, 1, 2)
        grid.addWidget(s.dash_temp_files, 1, 4)
        metrics_row.addLayout(grid, 5)
        v.addLayout(metrics_row)

        # Ações principais em botões grandes.
        actions = QHBoxLayout()
        actions.setSpacing(11)
        optimize = bigbtn('OTIMIZAR MEU PC', 'Análise completa e recomendações', '🚀', 'cta', s.smart)
        optimize.setMinimumHeight(92)
        optimize.setMinimumWidth(280)
        game = bigbtn('GAME BOOSTER', 'Potencialize seus jogos', '🎮', 'ctaP', lambda: s.go(2))
        game.setMinimumHeight(92)
        game.setMinimumWidth(240)
        actions.addWidget(optimize, 3)
        actions.addWidget(game, 2)
        v.addLayout(actions)

        # Rodapé visual: espaço em disco, histórico de CPU e jogos favoritos.
        bottom = QHBoxLayout()
        bottom.setSpacing(11)

        disk_panel = QFrame()
        disk_panel.setObjectName('panel')
        disk_layout = QVBoxLayout(disk_panel)
        disk_layout.setContentsMargins(12, 9, 12, 8)
        disk_title = QLabel('ESPAÇO EM DISCO')
        disk_title.setStyleSheet('font-size:11px;font-weight:900;color:#EDE3F1;background:transparent;')
        disk_layout.addWidget(disk_title)
        disk_detail = QHBoxLayout()
        s.dash_disk_gauge = Gauge(span=300, start=210, cap='')
        s.dash_disk_gauge.setFixedSize(145, 125)
        disk_detail.addWidget(s.dash_disk_gauge)
        s.dash_disk_text = QLabel('Usado: —\nLivre: —')
        s.dash_disk_text.setStyleSheet('font-size:10px;color:#D4C6D8;background:transparent;')
        s.dash_disk_text.setWordWrap(True)
        disk_detail.addWidget(s.dash_disk_text, 1)
        disk_layout.addLayout(disk_detail, 1)
        bottom.addWidget(disk_panel, 2)

        cpu_panel = QFrame()
        cpu_panel.setObjectName('panel')
        cpu_layout = QVBoxLayout(cpu_panel)
        cpu_layout.setContentsMargins(12, 9, 12, 8)
        cpu_title = QLabel('ATIVIDADE DA CPU · TEMPO REAL')
        cpu_title.setStyleSheet('font-size:11px;font-weight:900;color:#EDE3F1;background:transparent;')
        cpu_layout.addWidget(cpu_title)
        s.dash_bars = Bars()
        s.dash_bars.setMinimumHeight(100)
        s.dash_bars.setMaximumHeight(135)
        cpu_layout.addWidget(s.dash_bars, 1)
        s.dash_cpu_caption = QLabel('Amostras recentes · atualização a cada segundo')
        s.dash_cpu_caption.setStyleSheet('font-size:9px;color:#A99AAF;background:transparent;')
        cpu_layout.addWidget(s.dash_cpu_caption)
        bottom.addWidget(cpu_panel, 3)

        favorites_panel = QFrame()
        favorites_panel.setObjectName('panel')
        favorites_layout = QVBoxLayout(favorites_panel)
        favorites_layout.setContentsMargins(12, 9, 12, 8)
        favorites_heading = QHBoxLayout()
        favorites_title = QLabel('SEUS JOGOS FAVORITOS')
        favorites_title.setStyleSheet('font-size:11px;font-weight:900;color:#EDE3F1;background:transparent;')
        favorites_heading.addWidget(favorites_title)
        favorites_heading.addStretch()
        view_all = QPushButton('Ver todos →')
        view_all.setFlat(True)
        view_all.setStyleSheet('color:#D64BEA;background:transparent;border:0;padding:2px 4px;font-size:10px;')
        view_all.clicked.connect(lambda: s.go(2))
        favorites_heading.addWidget(view_all)
        favorites_layout.addLayout(favorites_heading)
        favorite_row = QHBoxLayout()
        favorite_row.setSpacing(6)
        s.dash_favorite_buttons = []
        state_favorites = load('state.json', {}).get('favorite_games', [])
        available_games = {game.get('name') for game in s.lib if game.get('name')}
        favorite_names = [name for name in state_favorites if name in available_games]
        if not favorite_names:
            preferred = ('FiveM', 'Free Fire (emulador)', 'GTA V', 'Valorant', 'Roblox')
            favorite_names = [name for name in preferred if name in available_games]
        if not favorite_names:
            favorite_names = sorted(available_games)[:5]
        favorites_title.setText('SEUS JOGOS FAVORITOS' if state_favorites else 'JOGOS EM DESTAQUE')
        favorites = [(name, FAV.get(name, (name[:2].upper(), name))[0]) for name in favorite_names[:5]]
        for name, mark in favorites:
            button = QPushButton(f'{mark}\n{name}')
            button.setObjectName('fav')
            button.setMinimumHeight(75)
            button.setMinimumWidth(58)
            button.setCursor(Qt.PointingHandCursor)
            button.setStyleSheet('QPushButton#fav{font-size:10px;color:#EDE5F1;background:#17101C;border:1px solid #482044;border-radius:10px;padding:5px;} QPushButton#fav:hover{background:#32102D;border:1px solid #D62C8B;}')
            button.clicked.connect(lambda _=False, game_name=name: s.open_game(game_name, game_name in ('FiveM', 'Free Fire (emulador)')))
            favorite_row.addWidget(button, 1)
            s.dash_favorite_buttons.append(button)
        favorites_layout.addLayout(favorite_row)
        bottom.addWidget(favorites_panel, 4)

        v.addLayout(bottom)
        v.addStretch(1)
        scroll.setWidget(w)
        return scroll

    def set_hw(s, h):
        s.hw = h
        if h and hasattr(s, 'sys_details'):
            s.sys_details['cpu'].setText(h.get('cpu') or 'Não identificado')
            s.sys_details['gpu'].setText(', '.join(h.get('gpus') or []) or 'Não detectada')
        if hasattr(s, 'optimization_cards'): s.refresh_verified_optimizations()
        if h and hasattr(s, 'dash_hero'): s.upd_dash(psutil.disk_usage(SYSDRIVE))

    def got_tmp(s, items): s.tmp = sum(i[2] for i in items or []); s.upd_dash(psutil.disk_usage(SYSDRIVE)) if hasattr(s, 'dash_health') else None
    def got_gpu(s, g):
        s._busy.discard('g'); g = g or {}; s.latest_gpu = g if g else None
        u, t = g.get('util'), g.get('temp')
        if hasattr(s, 'sys_details'):
            if u is not None and t is not None: s.sys_details['gpu'].setText(f'{u:.0f}% · {t:.0f}°C (NVIDIA)')
            elif u is not None: s.sys_details['gpu'].setText(f'{u:.0f}% (NVIDIA)')
            else: s.sys_details['gpu'].setText('Sensor não disponível')
        if hasattr(s, 'dash_health'): s.upd_dash(psutil.disk_usage(SYSDRIVE))

    def got_ping(s, r):
        s._busy.discard('p'); s.ping = r
        if hasattr(s, 'sys_details'):
            if r is False: s.sys_details['network'].setText('Verificando...')
            elif r is None: s.sys_details['network'].setText('Sem conexão')
            else: s.sys_details['network'].setText(f'Conectado · {r:.0f} ms')
        if hasattr(s, 'dash_health'): s.upd_dash(psutil.disk_usage(SYSDRIVE))

    def health(s, du):
        sc, why = 100, []
        def pen(n, t):
            nonlocal sc; sc -= n; why.append(f'-{n}: {t}')
        ram = psutil.virtual_memory().percent; cpu = sum(s.cpuh) / len(s.cpuh) if s.cpuh else 0
        if ram > 90: pen(20, f'RAM em {ram:.0f}%')
        elif ram > 80: pen(10, f'RAM em {ram:.0f}%')
        if du and du.percent > 90: pen(20, f'disco do sistema em {du.percent:.0f}%')
        elif du and du.percent > 80: pen(10, f'disco do sistema em {du.percent:.0f}%')
        if cpu > 90: pen(15, f'CPU média em {cpu:.0f}%')
        elif cpu > 75: pen(8, f'CPU média em {cpu:.0f}%')
        if s.tmp and s.tmp > 5 * 2**30: pen(10, f'{fmt(s.tmp)} em arquivos temporários')
        elif s.tmp and s.tmp > 2**30: pen(4, f'{fmt(s.tmp)} em arquivos temporários')
        if s.hw and s.hw['disks'] and not any(d['type'] == 'SSD' for d in s.hw['disks']): pen(5, 'nenhum SSD detectado')
        return max(sc, 0), why
    def upd_dash(s, du):
        vm = psutil.virtual_memory()
        cpu = s.cpuh[-1] if s.cpuh else psutil.cpu_percent(interval=None)
        freq = cpu_ghz()
        gpu = s.latest_gpu if isinstance(s.latest_gpu, dict) else {}
        if hasattr(s, 'dash_hero'):
            cpu_name = (s.hw or {}).get('cpu') or platform.processor() or 'CPU não identificada'
            gpu_names = ', '.join((s.hw or {}).get('gpus') or []) or 'GPU não identificada'
            ram_gb = vm.total / 2**30
            tier_name = TIER.get((s.hw or {}).get('tier'), 'não classificado')
            s.dash_hero.info = f"{cpu_name[:42]}  •  {gpu_names[:46]}  •  {ram_gb:.1f} GB RAM  •  PC classe {tier_name}"
            s.dash_hero.update()
            if hasattr(s, 'dash_cpu'):
                s.dash_cpu.set(f'{cpu:.0f}%', f'{freq:.2f} GHz' if freq else 'Frequência N/D', push=cpu)
                gpu_util = gpu.get('util')
                s.dash_gpu.set(f'{gpu_util:.0f}%' if gpu_util is not None else 'N/D',
                               'NVIDIA · uso da placa' if gpu_util is not None else 'Sensor indisponível',
                               push=gpu_util)
                s.dash_ram.set(f'{vm.percent:.0f}%', f'{vm.used / 2**30:.1f} / {vm.total / 2**30:.1f} GB', push=vm.percent)
                s.dash_games.set(str(len(s.lib)), 'perfis disponíveis')
                s.dash_cpu_temp.set('N/D', 'Sensor de CPU não disponível')
                gpu_temp = gpu.get('temp')
                s.dash_gpu_temp.set(f'{gpu_temp:.0f}°C' if gpu_temp is not None else 'N/D',
                                    'Sensor NVIDIA' if gpu_temp is not None else 'Sensor indisponível')
                if isinstance(s.ping, (int, float)) and not isinstance(s.ping, bool):
                    s.dash_network.set('Conectado', f'{s.ping:.0f} ms · teste TCP', push=s.ping, color='#45D483')
                elif s.ping is False:
                    s.dash_network.set('Verificando…', 'Teste de conexão em andamento', push=None)
                else:
                    s.dash_network.set('Sem leitura', 'Teste de conexão indisponível', push=None)
                s.dash_temp_files.set(fmt(s.tmp) if s.tmp is not None else 'Analisando…',
                                      'arquivos temporários e caches')
            score, reasons = s.health(du)
            status = 'Excelente' if score >= 85 else 'Bom' if score >= 70 else 'Atenção' if score >= 50 else 'Crítico'
            color = '#45D483' if score >= 85 else '#D7CF47' if score >= 70 else '#F0A13A' if score >= 50 else '#EF4968'
            s.dash_health.set(score, f'{score}%', status, color)
            if reasons:
                s.dash_health_note.setText('Indicador estimado · ' + reasons[0].replace('-20: ', '').replace('-15: ', '').replace('-10: ', '').replace('-8: ', '').replace('-5: ', '').replace('-4: ', ''))
            else:
                s.dash_health_note.setText('Indicador estimado · nenhum alerta importante nas métricas atuais.')
            if du:
                s.dash_disk.set(f'{du.percent:.0f}%', f'{du.used / 2**30:.0f} / {du.total / 2**30:.0f} GB', push=du.percent)
                s.dash_disk_gauge.set(du.percent, f'{du.percent:.0f}%')
                s.dash_disk_text.setText(f'Usado: {du.used / 2**30:.0f} GB\nLivre: {du.free / 2**30:.0f} GB')
            if hasattr(s, 'sys_details'):
                s.sys_details['os'].setText(platform.system() + ' ' + platform.release())
                up = max(0, int(time.time() - psutil.boot_time()))
                days, rem = divmod(up, 86400)
                s.sys_details['uptime'].setText(f'{days}d {rem // 3600}h')
                s.sys_details['cpu'].setText(s.hw['cpu'] if s.hw else platform.processor() or 'Não identificado')
                if s.hw:
                    s.sys_details['gpu'].setText(', '.join(s.hw.get('gpus') or []) or 'Não detectada')
                s.sys_details['network'].setText(f'Conectado · {s.ping:.0f} ms' if isinstance(s.ping, (int, float)) else 'Sem leitura')

    def open_game(s, name, gen=False):
        s.go(2); s.q.clear(); s.search('')
        for i, g in enumerate(s.shown):
            if g['name'] == name: s.gl.setCurrentRow(i); break
        if gen: s.gen()

    def smart(s): s.run(cleaner.scan, s.after_smart)
    def show_scan_complete(s, summary):
        # Janela própria do ZN Optimizer para substituir a MessageBox padrão do Windows.
        dlg = QDialog(s); dlg.setWindowTitle('ZN Optimizer · Análise concluída')
        dlg.setModal(True); dlg.setFixedSize(500, 475)
        dlg.setStyleSheet('''
            QDialog { background:#100D1C; border:1px solid #8735A8; border-radius:18px; }
            QLabel { background:transparent; color:#F5F0FA; }
            QLabel#eyebrow { color:#D45BEA; font-size:10px; font-weight:800; letter-spacing:2px; }
            QLabel#headline { color:#FFFFFF; font-size:24px; font-weight:900; }
            QLabel#body { color:#D2C9DE; font-size:13px; }
            QLabel#notice { color:#BEB2CB; font-size:11px; }
            QPushButton { color:white; font-weight:800; border:0; border-radius:10px; padding:11px 32px;
                background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #E51D55,stop:1 #9226D5); }
            QPushButton:hover { border:1px solid #F5B6FF; }
        ''')
        outer = QVBoxLayout(dlg); outer.setContentsMargins(28, 22, 28, 22); outer.setSpacing(8)
        art = QLabel(); art.setAlignment(Qt.AlignCenter); art.setFixedHeight(166)
        art_path = resource_path(os.path.join('assets', 'analysis_complete.png'))
        pm = QPixmap(art_path)
        if not pm.isNull(): art.setPixmap(pm.scaled(166, 166, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        else: art.setText('✓')
        outer.addWidget(art)
        eyebrow = QLabel('ZN OPTIMIZER  /  VERIFICAÇÃO DO SISTEMA'); eyebrow.setObjectName('eyebrow'); eyebrow.setAlignment(Qt.AlignCenter)
        outer.addWidget(eyebrow)
        headline = QLabel('Análise concluída!'); headline.setObjectName('headline'); headline.setAlignment(Qt.AlignCenter)
        outer.addWidget(headline)
        body = QLabel(summary); body.setObjectName('body'); body.setAlignment(Qt.AlignCenter); body.setWordWrap(True)
        body.setMinimumHeight(70); outer.addWidget(body)
        notice = QLabel('Nada foi alterado nesta etapa. Revise os itens encontrados na aba Limpeza antes de decidir o que remover.')
        notice.setObjectName('notice'); notice.setAlignment(Qt.AlignCenter); notice.setWordWrap(True); outer.addWidget(notice)
        outer.addSpacing(8)
        btn = QPushButton('ENTENDI'); btn.setCursor(Qt.PointingHandCursor); btn.clicked.connect(dlg.accept)
        outer.addWidget(btn, alignment=Qt.AlignCenter)
        dlg.exec()

    def after_smart(s, items):
        s.fill(items); m = psutil.virtual_memory(); tot = sum(i[2] for i in s.items)
        msg = [f'Arquivos temporários/cache: {fmt(tot)} liberáveis.', f'RAM livre: {fmt(m.available)} de {fmt(m.total)}.']
        if s.hw and not any(d['type'] == 'SSD' for d in s.hw['disks']): msg.append('Nenhum SSD detectado: um SSD é a melhoria de maior impacto.')
        s.show_scan_complete('\n'.join(msg)); s.go(1)

    # ---- Limpeza
    def p_clean(s):
        w, v = page('Limpeza'); r = QHBoxLayout()
        a = QPushButton('Analisar'); a.clicked.connect(s.scan); c = QPushButton('Limpar selecionados'); c.setObjectName('cta'); c.clicked.connect(s.clean)
        r.addWidget(a); r.addWidget(c); v.addLayout(r); s.cl = QLabel('Clique em Analisar. Você revisa tudo antes de apagar.'); v.addWidget(s.cl)
        s.tbl = QTableWidget(0, 4); s.tbl.setHorizontalHeaderLabels(['', 'Categoria', 'Local', 'Tamanho']); s.tbl.verticalHeader().setVisible(False)
        s.tbl.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch); s.tbl.setColumnWidth(0, 30); s.tbl.setColumnWidth(1, 140)
        v.addWidget(s.tbl); return w
    def scan(s): s.cl.setText('Analisando...'); s.run(cleaner.scan, s.fill)
    def fill(s, items):
        s.items = sorted(items or [], key=lambda x: -x[2]); s.tmp = sum(i[2] for i in s.items); T = s.tbl; T.setRowCount(len(s.items))
        for r, (c, p, z) in enumerate(s.items):
            k = QTableWidgetItem(); k.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled); k.setCheckState(Qt.Checked); T.setItem(r, 0, k)
            for j, t in enumerate((c, p, fmt(z)), 1): T.setItem(r, j, QTableWidgetItem(t))
        s.cl.setText(f'{len(s.items)} itens · {fmt(sum(i[2] for i in s.items))} podem ser liberados')
    def clean(s):
        sel = [s.items[r][1] for r in range(s.tbl.rowCount()) if s.tbl.item(r, 0).checkState() == Qt.Checked]
        if sel and QMessageBox.question(s, 'Confirmar', f'Excluir {len(sel)} itens? São arquivos temporários/cache e não podem ser recuperados.') == QMessageBox.Yes:
            s.run(lambda: cleaner.delete(sel), s.cleaned)
    def cleaned(s, r):
        f, n = r or (0, 0); st = load('state.json', {}); st['last'] = time.strftime('%d/%m/%Y %H:%M') + f' — limpeza: {fmt(f)} liberados'
        save('state.json', st); QMessageBox.information(s, 'Limpeza', f'{fmt(f)} liberados. {n} item(ns) em uso foram ignorados.'); s.scan()

    # ---- Game Booster
    def p_game(s):
        w = QWidget()
        w.setAttribute(Qt.WA_TranslucentBackground, True)
        w.setStyleSheet('background:transparent;')
        root = QVBoxLayout(w)
        root.setContentsMargins(20, 18, 20, 18)
        root.setSpacing(12)

        heading = QHBoxLayout()
        title_col = QVBoxLayout()
        title = QLabel('BIBLIOTECA DE JOGOS')
        title.setObjectName('h1')
        subtitle = QLabel('Encontre seu jogo, veja o que combina com seu PC e escolha os ajustes.')
        subtitle.setStyleSheet('font-size:11px;color:#B9AABD;background:transparent;')
        title_col.addWidget(title)
        title_col.addWidget(subtitle)
        heading.addLayout(title_col, 1)
        s.game_count = QLabel('Carregando biblioteca...')
        s.game_count.setStyleSheet('font-size:11px;font-weight:800;color:#E5B3E8;background:#160D19;border:1px solid #58214D;border-radius:10px;padding:8px 12px;')
        heading.addWidget(s.game_count)
        root.addLayout(heading)

        content = QHBoxLayout()
        content.setSpacing(14)

        library_panel = QFrame()
        library_panel.setObjectName('panel')
        library_panel.setMinimumWidth(330)
        library_panel.setMaximumWidth(430)
        library_layout = QVBoxLayout(library_panel)
        library_layout.setContentsMargins(13, 13, 13, 13)
        library_layout.setSpacing(9)

        library_title = QLabel('🔎  ENCONTRE SEU JOGO')
        library_title.setStyleSheet('font-size:13px;font-weight:900;letter-spacing:1px;color:#F4E5F6;background:transparent;')
        library_layout.addWidget(library_title)

        s.q = QLineEdit()
        s.q.setPlaceholderText('Digite nome, apelido ou executável...')
        s.q.setClearButtonEnabled(True)
        s.q.setMinimumHeight(42)
        s.q.textChanged.connect(s.search)
        library_layout.addWidget(s.q)

        filter_row = QHBoxLayout()
        filter_label = QLabel('Mostrar:')
        filter_label.setStyleSheet('font-size:10px;color:#C3B2C9;background:transparent;')
        filter_row.addWidget(filter_label)
        s.game_filter = QComboBox()
        s.game_filter.addItems(['Todos os jogos', 'Em execução', 'Perfil dedicado', 'Emuladores', 'Favoritos'])
        s.game_filter.currentIndexChanged.connect(lambda _=0: s.search(s.q.text()))
        filter_row.addWidget(s.game_filter, 1)
        library_layout.addLayout(filter_row)

        chips_title = QLabel('BUSCA RÁPIDA')
        chips_title.setStyleSheet('font-size:9px;font-weight:900;letter-spacing:1px;color:#987D9F;background:transparent;')
        library_layout.addWidget(chips_title)
        chips = QHBoxLayout()
        chips.setSpacing(5)
        for caption in ('FiveM', 'Free Fire', 'Valorant', 'GTA V'):
            chip = QPushButton(caption)
            chip.setObjectName('fav')
            chip.setMinimumHeight(30)
            chip.setStyleSheet('font-size:10px;padding:4px 7px;background:#160D19;border:1px solid #512044;border-radius:8px;')
            chip.clicked.connect(lambda _=False, text=caption: s.q.setText(text))
            chips.addWidget(chip)
        library_layout.addLayout(chips)

        s.gl = QListWidget()
        s.gl.setObjectName('gameLibrary')
        s.gl.setMinimumHeight(260)
        s.gl.setSpacing(4)
        s.gl.setWordWrap(True)
        s.gl.setAlternatingRowColors(False)
        s.gl.setStyleSheet('QListWidget#gameLibrary{background:#0A0810;border:1px solid #3B1A38;border-radius:11px;padding:6px;} QListWidget#gameLibrary::item{padding:9px 8px;border:1px solid transparent;border-radius:8px;color:#EDE4F1;} QListWidget#gameLibrary::item:hover{background:#251226;border:1px solid #72335F;} QListWidget#gameLibrary::item:selected{background:#50145F;border:1px solid #CE4ACB;color:#FFFFFF;}')
        s.gl.currentRowChanged.connect(s.pick)
        library_layout.addWidget(s.gl, 1)

        library_footer = QHBoxLayout()
        s.game_library_hint = QLabel('Selecione um jogo para ver o perfil.')
        s.game_library_hint.setStyleSheet('font-size:10px;color:#A997B1;background:transparent;')
        s.game_library_hint.setWordWrap(True)
        library_footer.addWidget(s.game_library_hint, 1)
        s.game_favorite_btn = QPushButton('☆ Favoritar')
        s.game_favorite_btn.setObjectName('fav')
        s.game_favorite_btn.setEnabled(False)
        s.game_favorite_btn.clicked.connect(s.toggle_game_favorite)
        library_footer.addWidget(s.game_favorite_btn)
        library_layout.addLayout(library_footer)

        add_row = QHBoxLayout()
        add_row.addStretch()
        add_game_btn = QPushButton('+  Adicionar jogo (.exe)')
        add_game_btn.setObjectName('ctaP')
        add_game_btn.setMinimumHeight(40)
        add_game_btn.clicked.connect(s.add_game)
        add_row.addWidget(add_game_btn)
        library_layout.addLayout(add_row)
        content.addWidget(library_panel, 2)

        profile_panel = QFrame()
        profile_panel.setObjectName('panel')
        profile_layout = QVBoxLayout(profile_panel)
        profile_layout.setContentsMargins(15, 14, 15, 14)
        profile_layout.setSpacing(9)

        profile_header = QHBoxLayout()
        profile_titles = QVBoxLayout()
        profile_title = QLabel('PERFIL DO JOGO')
        profile_title.setStyleSheet('font-size:13px;font-weight:900;letter-spacing:1px;color:#F4E5F6;background:transparent;')
        s.game_selected_name = QLabel('Escolha um jogo na biblioteca')
        s.game_selected_name.setStyleSheet('font-size:18px;font-weight:900;color:#FFFFFF;background:transparent;')
        s.game_selected_meta = QLabel('O perfil será adaptado ao hardware detectado.')
        s.game_selected_meta.setStyleSheet('font-size:10px;color:#B9AABD;background:transparent;')
        s.game_selected_meta.setWordWrap(True)
        profile_titles.addWidget(profile_title)
        profile_titles.addWidget(s.game_selected_name)
        profile_titles.addWidget(s.game_selected_meta)
        profile_header.addLayout(profile_titles, 1)
        s.game_selected_badge = QLabel('AGUARDANDO')
        s.game_selected_badge.setStyleSheet('font-size:9px;font-weight:900;color:#DDA8EF;background:#28122D;border:1px solid #7D3684;border-radius:8px;padding:6px 9px;')
        profile_header.addWidget(s.game_selected_badge, 0, Qt.AlignTop)
        profile_layout.addLayout(profile_header)

        config_row = QHBoxLayout()
        mode_col = QVBoxLayout()
        mode_caption = QLabel('ESTILO DE OTIMIZAÇÃO')
        mode_caption.setStyleSheet('font-size:9px;font-weight:900;letter-spacing:1px;color:#A98FB1;background:transparent;')
        mode_col.addWidget(mode_caption)
        s.mode = QComboBox()
        s.mode.addItems(['Modo Seguro', 'Modo Equilibrado', 'Modo Desempenho'])
        s.mode.setCurrentIndex(1)
        s.mode.setMinimumHeight(39)
        mode_col.addWidget(s.mode)
        config_row.addLayout(mode_col, 1)
        s.game_generate_btn = QPushButton('⚡  Gerar perfil para meu PC')
        s.game_generate_btn.setObjectName('cta')
        s.game_generate_btn.setMinimumHeight(48)
        s.game_generate_btn.setCursor(Qt.PointingHandCursor)
        s.game_generate_btn.clicked.connect(s.gen)
        config_row.addWidget(s.game_generate_btn, 1)
        profile_layout.addLayout(config_row)

        result_title = QLabel('ANÁLISE E AJUSTES RECOMENDADOS')
        result_title.setStyleSheet('font-size:10px;font-weight:900;letter-spacing:1px;color:#C9B4D2;background:transparent;')
        profile_layout.addWidget(result_title)
        s.out = QTextEdit()
        s.out.setObjectName('gameProfileOutput')
        s.out.setReadOnly(True)
        s.out.setMinimumHeight(185)
        s.out.setPlaceholderText('Selecione um jogo e clique em “Gerar perfil para meu PC”. A análise de gargalos e as recomendações aparecerão aqui.')
        profile_layout.addWidget(s.out, 1)

        actions_title = QLabel('O QUE SERÁ ALTERADO?  •  MARQUE APENAS O QUE AUTORIZA')
        actions_title.setStyleSheet('font-size:9px;font-weight:900;letter-spacing:.5px;color:#C9B4D2;background:transparent;')
        profile_layout.addWidget(actions_title)
        s.al = QListWidget()
        s.al.setObjectName('gameActions')
        s.al.setMaximumHeight(145)
        s.al.setWordWrap(True)
        s.al.setStyleSheet('QListWidget#gameActions{background:#0A0810;border:1px solid #3B1A38;border-radius:10px;padding:5px;} QListWidget#gameActions::item{padding:7px;color:#E8DCEB;} QListWidget#gameActions::item:selected{background:#50145F;}')
        profile_layout.addWidget(s.al)

        action_row = QHBoxLayout()
        ap = QPushButton('✓  Aplicar selecionados')
        ap.setObjectName('cta')
        ap.clicked.connect(s.apply)
        un = QPushButton('↶  Desfazer alterações')
        un.setObjectName('ctaR')
        un.clicked.connect(lambda: QMessageBox.information(s, 'Restaurar', optimizer.restore()))
        action_row.addWidget(ap, 1)
        action_row.addWidget(un, 1)
        profile_layout.addLayout(action_row)

        s.auto = QCheckBox('Modo Jogo automático: aplica energia + prioridade ao abrir e restaura ao fechar')
        s.auto.toggled.connect(s.set_auto)
        profile_layout.addWidget(s.auto)
        content.addWidget(profile_panel, 3)
        root.addLayout(content, 1)

        s.search('')
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll.setWidget(w)
        return scroll

    def search(s, text):
        query = (text or '').strip().lower()
        previous = s.cur()
        previous_name = previous.get('name') if previous else None
        try:
            running_names = optimizer.running_names()
        except Exception:
            running_names = set()
        state = load('state.json', {})
        favorites = set(state.get('favorite_games', []))
        filter_index = s.game_filter.currentIndex() if hasattr(s, 'game_filter') else 0
        matches = []
        for game in s.lib:
            name = str(game.get('name', ''))
            aliases = game.get('aliases', []) or []
            executables = game.get('exe', []) or []
            haystack = ' '.join([name, *map(str, aliases), *map(str, executables)]).lower()
            if query and query not in haystack:
                continue
            is_running = optimizer.is_running(game, running_names)
            if filter_index == 1 and not is_running:
                continue
            if filter_index == 2 and not game.get('settings'):
                continue
            if filter_index == 3 and not game.get('emulator'):
                continue
            if filter_index == 4 and name not in favorites:
                continue
            matches.append((game, is_running))
        matches.sort(key=lambda pair: (not pair[1], pair[0].get('name', '').casefold()))
        s.shown = [item[0] for item in matches]
        s.gl.blockSignals(True)
        s.gl.clear()
        for game, is_running in matches:
            name = game.get('name', 'Jogo sem nome')
            tags = []
            if is_running:
                tags.append('● EM EXECUÇÃO')
            if game.get('emulator'):
                tags.append('EMULADOR')
            elif game.get('settings'):
                tags.append('PERFIL')
            if name in favorites:
                tags.append('★')
            label = name + ('   ·   ' + '  '.join(tags) if tags else '')
            item = QListWidgetItem(label)
            item.setData(Qt.UserRole, name)
            exe_list = ', '.join(game.get('exe', []) or [])
            item.setToolTip(f'{name}\nExecutáveis: {exe_list or "não informado"}')
            item.setForeground(QBrush(QColor('#48E39A' if is_running else '#EDE4F1')))
            s.gl.addItem(item)
        s.gl.blockSignals(False)

        running_count = sum(1 for _, running in matches if running)
        s.game_count.setText(f'{len(matches)} jogo(s)  •  {running_count} em execução')
        s.game_library_hint.setText('Nenhum resultado. Tente outro nome ou selecione “Todos os jogos”.' if not matches else 'Clique em um jogo para ver informações e gerar seu perfil.')
        selected_row = next((i for i, game in enumerate(s.shown) if game.get('name') == previous_name), 0 if s.shown else -1)
        if selected_row >= 0:
            s.gl.setCurrentRow(selected_row)
        else:
            s.pick(-1)

    def cur(s):
        row = s.gl.currentRow()
        return s.shown[row] if 0 <= row < len(s.shown) else None

    def pick(s, _):
        game = s.cur()
        if not game:
            s.game_selected_name.setText('Nenhum jogo encontrado')
            s.game_selected_meta.setText('Altere a pesquisa ou o filtro para continuar.')
            s.game_selected_badge.setText('SEM RESULTADOS')
            s.game_favorite_btn.setText('☆ Favoritar')
            s.game_favorite_btn.setEnabled(False)
            s.auto.blockSignals(True)
            s.auto.setChecked(False)
            s.auto.blockSignals(False)
            return
        state = load('state.json', {})
        favorites = set(state.get('favorite_games', []))
        is_running = optimizer.is_running(game, optimizer.running_names())
        tags = []
        if is_running: tags.append('Em execução')
        if game.get('emulator'): tags.append('Emulador')
        if game.get('settings'): tags.append('Perfil dedicado')
        else: tags.append('Perfil genérico conservador')
        self_name = game.get('name', 'Jogo')
        s.game_selected_name.setText(self_name)
        s.game_selected_meta.setText('  •  '.join(tags) + '  •  ' + ', '.join(game.get('exe', []) or ['executável não informado']))
        s.game_selected_badge.setText('EM EXECUÇÃO' if is_running else ('FAVORITO' if self_name in favorites else 'PRONTO'))
        s.game_favorite_btn.setText('★ Favorito' if self_name in favorites else '☆ Favoritar')
        s.game_favorite_btn.setEnabled(True)
        s.auto.blockSignals(True)
        s.auto.setChecked(self_name in state.get('auto', {}))
        s.auto.blockSignals(False)

    def toggle_game_favorite(s):
        game = s.cur()
        if not game:
            return
        state = load('state.json', {})
        favorites = set(state.get('favorite_games', []))
        name = game.get('name')
        if name in favorites:
            favorites.remove(name)
        else:
            favorites.add(name)
        state['favorite_games'] = sorted(favorites)
        save('state.json', state)
        s.search(s.q.text())

    def add_game(s):
        f, _ = QFileDialog.getOpenFileName(s, 'Escolha o executável do jogo', '', 'Executável (*.exe)')
        if f:
            n = os.path.splitext(os.path.basename(f))[0]; cf = os.path.join(APP, 'games', 'custom.json'); import json
            try: d = json.load(open(cf, encoding='utf-8'))
            except Exception: d = []
            exe = os.path.basename(f)
            if not any(exe.lower() in [x.lower() for x in e.get('exe', [])] for e in d): d.append({'name': n, 'aliases': [], 'exe': [exe]})
            json.dump(d, open(cf, 'w', encoding='utf-8'), ensure_ascii=False)
            s.lib = optimizer.library(); s.search(s.q.text())
    def gen(s):
        g = s.cur()
        if not g: return QMessageBox.information(s, 'Jogo', 'Selecione um jogo na lista.')
        if not s.hw: return QMessageBox.information(s, 'Hardware', 'Ainda detectando o hardware. Tente em instantes.')
        pl = optimizer.plan(s.hw, g, MODES[s.mode.currentIndex()])
        h = f"<h3>{g['name']} — PC {TIER[s.hw['tier']]} · qualidade-alvo: {pl['level']}</h3>"
        h += '<p>Perfil específico do jogo.</p>' if g.get('settings') else '<p>Sem perfil específico: usando perfil genérico conservador.</p>'
        h += '<b>Gargalos / observações</b><ul>' + ''.join(f'<li>{html.escape(x)}</li>' for x in pl['bottlenecks']) + '</ul>'
        h += '<b>Ajustes recomendados (configure dentro do jogo/emulador)</b><ul>' + ''.join(f'<li>{html.escape(str(k))}: {html.escape(str(v))}</li>' for k, v in pl['settings'].items()) + '</ul>'
        h += '<p style="color:#A0A0AD">Baseado em regras e no seu hardware. Não é garantia de aumento de FPS.</p>'
        s.out.setHtml(h); s.al.clear()
        for i in pl['actions']:
            a = optimizer.ACTIONS[i]; it = QListWidgetItem(f"{a['title']} — {a['why']} Efeito: {a['risk']}")
            it.setData(Qt.UserRole, i); it.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled); it.setCheckState(Qt.Checked); s.al.addItem(it)
    def apply(s):
        g = s.cur(); ids = [s.al.item(i).data(Qt.UserRole) for i in range(s.al.count()) if s.al.item(i).checkState() == Qt.Checked]
        if g and ids and QMessageBox.question(s, 'Confirmar', 'Aplicar as alterações marcadas? As configurações anteriores serão salvas para desfazer.') == QMessageBox.Yes:
            QMessageBox.information(s, 'Aplicado', '\n'.join(optimizer.apply(g, ids)))
    def set_auto(s, on):
        g = s.cur(); st = load('state.json', {}); a = st.setdefault('auto', {})
        if not g:
            s.auto.blockSignals(True); s.auto.setChecked(False); s.auto.blockSignals(False); return QMessageBox.information(s, 'Jogo', 'Selecione um jogo na lista primeiro.')
        if on: a[g['name']] = MODES[s.mode.currentIndex()]
        else: a.pop(g['name'], None)
        save('state.json', st)
    def watch(s):
        auto = load('state.json', {}).get('auto', {})
        if not auto or not s.hw: return
        names = optimizer.running_names(); live = next((g for g in s.lib if g['name'] in auto and optimizer.is_running(g, names)), None)
        if live and not s.active:
            acts = [a for a in optimizer.plan(s.hw, live, auto[live['name']])['actions'] if a != 'cache']  # respeita o modo; nunca apaga cache sozinho
            if acts: optimizer.apply(live, acts); s.active = True
        elif live: optimizer.boost_new(live)
        elif s.active: optimizer.restore(); s.active = False

    # ---- Processos
    def p_proc(s):
        w, v = page('Processos'); s.pt = QTableWidget(0, 4); s.pt.setHorizontalHeaderLabels(['Processo', 'PID', 'CPU %', 'RAM']); s.pt.verticalHeader().setVisible(False)
        s.pt.setSelectionBehavior(QTableWidget.SelectRows); s.pt.setEditTriggers(QTableWidget.NoEditTriggers)
        s.pt.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch); v.addWidget(s.pt)
        k = QPushButton('Finalizar selecionado'); k.clicked.connect(s.kill); v.addWidget(k); return w
    def refresh_proc(s):
        rows = [(i['name'] or '?', i['pid'], i['cpu_percent'] or 0, i['memory_info'].rss) for i in
                (p.info for p in psutil.process_iter(['name', 'pid', 'cpu_percent', 'memory_info'])) if i['memory_info']]
        rows = sorted(rows, key=lambda r: -r[3])[:40]; s.pt.setRowCount(len(rows))
        for r, (n, pid, c, m) in enumerate(rows):
            for j, t in enumerate((n, str(pid), f'{c:.0f}', fmt(m))): s.pt.setItem(r, j, QTableWidgetItem(t))
    def kill(s):
        r = s.pt.currentRow()
        if r < 0: return
        n, pid = s.pt.item(r, 0).text(), int(s.pt.item(r, 1).text())
        if n.lower() in PROTECT or pid == os.getpid(): return QMessageBox.warning(s, 'Protegido', f'{n} é essencial e não pode ser finalizado aqui.')
        if QMessageBox.question(s, 'Confirmar', f'Finalizar {n} (PID {pid})? Dados não salvos serão perdidos.') == QMessageBox.Yes:
            try: psutil.Process(pid).terminate()
            except Exception as e: QMessageBox.warning(s, 'Erro', str(e))
            s.refresh_proc()

    # ---- Papel de parede
    def p_wall(s):
        w, v = page('Papel de parede'); s.wp = None
        v.addWidget(QLabel('<b>FUNDO DO APLICATIVO</b> — a imagem aparece atrás dos painéis do ZN Optimizer. A configuração fica salva ao fechar e abrir novamente.'))
        ab = QPushButton('Escolher imagem para o fundo do ZN...'); ab.setObjectName('cta'); ab.clicked.connect(s.bg_pick); v.addWidget(ab)
        s.dim = QSlider(Qt.Horizontal); s.dim.setRange(0, 90); s.dim.setValue(load('state.json', {}).get('bg_dim', 35)); s.dim.valueChanged.connect(s.bg_dim)
        v.addWidget(QLabel('Escurecimento da imagem (menos = imagem mais visível):')); v.addWidget(s.dim)
        rb = QPushButton('Remover fundo do ZN'); rb.clicked.connect(s.bg_remove); v.addWidget(rb); v.addSpacing(16)
        v.addWidget(QLabel('<b>PAPEL DE PAREDE DO WINDOWS</b> — altera o fundo da área de trabalho, fora da janela do ZN.'))
        s.wpv = QLabel('Papel de parede atual'); s.wpv.setObjectName('card'); s.wpv.setAlignment(Qt.AlignCenter); s.wpv.setMinimumHeight(190)
        cur = wallpaper.current()
        if cur and os.path.isfile(cur):
            pm = QPixmap(cur)
            if not pm.isNull(): s.wpv.setPixmap(pm.scaled(340, 180, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        v.addWidget(s.wpv)
        pk = QPushButton('Escolher imagem...'); pk.clicked.connect(s.wall_pick)
        s.wst = QComboBox(); s.wst.addItems(list(wallpaper.STYLES))
        r = QHBoxLayout(); r.addWidget(pk); r.addWidget(QLabel('Ajuste:')); r.addWidget(s.wst); v.addLayout(r)
        ap = QPushButton('Aplicar como papel de parede do Windows'); ap.clicked.connect(s.wall_apply); v.addWidget(ap)
        rs = QPushButton('Restaurar o papel de parede original do Windows'); rs.clicked.connect(s.wall_restore); v.addWidget(rs)
        v.addStretch(); return w
    def wall_pick(s):
        f, _ = QFileDialog.getOpenFileName(s, 'Escolha uma imagem', '', 'Imagens (*.png *.jpg *.jpeg *.bmp *.webp *.gif)')
        if not f: return
        pm = QPixmap(f)
        if pm.isNull(): return QMessageBox.warning(s, 'Imagem', 'Não foi possível abrir essa imagem.')
        s.wp = f; s.wpv.setPixmap(pm.scaled(340, 180, Qt.KeepAspectRatio, Qt.SmoothTransformation))
    def wall_apply(s):
        if not s.wp: return QMessageBox.information(s, 'Papel de parede', 'Escolha uma imagem primeiro.')
        try:
            wallpaper.apply(s.wp, s.wst.currentText()); st = load('state.json', {})
            st['last'] = time.strftime('%d/%m/%Y %H:%M') + ' — papel de parede trocado'; save('state.json', st)
            QMessageBox.information(s, 'Papel de parede', 'Aplicado! O seu papel de parede original foi guardado para restaurar.')
        except Exception as e: QMessageBox.warning(s, 'Erro', str(e))
    def wall_restore(s):
        try: QMessageBox.information(s, 'Papel de parede', wallpaper.restore())
        except Exception as e: QMessageBox.warning(s, 'Erro', str(e))
    def bg_pick(s):
        f, _ = QFileDialog.getOpenFileName(s, 'Escolha a imagem de fundo do ZN', '', 'Imagens (*.png *.jpg *.jpeg *.bmp *.webp *.gif)')
        if not f: return
        try:
            d = os.path.join(APP, 'wallpapers'); os.makedirs(d, exist_ok=True)
            dest = os.path.join(d, 'appbg.jpg'); temp = dest + '.tmp.jpg'; img = QImage(f)
            if img.isNull() or not img.save(temp, 'JPG', 92): raise ValueError('Não foi possível abrir ou salvar essa imagem.')
            os.replace(temp, dest)
            st = load('state.json', {}); st['app_bg'] = dest; st['bg_dim'] = s.dim.value(); save('state.json', st)
            s.root.set_bg(dest, s.dim.value())
            if s.root.pm is None: raise ValueError('A imagem foi salva, mas o aplicativo não conseguiu carregá-la como fundo.')
            QMessageBox.information(s, 'Fundo do aplicativo', 'Papel de parede aplicado ao ZN Optimizer e salvo para as próximas inicializações.')
        except Exception as e: QMessageBox.warning(s, 'Erro', str(e))
    def bg_dim(s, v):
        s.root.dim = int(v); s.root.update(); st = load('state.json', {}); st['bg_dim'] = int(v); save('state.json', st)
    def bg_remove(s):
        st = load('state.json', {}); st.pop('app_bg', None); st['bg_dim'] = 0; save('state.json', st); s.root.set_bg(None, 0)
        QMessageBox.information(s, 'Fundo do aplicativo', 'Imagem de fundo removida. O ZN voltou ao fundo padrão.')

    def closeEvent(s, e):
        s.t.stop()
        for w in s._ws: w.wait(2500)  # espera tarefas em andamento terminarem
        e.accept()

    def tick(s):
        s.n += 1; cpu = psutil.cpu_percent(); vm = psutil.virtual_memory(); s.cpuh.append(cpu); fg = cpu_ghz(); du = None
        if hasattr(s, 'top_cpu'): s.top_cpu.setText(f'{cpu:.0f}%')
        if hasattr(s, 'top_ram'): s.top_ram.setText(f'{vm.percent:.0f}%')
        if hasattr(s, 'top_uptime'):
            up = max(0, int(time.time() - psutil.boot_time())); days, rem = divmod(up, 86400); s.top_uptime.setText(f'{days}d {rem // 3600}h')
        try:
            du = psutil.disk_usage(SYSDRIVE); io = psutil.disk_io_counters(); now = time.time(); rate = 0
            if io:
                tot = io.read_bytes + io.write_bytes
                if s._io: rate = (tot - s._io[1]) / max(now - s._io[0], .1) / 1e6
                s._io = (now, tot)
        except Exception: pass
        if hasattr(s, 'dash_bars'): s.dash_bars.push(cpu)
        if s.n % 5 == 1 and 'g' not in s._busy: s._busy.add('g'); s.run(hardware.gpu_stats, s.got_gpu)
        if s.n % 10 == 1 and 'p' not in s._busy: s._busy.add('p'); s.run(hardware.latency, s.got_ping)
        if s.n % 5 == 1: s.upd_dash(du)
        if s.pages.currentIndex() == 7: s.refresh_perf_page(cpu, vm, s.latest_gpu)
        if s.n % 3 == 0:
            s.watch()
            if s.pages.currentIndex() == 3: s.refresh_proc()

if __name__ == '__main__':
    a = QApplication(sys.argv); a.setStyleSheet(QSS); w = App(); w.show(); sys.exit(a.exec())
