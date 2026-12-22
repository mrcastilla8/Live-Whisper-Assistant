"""Capturas locales de widgets reales sin acceso a procesos, audio ni CUDA."""
import sys
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from PyQt6.QtCore import Qt, QSettings
from PyQt6.QtTest import QTest


def load_ui():
    with patch.dict(sys.modules, {
        "process_capture": SimpleNamespace(list_audio_processes=lambda: []),
        "worker": SimpleNamespace(AudioWorker=None),
    }):
        import main
    return main


DIALOGUE = [
    ("es", "¿Podemos revisar la nueva versión del catálogo?"),
    ("en", "Of course. Let’s start with the search filters."),
    ("es", "Ahora podemos filtrar los productos por categoría y precio."),
    ("en", "Can we save a selection and share it with the team?"),
    ("es", "Sí, basta con copiar el enlace de la búsqueda."),
    ("en", "Great. I’ll send the link after our meeting."),
]


def populate(window):
    base = datetime(2026, 12, 1, 10, 15, 0).timestamp()
    for i, (lang, text) in enumerate(DIALOGUE):
        start = base + i * 6
        window._on_transcribed(lang, text, None, start, start + 4, True)
    window._set_status("Datos de demostración   ·   Sin captura de audio ni inferencia")


def capture():
    from tempfile import TemporaryDirectory
    ui = load_ui()
    app = ui.QApplication([])
    app.setStyle("Fusion")
    out = Path("evidencias")
    out.mkdir(exist_ok=True)
    with TemporaryDirectory() as temp:
        settings = QSettings(str(Path(temp) / "demo.ini"), QSettings.Format.IniFormat)
        modern = hasattr(ui.InterpreterApp, "_toggle_theme")
        window = ui.InterpreterApp(None, settings=settings) if modern else ui.InterpreterApp(None)
        window.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)
        window.resize(1120, 765)
        window.show()
        populate(window)
        QTest.qWait(450)

        def save(name):
            QTest.qWait(150)
            if not window.grab().save(str(out / (name + ".png"))):
                raise OSError(name)
        if modern:
            save("oscuro")
            window._theme_btn.click()
            save("claro")
            window.resize(520, 740)
            QTest.qWait(350)
            save("estrecho")
        else:
            save("antes")
        window.close()


if __name__ == "__main__":
    capture()
