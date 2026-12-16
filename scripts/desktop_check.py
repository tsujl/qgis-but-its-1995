"""Run by an isolated QGIS desktop via --code, never in the user's profile.

Produces genuine QGIS screenshots with a persisted fictional 95-shaped map.
"""
import json
import os
from pathlib import Path
import sys
import traceback

from qgis.core import (
    QgsProject, QgsReferencedRectangle, Qgis,
)
from qgis.PyQt.QtCore import QEventLoop, QTimer, qVersion
from qgis.PyQt.QtGui import QColor
from qgis.PyQt.QtWidgets import QApplication
import qgis.utils

def fail_exception(kind, value, tb):
    traceback.print_exception(kind, value, tb)
    QApplication.exit(1)


sys.excepthook = fail_exception
ROOT = Path(os.environ["RETRO95_PROJECT_ROOT"])
sys.path.insert(0, str(ROOT))
OUTPUT = ROOT / "docs"
from scripts.demo_island import create_demo_layers


def settle_canvas(canvas):
    """Let the renderer and its status-bar completion signals finish."""
    canvas.refresh()
    QApplication.processEvents()
    canvas.waitWhileRendering()
    loop = QEventLoop()
    QTimer.singleShot(250, loop.quit)
    loop.exec()
    QApplication.processEvents()
print("RETRO95: desktop check script loaded", flush=True)


def check():
    try:
        iface = qgis.utils.iface
        window = iface.mainWindow()
        window.resize(1440, 940)
        project = QgsProject.instance()
        terrain, contours = create_demo_layers(OUTPUT / "demo/1995-island.gpkg")
        project.addMapLayer(terrain)
        project.addMapLayer(contours)
        project.setTitle("1995 Island")
        layer_state = [(layer.id(), layer.crs().authid(), layer.renderer().dump(),
                        [f.geometry().asWkt() for f in layer.getFeatures()])
                       for layer in (terrain, contours)]
        canvas = iface.mapCanvas()
        project.setBackgroundColor(QColor("#a9cbd8"))
        canvas.setCanvasColor(QColor("#a9cbd8"))
        extent = terrain.extent()
        extent.scale(1.22)
        canvas.setExtent(extent)
        canvas.refresh()
        project.setDirty(False)
        qgis.utils.plugin_paths.insert(0, str(ROOT))
        qgis.utils.updateAvailablePlugins()
        assert qgis.utils.loadPlugin("qgis_but_its_1995"), "QGIS plugin loader failed"
        assert qgis.utils.startPlugin("qgis_but_its_1995"), "QGIS plugin startup failed"
        plugin = qgis.utils.plugins["qgis_but_its_1995"]
        assert plugin.theme.enabled
        iface.layerTreeView().expandAll()
        window.statusBar().showMessage("READY.  |  1995 Island - fictional demo  |  QGIS but it’s 1995")

        def capture():
            try:
                iface.messageBar().clearWidgets()
                canvas.setExtent(extent)
                settle_canvas(canvas)
                project.setDirty(False)
                assert window.grab().save(str(OUTPUT / "qgis-1995.png"))
                plugin.show_panel()
                QApplication.processEvents()
                assert plugin.dialog.grab().save(str(OUTPUT / "control-panel.png"))
                plugin.dialog.hide()
                window.resize(1280, 670)
                QApplication.processEvents()
                canvas.setExtent(extent)
                settle_canvas(canvas)
                assert window.grab().save(str(OUTPUT / "note-cover.png"))
                window.resize(1440, 940)
                QApplication.processEvents()
                canvas.setExtent(extent)
                settle_canvas(canvas)
                plugin.action.setChecked(False)
                assert not plugin.theme.enabled
                QApplication.processEvents()
                assert window.grab().save(str(OUTPUT / "qgis-present.png"))
                plugin.action.setChecked(True)
                assert plugin.theme.enabled
                assert canvas.canvasColor().name() == "#a9cbd8"
                assert project.count() == 2
                after = [(layer.id(), layer.crs().authid(), layer.renderer().dump(),
                          [f.geometry().asWkt() for f in layer.getFeatures()])
                         for layer in (terrain, contours)]
                assert after == layer_state, "Skin changed layer data or rendering"
                dirty_after_relayout = project.isDirty()
                assert qgis.utils.unloadPlugin("qgis_but_its_1995")
                assert "QGIS_BUT_ITS_1995_BEGIN" not in QApplication.instance().styleSheet()
                report = {"qgis": Qgis.QGIS_VERSION, "qt": qVersion(), "plugin_loader": "PASS",
                          "real_desktop_toggle_and_unload": "PASS", "layer_data_crs_and_symbology_unchanged": "PASS",
                          "project_dirty_after_ui_relayout": dirty_after_relayout,
                          "screenshots": ["qgis-1995.png", "control-panel.png", "qgis-present.png", "note-cover.png"],
                          "demo_data": "Hand-defined 9 and 5 islands and illustrative inset contours. Entirely fictional; no real DEM.",
                          "demo_geopackage": "demo/1995-island.gpkg"}
                project.setFileName(str(OUTPUT / "demo/1995-island.qgz"))
                project.viewSettings().setDefaultViewExtent(QgsReferencedRectangle(
                    extent, canvas.mapSettings().destinationCrs()))
                assert project.write(), "Cannot save the fictional island demo project"
                (OUTPUT / "desktop-check.json").write_text(json.dumps(report, indent=2) + "\n")
                print(json.dumps(report), flush=True)
                project.clear()
                project.setDirty(False)
                QApplication.exit(0)
            except Exception:
                traceback.print_exc()
                QApplication.exit(1)
        QTimer.singleShot(1800, capture)
    except Exception:
        traceback.print_exc()
        QApplication.exit(1)


QTimer.singleShot(1000, check)
