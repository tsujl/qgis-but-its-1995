"""Runtime integration checks with real Qt widgets, QGIS canvas and actions."""
from pathlib import Path
import sys
import unittest

from qgis.core import QgsApplication, QgsProject, Qgis
from qgis.gui import QgsMapCanvas
from qgis.PyQt.QtCore import QSettings
from qgis.PyQt.QtGui import QIcon, QColor, QPixmap
from qgis.PyQt.QtWidgets import QMainWindow, QDialog, QPushButton, QVBoxLayout

from qgis_but_its_1995 import classFactory
from qgis_but_its_1995.plugin import PREFIX, QAction
from qgis_but_its_1995.theme import ASSETS, BEGIN, END

app = QgsApplication([], False)
app.initQgis()
app.setOrganizationName("Retro95RuntimeTests")
app.setApplicationName("Retro95Isolated")


class Interface:
    def __init__(self):
        self.window = QMainWindow()
        self.canvas = QgsMapCanvas()
        self.canvas.setCanvasColor(QColor("#246810"))
        self.window.setCentralWidget(self.canvas)
        self.toolbar = self.window.addToolBar("Tools")
        self.menu = self.window.menuBar().addMenu("Plugins")
        self.save = QAction(QIcon(str(ASSETS / "icons/new.svg")), "Save", self.window)

    def mainWindow(self): return self.window
    def actionSaveProject(self): return self.save
    def addToolBarIcon(self, action): self.toolbar.addAction(action)
    def removeToolBarIcon(self, action): self.toolbar.removeAction(action)
    def addPluginToMenu(self, name, action): self.menu.addAction(action)
    def removePluginMenu(self, name, action): self.menu.removeAction(action)


class RuntimeTests(unittest.TestCase):
    def setUp(self):
        self.original = "QLabel#unrelatedPluginLabel { color: #123456; }\n"
        app.setStyleSheet(self.original)
        settings = QSettings()
        settings.remove(PREFIX.rstrip("/"))
        self.iface = Interface()
        self.icon_key = self.iface.save.icon().cacheKey()
        self.project_xml_state = (QgsProject.instance().isDirty(), QgsProject.instance().count())
        self.plugin = classFactory(self.iface)
        self.plugin.initGui()

    def tearDown(self):
        self.plugin.unload()
        self.iface.window.close()
        self.iface.window.deleteLater()
        app.processEvents()
        app.setStyleSheet("")

    def test_auto_enable_toggle_and_exact_restoration(self):
        self.assertTrue(self.plugin.theme.enabled)
        self.assertTrue(self.plugin.action.isChecked())
        self.assertEqual(app.styleSheet().count(BEGIN), 1)
        self.assertNotEqual(self.iface.save.icon().cacheKey(), self.icon_key)
        self.plugin.action.setChecked(False)
        self.assertEqual(app.styleSheet(), self.original)
        self.assertEqual(self.iface.save.icon().cacheKey(), self.icon_key)
        self.assertEqual(self.iface.canvas.canvasColor().name(), "#246810")
        self.assertEqual((QgsProject.instance().isDirty(), QgsProject.instance().count()), self.project_xml_state)

    def test_refresh_does_not_stack_and_preserves_other_styles(self):
        for _ in range(3): self.plugin.theme.enable()
        self.assertEqual(app.styleSheet().count(BEGIN), 1)
        self.assertEqual(app.styleSheet().count(END), 1)
        added = "\nQLabel#newOtherPlugin { color: red; }"
        app.setStyleSheet(app.styleSheet() + added)
        self.plugin.action.setChecked(False)
        self.assertEqual(app.styleSheet(), self.original + added)

    def test_external_theme_and_icon_changes_survive_disable(self):
        external = "QLabel { color: #654321; }"
        app.setStyleSheet(external)
        pixmap = QPixmap(16, 16)
        pixmap.fill(QColor("red"))
        self.iface.save.setIcon(QIcon(pixmap))
        external_icon = self.iface.save.icon().cacheKey()
        self.plugin.action.setChecked(False)
        self.assertEqual(app.styleSheet(), external)
        self.assertEqual(self.iface.save.icon().cacheKey(), external_icon)

    def test_icon_option_and_control_panel(self):
        self.plugin.show_panel()
        self.assertTrue(self.plugin.dialog.isVisible())
        self.plugin.pixel_check.setChecked(False)
        self.assertEqual(self.iface.save.icon().cacheKey(), self.icon_key)
        self.assertTrue(self.plugin.theme.enabled)
        self.plugin.mode_button.click()
        self.assertFalse(self.plugin.theme.enabled)
        self.assertEqual(self.plugin.status.text(), "1995 MODE: OFF")
        self.plugin.mode_button.click()
        self.assertTrue(self.plugin.theme.enabled)
        self.assertEqual(self.plugin.status.text(), "1995 MODE: ON")
        self.plugin.dialog.close()
        self.plugin.show_panel()
        self.assertTrue(self.plugin.dialog.isVisible())

    def test_unload_restores_and_removes_actions_without_losing_preference(self):
        self.plugin.unload()
        self.assertEqual(app.styleSheet(), self.original)
        self.assertEqual(self.iface.save.icon().cacheKey(), self.icon_key)
        self.assertEqual(self.iface.toolbar.actions(), [])
        self.assertEqual(self.iface.menu.actions(), [])
        self.assertTrue(QSettings().value(PREFIX + "enabled", type=bool))
        self.plugin.initGui()
        self.assertTrue(self.plugin.theme.enabled)

    def test_saved_off_preference_is_respected(self):
        self.plugin.action.setChecked(False)
        self.plugin.unload()
        self.plugin.initGui()
        self.assertFalse(self.plugin.theme.enabled)
        self.assertEqual(app.styleSheet(), self.original)

    def test_new_dialog_inherits_classic_style(self):
        dialog = QDialog(self.iface.window)
        layout = QVBoxLayout(dialog)
        button = QPushButton("A newly opened dialog")
        layout.addWidget(button)
        dialog.show()
        app.processEvents()
        self.assertEqual(button.palette().button().color().name(), "#c0c0c0")
        self.assertEqual(button.palette().buttonText().color().name(), "#000000")
        dialog.close()
        dialog.deleteLater()


if __name__ == "__main__":
    print("QGIS", Qgis.QGIS_VERSION)
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(RuntimeTests))
    app.exitQgis()
    sys.exit(not result.wasSuccessful())
