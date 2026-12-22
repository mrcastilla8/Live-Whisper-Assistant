"""Pruebas de interfaz sin micrófono, credenciales, procesos ni GPU."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from demo_ui import QSettings, QTest, Qt, load_ui, populate
from themes import BRAND, THEMES

ui = load_ui()
app = ui.QApplication.instance() or ui.QApplication([])
app.setStyle("Fusion")


def luminance(color):
    def linear(c):
        return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    channels = ui.QColor(color).getRgbF()[:3]
    return sum(linear(c) * w for c, w in zip(channels, (.2126, .7152, .0722)))


class InterfaceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.file = str(Path(tmp.name) / "test.ini")
        self.settings = QSettings(self.file, QSettings.Format.IniFormat)
        self.w = ui.InterpreterApp(None, settings=self.settings)
        self.addCleanup(self.w.close)
        self.w.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)
        self.w.show()
        app.processEvents()

    def test_partial_segment_and_preference(self):
        w = self.w
        self.assertEqual(w._theme, "dark")
        w._on_transcribed("es", "Inicio", None, 100, 101, False)
        label = w._active_labels["es"]
        old = label.palette().windowText().color()
        w._theme_btn.click()
        self.assertNotEqual(old, label.palette().windowText().color())
        w._on_transcribed("es", "Texto final", None, 100, 104, True)
        self.assertEqual(label.text(), "Texto final")
        self.assertEqual(len(w._rows), 1)
        self.assertIn("ES", w._rows[0][0].findChild(ui.QLabel, "stamp").text())
        self.settings.sync()
        self.assertTrue(w.close())
        app.processEvents()
        second = ui.InterpreterApp(None, settings=QSettings(self.file, QSettings.Format.IniFormat))
        self.addCleanup(second.close)
        second.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)
        second.show()
        self.assertEqual(second._theme, "light")

    def test_controls_and_session(self):
        w = self.w
        self.assertTrue(w._empty_state.isVisible())
        w._start_btn.click()
        self.assertTrue(w._toast.isVisible())
        with patch.object(ui, "list_audio_processes", return_value=[dict(pid=99, name="Demo", title="Demo")]):
            w._refresh_btn.click()
            w._device_combo.setCurrentIndex(1)
            w._refresh_btn.click()
        with patch.object(ui, "AudioWorker") as worker, patch("builtins.open"), patch.object(os, "makedirs"):
            w._start_btn.click()
        instance = worker.return_value
        worker.assert_called_once_with(engine=None, target_pid=99, initial_lang="auto")
        instance.start.assert_called_once()
        w._on_worker_status("Escuchando")
        populate(w)
        first = w._rows[0][0]
        w._on_transcribed("es", "Parcial", None, 100, 101, False)
        partial = w._active_labels["es"]
        w._theme_btn.click()
        self.assertIs(w._rows[0][0], first)
        self.assertIs(w._active_labels["es"], partial)
        self.assertEqual(partial.text(), "Parcial")
        self.assertIs(w._worker, instance)
        self.assertTrue(w._live_indicator._visible_dot)
        self.assertFalse(w._start_btn.isEnabled())
        self.assertFalse(w._device_combo.isEnabled())
        self.assertTrue(w._stop_btn.isEnabled())
        w._on_transcribed("es", "Final", None, 100, 104, True)
        self.assertEqual(partial.text(), "Final")
        self.assertEqual((w._es_count, w._en_count), (4, 3))
        for lang in ("es", "en", "auto"):
            w._lang_toggle_btn.click()
            instance.set_language.assert_called_with(lang)
        w._stop_btn.click()
        instance.stop.assert_called_once()
        instance.isRunning.return_value = False
        w._on_worker_finished()
        self.assertFalse(w._stop_btn.isEnabled())
        self.assertTrue(w._start_btn.isEnabled())
        self.assertTrue(w._device_combo.isEnabled())
        w._on_error("Error de prueba")
        w._theme_btn.click()
        self.assertTrue(w._toast.isVisible())
        self.assertEqual(w._status_bar.property("kind"), "error")
        self.assertFalse(w._live_indicator._visible_dot)

    def test_sizes_and_keyboard(self):
        w = self.w
        populate(w)
        for width in (1120, 500, 650, 820, 960):
            w.resize(width, 765)
            QTest.qWait(90)
            self.assertEqual(w.width(), width)
            self.assertEqual(w._es_header.isVisible(), width >= ui.NARROW_LAYOUT_THRESHOLD)
            self.assertEqual(w._rows[0][2].isVisible(), w._en_header.isVisible())
            self.assertTrue(w._rows[1][2].isVisible())
            for btn in (w._theme_btn, w._lang_toggle_btn, w._clear_btn, w._start_btn, w._refresh_btn):
                self.assertTrue(btn.isVisible())
                self.assertGreater(btn.width(), btn.fontMetrics().horizontalAdvance(btn.text()))
                self.assertTrue(btn.parentWidget().rect().contains(btn.geometry()))
            w._theme_btn.setFocus()
            QTest.keyClick(w._theme_btn, Qt.Key.Key_Space)
        self.assertEqual(w._theme, "light")

    def test_history_copy_and_reset(self):
        w = self.w
        w.resize(540, 540)
        for _ in range(3):
            populate(w)
        QTest.qWait(450)
        bar = w._scroll_area.verticalScrollBar()
        self.assertGreater(bar.maximum(), 0)
        self.assertEqual(bar.value(), bar.maximum())
        bar.setValue(0)
        w._theme_btn.click()
        w._on_transcribed("en", "A longer phrase " * 30, None, 90, 95, True)
        QTest.qWait(100)
        self.assertTrue(w._new_msg_btn.isVisible())
        self.assertEqual(bar.value(), 0)
        w._new_msg_btn.click()
        QTest.qWait(400)
        self.assertEqual(bar.value(), bar.maximum())
        btn = w._rows[-1][0].findChild(ui.QPushButton, "copyBtn")
        clipboard = Mock()
        with patch.object(ui.QApplication, "clipboard", return_value=clipboard):
            btn.click()
        clipboard.setText.assert_called_once_with("A longer phrase " * 30)
        self.assertEqual(btn.text(), "Copiado")
        w._clear_btn.click()
        QTest.qWait(50)
        self.assertTrue(w._empty_state.isVisible())
        self.assertEqual(len(w._rows), 0)
        self.assertFalse(w._new_msg_btn.isVisible())

    def test_interaction_styles(self):
        from PyQt6.QtWidgets import QStyleOptionButton, QStyle
        from PyQt6.QtGui import QImage, QPainter

        btn = self.w._refresh_btn

        def render(state):
            opt = QStyleOptionButton()
            opt.initFrom(btn)
            opt.state = state
            image = QImage(btn.size(), QImage.Format.Format_ARGB32)
            image.fill(Qt.GlobalColor.transparent)
            painter = QPainter(image)
            btn.style().drawControl(QStyle.ControlElement.CE_PushButton, opt, painter, btn)
            painter.end()
            return image

        flags = QStyle.StateFlag
        for theme in ("dark", "light"):
            self.assertEqual(self.w._theme, theme)
            normal = render(flags.State_Enabled)
            for state in (flags.State_MouseOver, flags.State_HasFocus):
                self.assertNotEqual(normal, render(flags.State_Enabled | state))
            self.assertNotEqual(normal, render(flags.State_None))
            self.w._theme_btn.click()

    def test_contrast(self):
        for palette in THEMES.values():
            for fg, bg in [("ink","panel"),("muted","page"),("es","es_bg"),
                           ("en","en_bg"),("teal","teal_bg"),("error","alert"),
                           ("warning","panel"),("ink","es_bg"),("ink","en_bg"),
                           ("muted","es_bg"),("muted","en_bg")]:
                a, b = sorted((luminance(palette[fg]), luminance(palette[bg])))
                self.assertGreaterEqual((b+.05)/(a+.05), 4.5, (fg,bg))
        self.assertGreaterEqual(1.05/(luminance(BRAND)+.05),4.5)


if __name__ == "__main__":
    print(f"Escala efectiva de Qt: {app.primaryScreen().devicePixelRatio():.0%}", flush=True)
    result = unittest.main(verbosity=2, exit=False).result
    print(f"Pruebas: {result.testsRun} - Omitidas: {len(result.skipped)}")
    raise SystemExit(0 if result.wasSuccessful() and result.testsRun else 1)
