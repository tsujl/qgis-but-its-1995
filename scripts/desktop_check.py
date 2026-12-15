"""Run by an isolated QGIS desktop via --code, never in the user's profile.

Produces genuine QGIS screenshots with a fictional in-memory contour map.
"""
import json
import math
import os
from pathlib import Path
import sys
import traceback

from qgis.core import (
    QgsFeature, QgsGeometry, QgsPointXY, QgsProject, QgsVectorLayer,
    QgsFillSymbol, QgsLineSymbol, Qgis,
)
from qgis.PyQt.QtCore import QTimer, qVersion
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
print("RETRO95: desktop check script loaded", flush=True)


def check():
    try:
        iface = qgis.utils.iface
        window = iface.mainWindow()
        window.resize(1440, 940)
        project = QgsProject.instance()
        terrain = QgsVectorLayer("Polygon?crs=EPSG:3857", "Bevel Island (fictional demo)", "memory")
        coastline = []
        for index in range(160):
            angle = index * 2 * math.pi / 160
            radius = 1 + .09 * math.sin(5 * angle) + .035 * math.cos(11 * angle)
            coastline.append(QgsPointXY(5000 + 3600 * radius * math.cos(angle), 4000 + 2450 * radius * math.sin(angle)))
        coastline.append(coastline[0])
        feature = QgsFeature()
        feature.setGeometry(QgsGeometry.fromPolygonXY([coastline]))
        terrain.dataProvider().addFeatures([feature])
        terrain.renderer().setSymbol(QgsFillSymbol.createSimple({"color": "218,222,181", "outline_color": "69,92,63", "outline_width": "0.5"}))
        project.addMapLayer(terrain)
        contours = QgsVectorLayer("LineString?crs=EPSG:3857", "Contours - 25 m (synthetic)", "memory")
        features = []
        for center_x, center_y, scale in ((4700,4100,1), (6700,4000,.45), (3300,3700,.4)):
            for ring in range(1, 14):
                points = []
                for index in range(161):
                    angle = index * 2 * math.pi / 160
                    radius = ring * 150 * scale * (1 + .06 * math.sin(5 * angle + ring * .2))
                    points.append(QgsPointXY(center_x + radius * math.cos(angle), center_y + .68 * radius * math.sin(angle)))
                feature = QgsFeature()
                feature.setGeometry(QgsGeometry.fromPolylineXY(points))
                features.append(feature)
        contours.dataProvider().addFeatures(features)
        contours.renderer().setSymbol(QgsLineSymbol.createSimple({"line_color": "142,115,75", "line_width": "0.23"}))
        project.addMapLayer(contours)
        layer_state = [(layer.id(), layer.crs().authid(), layer.renderer().dump(),
                        [f.geometry().asWkt() for f in layer.getFeatures()])
                       for layer in (terrain, contours)]
        canvas = iface.mapCanvas()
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
        window.statusBar().showMessage("READY.  |  Bevel Island - fictional demo data  |  QGIS but it’s 1995")

        def capture():
            try:
                iface.messageBar().clearWidgets()
                canvas.setExtent(extent)
                canvas.refresh()
                QApplication.processEvents()
                canvas.waitWhileRendering()
                project.setDirty(False)
                assert window.grab().save(str(OUTPUT / "qgis-1995.png"))
                plugin.show_panel()
                QApplication.processEvents()
                assert plugin.dialog.grab().save(str(OUTPUT / "control-panel.png"))
                plugin.dialog.hide()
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
                          "screenshots": ["qgis-1995.png", "control-panel.png", "qgis-present.png"],
                          "demo_data": "Fictional in-memory coastline and contour lines; no external dataset."}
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
