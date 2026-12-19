"""Render full-size diagnostic icons to detect overlap by menu affordances.

Run with QGIS Python. QT_SCALE_FACTOR can exercise fractional/high-DPI rendering.
This does not require a Windows host and is not Windows-native validation.
"""
from pathlib import Path
import sys
import unittest

from qgis.core import QgsApplication, Qgis
from qgis.PyQt.QtCore import QSize, Qt, QTimer, qVersion
from qgis.PyQt.QtGui import QColor, QIcon, QPixmap
from qgis.PyQt.QtTest import QTest
from qgis.PyQt.QtWidgets import (
    QGridLayout, QLabel, QMainWindow, QMenu, QStyle, QStyleOptionToolButton,
    QToolButton, QWidget,
)
from qgis_but_its_1995.plugin import QAction
from qgis_but_its_1995.theme import stylesheet

app = QgsApplication([], False)
app.initQgis()
app.setStyleSheet(stylesheet())
ROOT = Path(__file__).resolve().parents[1]
PINK = QColor("#ff00ff")
MODES = (
    ("Plain", None),
    ("Delayed", QToolButton.ToolButtonPopupMode.DelayedPopup),
    ("Split", QToolButton.ToolButtonPopupMode.MenuButtonPopup),
    ("Instant", QToolButton.ToolButtonPopupMode.InstantPopup),
)


def make_button(size, mode, text_style=Qt.ToolButtonStyle.ToolButtonIconOnly):
    button = QToolButton()
    button.setIconSize(QSize(size, size))
    pixmap = QPixmap(size, size)
    pixmap.fill(PINK)
    button.setIcon(QIcon(pixmap))
    button.setText("Tool")
    button.setToolButtonStyle(text_style)
    if mode is not None:
        menu = QMenu(button)
        menu.addAction("Alternative tool")
        button.setMenu(menu)
        button.setPopupMode(mode)
    button.ensurePolished()
    button.resize(button.sizeHint())
    return button


class ToolbarTests(unittest.TestCase):
    def test_whole_icon_survives_all_popup_modes_and_text_layouts(self):
        cases = 0
        for size in (16, 24, 32, 48):
            for mode_name, mode in MODES:
                for text_style in (
                    Qt.ToolButtonStyle.ToolButtonIconOnly,
                    Qt.ToolButtonStyle.ToolButtonTextBesideIcon,
                    Qt.ToolButtonStyle.ToolButtonTextUnderIcon,
                ):
                    with self.subTest(size=size, mode=mode_name, text_style=text_style):
                        button = make_button(size, mode, text_style)
                        button.show()
                        app.processEvents()
                        image = button.grab().toImage()
                        ratio = image.devicePixelRatio()
                        pixels = [(x, y) for y in range(image.height()) for x in range(image.width())
                                  if image.pixelColor(x, y) == PINK]
                        expected = round(size * ratio) ** 2
                        self.assertEqual(len(pixels), expected,
                                         f"icon clipped/overpainted at DPR {ratio}")
                        if mode == QToolButton.ToolButtonPopupMode.MenuButtonPopup:
                            option = QStyleOptionToolButton()
                            button.initStyleOption(option)
                            menu = button.style().subControlRect(
                                QStyle.ComplexControl.CC_ToolButton, option,
                                QStyle.SubControl.SC_ToolButtonMenu, button)
                            self.assertTrue(button.rect().contains(menu))
                            self.assertTrue(all(not menu.contains(int(x / ratio), int(y / ratio))
                                                for x, y in pixels))
                        button.close()
                        button.deleteLater()
                        cases += 1
        print(f"{cases} icon render cases passed", flush=True)

    def test_split_button_keeps_main_action_and_menu_operable(self):
        button = make_button(24, QToolButton.ToolButtonPopupMode.MenuButtonPopup)
        clicks, openings = [], []
        button.clicked.connect(lambda: clicks.append(True))
        button.menu().aboutToShow.connect(lambda: openings.append(True))
        button.show()
        app.processEvents()
        option = QStyleOptionToolButton()
        button.initStyleOption(option)
        main = button.style().subControlRect(QStyle.ComplexControl.CC_ToolButton, option,
                                             QStyle.SubControl.SC_ToolButton, button)
        menu = button.style().subControlRect(QStyle.ComplexControl.CC_ToolButton, option,
                                             QStyle.SubControl.SC_ToolButtonMenu, button)
        QTest.mouseClick(button, Qt.MouseButton.LeftButton, pos=main.center())
        self.assertEqual(len(clicks), 1)
        self.assertEqual(len(openings), 0)
        QTimer.singleShot(30, button.menu().close)
        QTest.mouseClick(button, Qt.MouseButton.LeftButton, pos=menu.center())
        self.assertEqual(len(openings), 1)
        self.assertEqual(len(clicks), 1)
        button.close()
        button.deleteLater()

    def test_narrow_toolbar_retains_operable_native_overflow(self):
        window = QMainWindow()
        window.resize(220, 140)
        toolbar = window.addToolBar("Overflow test")
        toolbar.setIconSize(QSize(24, 24))
        icon = QIcon(str(ROOT / "qgis_but_its_1995/assets/icons/save.svg"))
        actions, triggered = [], []
        for index in range(12):
            action = QAction(icon, f"Tool {index}", toolbar)
            toolbar.addAction(action)
            actions.append(action)
        actions[-1].triggered.connect(lambda: triggered.append(True))
        window.show()
        app.processEvents()
        extension = toolbar.findChild(QToolButton, "qt_toolbar_ext_button")
        self.assertIsNotNone(extension)
        self.assertTrue(extension.isVisible())
        self.assertTrue(toolbar.rect().contains(extension.geometry()))
        image = extension.grab().toImage()
        inset = round(2 * image.devicePixelRatio())
        self.assertTrue(any(image.pixelColor(x, y).lightness() < 70
                            for x in range(inset, image.width() - inset)
                            for y in range(inset, image.height() - inset)),
                        "Native overflow chevron is hidden by the button padding")
        self.assertFalse(toolbar.widgetForAction(actions[-1]).isVisible())
        if extension.menu() is not None:
            self.assertIn(actions[-1], extension.menu().actions())
        else:
            # A docked QMainWindow toolbar can expand to additional rows instead
            # of constructing a QMenu. Exercise that native path as well.
            QTest.mouseClick(extension, Qt.MouseButton.LeftButton, pos=extension.rect().center())
            hidden_tool = toolbar.widgetForAction(actions[-1])
            # Qt 5 animates toolbar expansion; completion can take longer under
            # concurrent offscreen render tests. Wait for the observable result.
            for _ in range(20):
                app.processEvents()
                if hidden_tool.isVisible():
                    break
                QTest.qWait(50)
            self.assertTrue(hidden_tool.isVisible(),
                            f"Overflow did not expand: checked={extension.isChecked()}, "
                            f"toolbar={toolbar.size()}, extension={extension.geometry()}")
            QTest.mouseClick(hidden_tool, Qt.MouseButton.LeftButton)
            self.assertEqual(len(triggered), 1)
        window.close()
        window.deleteLater()


def save_gallery(destination=None):
    root = QWidget()
    layout = QGridLayout(root)
    for column, (name, _) in enumerate(MODES, 1):
        layout.addWidget(QLabel(name), 0, column)
    for row, size in enumerate((16, 24, 32, 48), 1):
        layout.addWidget(QLabel(f"{size} px"), row, 0)
        for column, (_, mode) in enumerate(MODES, 1):
            layout.addWidget(make_button(size, mode), row, column)
    root.show()
    app.processEvents()
    assert root.grab().save(str(destination or ROOT / "docs/toolbar/after.png"))
    root.close()


if __name__ == "__main__":
    print("QGIS", Qgis.QGIS_VERSION, "Qt", qVersion(), "DPR", app.devicePixelRatio())
    result = unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(ToolbarTests))
    if "--gallery" in sys.argv:
        save_gallery()
    app.exitQgis()
    sys.exit(not result.wasSuccessful())
