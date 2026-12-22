"""Tokens por ventana y reglas compartidas por todos los segmentos."""
from pathlib import Path
from string import Template

BRAND = "#12635e"

THEMES = {
    "light": dict(
        page="#f6f5f2", panel="#ffffff", ink="#16243b", muted="#526075",
        line="#d6dce5", hover="#e8edf4", disabled="#eaecef", faint="#667184",
        es="#174faf", es_bg="#edf4ff", es_line="#c9dcfc",
        en="#6433ac", en_bg="#f5efff", en_line="#e2d2fa",
        teal="#04685f", teal_bg="#def5ef", focus="#1255b5",
        error="#ae203d", alert="#fff0f2", warning="#874706", thumb="#9eaaba",
    ),
    "dark": dict(
        page="#10131d", panel="#181e2b", ink="#f2f5fc", muted="#b7c3d8",
        line="#39455c", hover="#2c394e", disabled="#242c3a", faint="#a2aec2",
        es="#90c2ff", es_bg="#192e4d", es_line="#2b4d77",
        en="#ccb3ff", en_bg="#302449", en_line="#503b79",
        teal="#75e6d3", teal_bg="#113e3d", focus="#a4d5ff",
        error="#ff98aa", alert="#481f32", warning="#ffc67d", thumb="#677893",
    ),
}


def mark(widget, key, value):
    """Qt necesita reevaluar selectores al cambiar una propiedad dinámica."""
    widget.setProperty(key, value)
    widget.style().unpolish(widget)
    widget.style().polish(widget)
    widget.update()


def stylesheet(theme):
    return RULES.substitute(THEMES[theme], brand=BRAND, arrow=Path(__file__).with_name("chevron.svg").as_posix())


RULES = Template("""
QMainWindow, QWidget#rootWidget { background: $page; }
QWidget { font-family: 'Segoe UI'; font-size: 14px; color: $ink; }
QLabel { background: transparent; border: none; }
#headerLabel { font-size: 24px; font-weight: 700; }
#subtitleLabel, #hint, #counter { color: $muted; font-size: 13px; }
#emptyTitle { font-size: 18px; font-weight: 600; }
#emptyIcon { font-size: 32px; color: $teal; }
#separator { background: $line; border: none; max-height: 1px; }
#liveLabel { color: $muted; font-weight: 600; padding: 5px 7px; font-size: 13px; }
#liveLabel[active="true"] { color: $error; }
#controls { background: $panel; border: 1px solid $line; border-radius: 12px; }
QComboBox::drop-down { border: none; width: 27px; }
QComboBox::down-arrow { image: url("$arrow"); width: 14px; height: 14px; }
QPushButton, QComboBox {
    border: 1px solid $line; background: $panel; color: $ink;
    padding: 8px 13px; border-radius: 8px; font-weight: 600;
}
QPushButton:hover, QComboBox:hover { background: $hover; border-color: $muted; }
QPushButton:pressed { background: $line; }
QComboBox { font-weight: 400; padding-right: 26px; }
QComboBox QLineEdit { color: $ink; background: $panel; selection-background-color: $focus; selection-color: $panel; }
QComboBox QAbstractItemView, QListView {
    color: $ink; background: $panel; selection-background-color: $es_bg;
    selection-color: $es; border: 1px solid $line;
}
QPushButton#startBtn, QPushButton#newMsgBtn { background: $brand; color: white; border-color: $brand; }
QPushButton#startBtn:hover, QPushButton#newMsgBtn:hover { background: #074e49; }
QPushButton#stopBtn { background: $alert; color: $error; }
QPushButton#stopBtn:hover { border-color: $error; }
QPushButton#themeBtn { font-size: 13px; padding: 6px 12px; }
QPushButton#langToggleBtn { color: $teal; background: $teal_bg; border-color: $teal_bg; }
QPushButton#langToggleBtn[language="es"] { color: $es; background: $es_bg; border-color: $es_line; }
QPushButton#langToggleBtn[language="en"] { color: $en; background: $en_bg; border-color: $en_line; }
QPushButton#langToggleBtn[language]:hover { border-color: $muted; }
QPushButton#stopBtn:disabled, QPushButton#startBtn:disabled, QPushButton:disabled,
QComboBox:disabled, QComboBox QLineEdit:disabled { color: $faint; background: $disabled; border-color: $line; }
#esHeader, #enHeader { font-weight: 600; padding: 7px 14px; border-radius: 7px; }
#esHeader { color: $es; background: $es_bg; border: 1px solid $es_line; }
#enHeader { color: $en; background: $en_bg; border: 1px solid $en_line; }
QScrollArea { border-radius: 12px; border: 1px solid $line; background: $panel; }
QScrollArea[active="true"] { border-color: $teal; }
#history, #qt_scrollarea_viewport { background: $panel; border-radius: 11px; }
QScrollBar:vertical { background: $page; width: 9px; margin: 0; }
QScrollBar::handle:vertical { background: $thumb; border-radius: 4px; min-height: 24px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QFrame#esBubble { background: $es_bg; border: 1px solid $es_line; border-left: 3px solid $es; border-radius: 10px; }
QFrame#enBubble { background: $en_bg; border: 1px solid $en_line; border-left: 3px solid $en; border-radius: 10px; }
#segment { font-size: 16px; }
#stamp { font-size: 12px; font-weight: 600; }
#esBubble #stamp { color: $es; }
#enBubble #stamp { color: $en; }
QPushButton#copyBtn, QPushButton#dismiss {
    background: transparent; color: $muted; border: 1px solid transparent;
    padding: 2px 6px; font-size: 12px; border-radius: 5px;
}
QPushButton#copyBtn:hover, QPushButton#dismiss:hover { color: $ink; background: $panel; border-color: $line; }
QPushButton:focus, QPushButton#copyBtn:focus, QPushButton#themeBtn:focus,
QPushButton#startBtn:focus, QPushButton#stopBtn:focus, QPushButton#dismiss:focus,
QPushButton#langToggleBtn[language]:focus, QPushButton#newMsgBtn:focus,
QComboBox:focus, QScrollArea:focus { border: 2px solid $focus; }
QPushButton#startBtn:focus, QPushButton#newMsgBtn:focus { border-color: $ink; }
QPushButton#startBtn:pressed, QPushButton#newMsgBtn:pressed { background: #063d38; }
QFrame#toast { background: $alert; border: 1px solid $error; border-radius: 8px; }
#toast QLabel, QStatusBar[kind="error"], QStatusBar[kind="live"] { color: $error; }
QStatusBar { color: $muted; background: $panel; border-top: 1px solid $line; padding: 5px; font-size: 13px; }
QStatusBar[kind="success"] { color: $teal; }
QStatusBar[kind="warning"] { color: $warning; }
""")
