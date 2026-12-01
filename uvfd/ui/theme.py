# -*- coding: utf-8 -*-
"""Colours, fonts and the one stylesheet. Industrial HMI look, dark or light.

Every colour lives in a palette below; code reads them as `th.NAME` at the
moment it paints or builds, so `apply("light")` followed by rebuilding the
window switches the whole program.
"""

from __future__ import annotations

from PySide6.QtGui import QColor, QFont, QFontDatabase

DARK = {
    "BG": "#0A0E13", "SURFACE": "#11171F", "SURFACE2": "#161E28", "RAISED": "#1C2632", "HOVER": "#223042",
    "BORDER": "#222D3B", "BORDER_SOFT": "#1A2330", "BORDER_HI": "#2E3D50", "RADIO_BORDER": "#3A4A5E",
    "TEXT": "#E8EEF6", "MUTED": "#9AA7B8", "FAINT": "#7A889B",
    "ACCENT": "#2BD4BD", "ACCENT_DIM": "#1A7F72", "ACCENT_HI": "#46E3CE", "ACCENT_DEEP": "#1F8F80",
    "ON_ACCENT": "#04211D",
    "BLUE": "#4EA1FF", "AMBER": "#F7B23B", "GREEN": "#3FDC8F", "VIOLET": "#A88BFF",
    "RED": "#F2546A", "RED_DIM": "#7A2633", "RED_HI": "#FF6B80", "RED_PRESS": "#D9425A", "RED_DEEP": "#B53A4C",
    "ON_RED": "#2A0309", "ON_RED_DIM": "#3B1219",
    "RUN_BG": "#0F2A27", "RUN_BORDER": "#1E5B53", "RUN_HOVER": "#133631",
    "DANGER_HOVER": "#2A1218", "UPD_BG": "#2A2210", "UPD_BORDER": "#6A5418", "UPD_HOVER": "#3A2E12",
    "SELECT": "#18324A", "ALT_ROW": "#131A23", "KNOB": "#F4F7FB", "TOGGLE_OFF": "#1C2632",
}

LIGHT = {
    "BG": "#EDF0F4", "SURFACE": "#FFFFFF", "SURFACE2": "#F4F6F9", "RAISED": "#E8ECF1", "HOVER": "#DCE3EB",
    "BORDER": "#D2D9E2", "BORDER_SOFT": "#E1E6ED", "BORDER_HI": "#AEB9C7", "RADIO_BORDER": "#A7B3C2",
    "TEXT": "#14202E", "MUTED": "#566476", "FAINT": "#7E8B9C",
    "ACCENT": "#0B8F7E", "ACCENT_DIM": "#8FD3C9", "ACCENT_HI": "#0A7D6E", "ACCENT_DEEP": "#0A7366",
    "ON_ACCENT": "#FFFFFF",
    "BLUE": "#1E6FD0", "AMBER": "#B26F0E", "GREEN": "#17955A", "VIOLET": "#6E4FD0",
    "RED": "#D33A52", "RED_DIM": "#F2C4CC", "RED_HI": "#E04B62", "RED_PRESS": "#B82E45", "RED_DEEP": "#A8293E",
    "ON_RED": "#FFFFFF", "ON_RED_DIM": "#A85E6B",
    "RUN_BG": "#E4F4F1", "RUN_BORDER": "#9DD6CC", "RUN_HOVER": "#D3EDE8",
    "DANGER_HOVER": "#FCE9EC", "UPD_BG": "#FDF2DC", "UPD_BORDER": "#E2BE73", "UPD_HOVER": "#FAE8C2",
    "SELECT": "#D5E6FA", "ALT_ROW": "#F7F9FB", "KNOB": "#FFFFFF", "TOGGLE_OFF": "#C7D0DB",
}

PALETTES = {"dark": DARK, "light": LIGHT}

# filled in by apply(); listed here so editors and linters know them
BG = SURFACE = SURFACE2 = RAISED = HOVER = BORDER = BORDER_SOFT = BORDER_HI = RADIO_BORDER = ""
TEXT = MUTED = FAINT = ACCENT = ACCENT_DIM = ACCENT_HI = ACCENT_DEEP = ON_ACCENT = ""
BLUE = AMBER = GREEN = VIOLET = RED = RED_DIM = RED_HI = RED_PRESS = RED_DEEP = ON_RED = ON_RED_DIM = ""
RUN_BG = RUN_BORDER = RUN_HOVER = DANGER_HOVER = UPD_BG = UPD_BORDER = UPD_HOVER = ""
SELECT = ALT_ROW = KNOB = TOGGLE_OFF = ""
SERIES: list[str] = []
_NAME = "dark"


def apply(name: str) -> str:
    """Switch the module's colours to palette `name` ("dark" / "light"). Returns the name used."""
    global _NAME
    _NAME = name if name in PALETTES else "dark"
    globals().update(PALETTES[_NAME])
    SERIES[:] = [ACCENT, BLUE, AMBER, VIOLET]
    return _NAME


def name() -> str:
    return _NAME


apply("dark")


def apply_app(app) -> None:
    """Palette + stylesheet of the running QApplication for the current colours."""
    from PySide6.QtGui import QPalette
    pal = app.palette()
    for role, col in ((QPalette.Text, TEXT), (QPalette.WindowText, TEXT), (QPalette.HighlightedText, TEXT),
                      (QPalette.Highlight, SELECT), (QPalette.Base, SURFACE), (QPalette.Window, BG),
                      (QPalette.AlternateBase, ALT_ROW), (QPalette.Button, RAISED), (QPalette.ButtonText, TEXT),
                      (QPalette.ToolTipBase, RAISED), (QPalette.ToolTipText, TEXT), (QPalette.PlaceholderText, FAINT)):
        pal.setColor(role, qc(col))
    app.setPalette(pal)
    app.setStyleSheet(stylesheet())


def rgba(hex_: str, alpha: int) -> str:
    """CSS colour for stylesheets: rgba(r, g, b, a)."""
    c = QColor(hex_)
    return "rgba(%d,%d,%d,%d)" % (c.red(), c.green(), c.blue(), alpha)


def qc(hex_: str, alpha: int | None = None) -> QColor:
    c = QColor(hex_)
    if alpha is not None:
        c.setAlpha(alpha)
    return c


_FAMILY = "Segoe UI"
_DISPLAY = "Segoe UI"


def init_fonts() -> None:
    global _FAMILY, _DISPLAY
    fams = set(QFontDatabase.families())
    for f in ("Segoe UI Variable Text", "Segoe UI"):
        if f in fams:
            _FAMILY = f
            break
    for f in ("Segoe UI Variable Display", "Segoe UI Semibold", "Segoe UI"):
        if f in fams:
            _DISPLAY = f
            break


def font(size: float = 10, weight: int = 400, display: bool = False, tabular: bool = False) -> QFont:
    f = QFont(_DISPLAY if display else _FAMILY)
    f.setPointSizeF(size)
    f.setWeight(QFont.Weight(weight))
    if tabular:
        try:
            f.setFeature(QFont.Tag("tnum"), 1)
        except Exception:                       # older Qt - fine without
            pass
    f.setHintingPreference(QFont.HintingPreference.PreferNoHinting)
    return f


_ARROW = _ARROW_DIS = _CHECK = ""


def _make_arrows() -> None:
    """Combo box arrows as small PNGs - a stylesheet cannot draw a triangle."""
    global _ARROW, _ARROW_DIS, _CHECK
    import tempfile
    from pathlib import Path
    from PySide6.QtCore import QPointF, Qt
    from PySide6.QtGui import QPainter, QPen, QPixmap
    d = Path(tempfile.gettempdir()) / "uvfd_ui"
    d.mkdir(exist_ok=True)
    for fn, col in (("arrow_%s.png" % _NAME, MUTED), ("arrow_dis_%s.png" % _NAME, FAINT)):
        pm = QPixmap(20, 20)
        pm.fill(Qt.transparent)
        p = QPainter(pm)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QPen(QColor(col), 2.4, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        p.drawPolyline([QPointF(4, 7.5), QPointF(10, 13.5), QPointF(16, 7.5)])
        p.end()
        pm.save(str(d / fn))
    pm = QPixmap(32, 32)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    p.setPen(QPen(QColor(ON_ACCENT), 4.2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.drawPolyline([QPointF(8, 16.5), QPointF(13.5, 22), QPointF(24, 10.5)])
    p.end()
    pm.save(str(d / ("check_%s.png" % _NAME)))
    _CHECK = (d / ("check_%s.png" % _NAME)).as_posix()
    _ARROW = (d / ("arrow_%s.png" % _NAME)).as_posix()
    _ARROW_DIS = (d / ("arrow_dis_%s.png" % _NAME)).as_posix()


def stylesheet() -> str:
    _make_arrows()
    return f"""
* {{ outline: 0; }}
QWidget {{ background: transparent; color: {TEXT}; }}
QMainWindow, QDialog, #Root {{ background: {BG}; }}
QToolTip {{ background: {RAISED}; color: {TEXT}; border: 1px solid {BORDER}; padding: 6px 8px; border-radius: 6px; }}

#TopBar {{ background: {SURFACE}; border-bottom: 1px solid {BORDER_SOFT}; }}
#Card {{ background: {SURFACE}; border: 1px solid {BORDER_SOFT}; border-radius: 14px; }}
#CardTitle {{ color: {MUTED}; font-size: 8.5pt; font-weight: 600; letter-spacing: 1px; }}
#Muted {{ color: {MUTED}; }}
#Faint {{ color: {FAINT}; }}
#Brand {{ font-size: 15pt; font-weight: 700; letter-spacing: 0.5px; }}
#BrandSub {{ color: {MUTED}; font-size: 8.5pt; }}
#Sep {{ background: {BORDER}; max-width: 1px; min-width: 1px; }}

QPushButton {{
  background: {RAISED}; border: 1px solid {BORDER}; border-radius: 9px;
  padding: 7px 14px; color: {TEXT}; font-weight: 600;
}}
QPushButton:hover {{ background: {HOVER}; border-color: {BORDER_HI}; }}
QPushButton:pressed {{ background: {SURFACE2}; }}
QPushButton:disabled {{ color: {FAINT}; background: {SURFACE2}; border-color: {BORDER_SOFT}; }}
QPushButton[kind="primary"] {{ background: {ACCENT}; color: {ON_ACCENT}; border: 1px solid {ACCENT}; }}
QPushButton[kind="primary"]:hover {{ background: {ACCENT_HI}; border-color: {ACCENT_HI}; }}
QPushButton[kind="primary"]:disabled {{ background: {SURFACE2}; color: {FAINT}; border-color: {BORDER}; }}
QPushButton[kind="ghost"] {{ background: transparent; border: 1px solid transparent; color: {MUTED}; padding: 6px 10px; }}
QPushButton[kind="ghost"]:hover {{ background: {RAISED}; color: {TEXT}; }}
QPushButton[kind="ghost"]:checked {{ background: {RAISED}; color: {TEXT}; border-color: {BORDER}; }}
QPushButton[kind="nav"] {{ background: {SURFACE2}; border: 1px solid {BORDER}; padding: 8px 12px; }}
QPushButton[kind="nav"]:hover {{ background: {HOVER}; }}
QPushButton[kind="run"] {{
  background: {RUN_BG}; border: 1px solid {RUN_BORDER}; color: {ACCENT}; font-size: 11pt; font-weight: 700;
  padding: 12px 10px; border-radius: 12px;
}}
QPushButton[kind="run"]:hover {{ background: {RUN_HOVER}; border-color: {ACCENT}; }}
QPushButton[kind="run"]:disabled {{ background: {SURFACE2}; color: {FAINT}; border-color: {BORDER_SOFT}; }}
QPushButton[kind="run"][active="true"] {{ background: {ACCENT}; color: {ON_ACCENT}; border-color: {ACCENT}; }}
QPushButton[kind="stop"] {{
  background: {RED}; border: 1px solid {RED}; color: {ON_RED}; font-size: 13pt; font-weight: 800;
  padding: 14px 10px; border-radius: 12px; letter-spacing: 2px;
}}
QPushButton[kind="stop"]:hover {{ background: {RED_HI}; border-color: {RED_HI}; }}
QPushButton[kind="stop"]:pressed {{ background: {RED_PRESS}; }}
QPushButton[kind="stop"]:disabled {{ background: {RED_DIM}; color: {ON_RED_DIM}; border-color: {RED_DIM}; }}
QPushButton[kind="small"] {{ padding: 5px 10px; font-weight: 600; font-size: 9pt; border-radius: 7px; }}
QPushButton[kind="chip"] {{
  padding: 4px 10px; border-radius: 13px; font-size: 9pt; font-weight: 600;
  background: {SURFACE2}; border: 1px solid {BORDER}; color: {MUTED};
}}
QPushButton[kind="chip"]:hover {{ color: {TEXT}; border-color: {BLUE}; }}
QPushButton[kind="lang"] {{ padding: 4px 8px; border-radius: 7px; font-size: 8.5pt; font-weight: 700;
  background: transparent; border: 1px solid transparent; color: {FAINT}; }}
QPushButton[kind="lang"]:checked {{ background: {RAISED}; color: {TEXT}; border-color: {BORDER}; }}
QPushButton[kind="danger"] {{ background: transparent; border: 1px solid {RED_DIM}; color: {RED}; padding: 5px 10px; font-size: 9pt; border-radius: 7px; }}
QPushButton[kind="danger"]:hover {{ background: {DANGER_HOVER}; border-color: {RED}; }}
QPushButton[kind="danger"]:disabled {{ color: {FAINT}; border-color: {BORDER_SOFT}; }}
QPushButton[kind="update"] {{ background: {UPD_BG}; border: 1px solid {UPD_BORDER}; color: {AMBER}; padding: 6px 12px; }}
QPushButton[kind="update"]:hover {{ background: {UPD_HOVER}; }}
QPushButton[kind="rec"] {{
  background: transparent; border: 2px solid {RED}; color: {RED}; padding: 4px 12px; border-radius: 7px;
  font-size: 9pt; font-weight: 800; letter-spacing: 1px;
}}
QPushButton[kind="rec"]:hover {{ background: {rgba(RED, 30)}; }}
QPushButton[kind="rec"]:disabled {{ border-color: {BORDER}; color: {FAINT}; }}
QPushButton[kind="rec"][active="true"] {{ background: {RED}; color: #FFFFFF; }}
QPushButton[kind="rec"][active="true"]:hover {{ background: {RED_HI}; border-color: {RED_HI}; }}

QComboBox, QLineEdit, QSpinBox, QDoubleSpinBox {{
  background: {SURFACE2}; border: 1px solid {BORDER}; border-radius: 8px; padding: 6px 9px;
  selection-background-color: {ACCENT_DIM}; selection-color: {TEXT}; min-height: 18px;
}}
QComboBox:hover, QLineEdit:hover, QSpinBox:hover, QDoubleSpinBox:hover {{ border-color: {BORDER_HI}; }}
QComboBox:focus, QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus {{ border-color: {ACCENT}; }}
QComboBox:disabled, QLineEdit:disabled, QSpinBox:disabled, QDoubleSpinBox:disabled {{ color: {FAINT}; }}
QComboBox::drop-down {{ border: 0; width: 24px; }}
QComboBox::down-arrow {{ image: url("{_ARROW}"); width: 10px; height: 10px; margin-right: 8px; }}
QComboBox::down-arrow:disabled {{ image: url("{_ARROW_DIS}"); }}
QComboBox QAbstractItemView {{ background: {RAISED}; border: 1px solid {BORDER}; border-radius: 8px;
  padding: 4px; selection-background-color: {HOVER}; outline: 0; }}
QSpinBox::up-button, QSpinBox::down-button, QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {{ width: 0; border: 0; }}
QLineEdit[kind="search"] {{ padding-left: 6px; border-radius: 10px; background: {SURFACE2}; font-size: 10.5pt; }}

QSlider::groove:horizontal {{ height: 6px; background: {RAISED}; border-radius: 3px; }}
QSlider::sub-page:horizontal {{ background: {BLUE}; border-radius: 3px; }}
QSlider::handle:horizontal {{ background: {TEXT}; width: 18px; height: 18px; margin: -7px 0; border-radius: 9px;
  border: 3px solid {BLUE}; }}
QSlider::handle:horizontal:disabled {{ border-color: {FAINT}; background: {MUTED}; }}
QSlider::sub-page:horizontal:disabled {{ background: {FAINT}; }}

QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: {RAISED}; border-radius: 4px; min-height: 30px; }}
QScrollBar::handle:vertical:hover {{ background: {HOVER}; }}
QScrollBar::add-line, QScrollBar::sub-line {{ height: 0; width: 0; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}
QScrollBar:horizontal {{ background: transparent; height: 10px; margin: 2px; }}
QScrollBar::handle:horizontal {{ background: {RAISED}; border-radius: 4px; min-width: 30px; }}

QTableView, QTreeView, QListView {{
  background: {SURFACE}; border: 1px solid {BORDER_SOFT}; border-radius: 12px;
  gridline-color: transparent; selection-background-color: {SELECT};
  alternate-background-color: {ALT_ROW};
}}
QTableView::item, QTreeView::item {{ padding: 4px 6px; border: 0; }}
QTableView::item:selected, QTreeView::item:selected {{ background: {SELECT}; }}
QHeaderView {{ background: transparent; }}
QHeaderView::section {{ background: {SURFACE}; color: {MUTED}; border: 0; border-bottom: 1px solid {BORDER};
  padding: 8px 6px; font-weight: 600; font-size: 8.5pt; }}
QTableCornerButton::section {{ background: {SURFACE}; border: 0; }}

QListWidget#Nav {{ background: transparent; border: 0; padding: 0; }}
QListWidget#Nav::item {{ padding: 8px 10px; border-radius: 8px; margin: 1px 0; color: {MUTED}; }}
QListWidget#Nav::item:hover {{ background: {SURFACE2}; color: {TEXT}; }}
QListWidget#Nav::item:selected {{ background: {RAISED}; color: {TEXT}; }}

QProgressBar {{ background: {RAISED}; border: 0; border-radius: 4px; height: 8px; text-align: center; color: transparent; }}
QProgressBar::chunk {{ background: {ACCENT}; border-radius: 4px; }}

QCheckBox {{ spacing: 8px; }}
QCheckBox::indicator, QListView::indicator {{ width: 16px; height: 16px; border-radius: 5px; border: 1px solid {BORDER}; background: {SURFACE2}; }}
QCheckBox::indicator:checked, QListView::indicator:checked {{ background: {ACCENT}; border-color: {ACCENT}; image: url("{_CHECK}"); }}
QCheckBox::indicator:disabled {{ background: {BG}; border-color: {BORDER_SOFT}; }}
QRadioButton {{ spacing: 9px; }}
QRadioButton::indicator {{ width: 16px; height: 16px; border-radius: 9px; border: 1px solid {RADIO_BORDER}; background: {SURFACE2}; }}
QRadioButton::indicator:hover {{ border-color: {ACCENT}; }}
QRadioButton::indicator:checked {{ border: 5px solid {ACCENT}; background: {ON_ACCENT}; width: 8px; height: 8px; }}

QTabBar::tab {{ background: transparent; color: {MUTED}; padding: 7px 14px; border: 0; border-bottom: 2px solid transparent; font-weight: 600; }}
QTabBar::tab:selected {{ color: {TEXT}; border-bottom: 2px solid {ACCENT}; }}
QTabWidget::pane {{ border: 0; }}

QMenu {{ background: {RAISED}; border: 1px solid {BORDER}; border-radius: 10px; padding: 6px; }}
QMenu::item {{ padding: 7px 18px; border-radius: 6px; }}
QMenu::item:selected {{ background: {HOVER}; }}
QMenu::separator {{ height: 1px; background: {BORDER}; margin: 5px 8px; }}

QStatusBar {{ background: {SURFACE}; border-top: 1px solid {BORDER_SOFT}; color: {MUTED}; font-size: 8.5pt; padding-left: 14px; }}
QStatusBar QLabel {{ padding: 0 6px; }}
QStatusBar::item {{ border: 0; }}
QMessageBox {{ background: {SURFACE}; }}
QTextBrowser {{ background: transparent; border: 0; }}
QSplitter::handle {{ background: transparent; }}
"""
