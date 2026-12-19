"""Exercise the actual Scale Bar Decoration dialog in an isolated QGIS process."""
import json
import os
from pathlib import Path
import sys
import traceback

from qgis.core import QgsProject, Qgis
from qgis.PyQt.QtCore import QTimer, Qt, qVersion
from qgis.PyQt.QtWidgets import QApplication, QGroupBox, QStyle, QStyleOptionGroupBox
from qgis.PyQt.QtTest import QTest
import qgis.utils

ROOT = Path(os.environ["RETRO95_PROJECT_ROOT"])
sys.path.insert(0, str(ROOT))
from qgis_but_its_1995.plugin import QAction

OUTPUT = ROOT / "docs/checkboxes"
PHASE = os.environ.get("RETRO95_CHECKBOX_PHASE", "after")
QT_MAJOR = qVersion().split(".")[0]
result = {"qgis": Qgis.QGIS_VERSION, "qt": qVersion()}


def finish_error():
    traceback.print_exc()
    modal = QApplication.activeModalWidget()
    if modal:
        modal.reject()
    QgsProject.instance().setDirty(False)
    QApplication.exit(1)


def inspect_dialog():
    try:
        dialog = QApplication.activeModalWidget()
        assert dialog is not None, "Scale Bar dialog did not open"
        groups = [g for g in dialog.findChildren(QGroupBox) if g.isCheckable()]
        assert groups, "No checkable group in the Scale Bar dialog"
        group = next((g for g in groups if "Scale Bar" in g.title()), groups[0])
        group.setChecked(True)
        QApplication.processEvents()
        option = QStyleOptionGroupBox()
        option.initFrom(group)
        option.text = group.title()
        option.subControls = (QStyle.SubControl.SC_GroupBoxCheckBox
                              | QStyle.SubControl.SC_GroupBoxLabel
                              | QStyle.SubControl.SC_GroupBoxFrame
                              | QStyle.SubControl.SC_GroupBoxContents)
        indicator = group.style().subControlRect(
            QStyle.ComplexControl.CC_GroupBox, option,
            QStyle.SubControl.SC_GroupBoxCheckBox, group)
        print("Scale Bar group", group.metaObject().className(), group.objectName(),
              "bounds", group.rect(), "indicator", indicator, flush=True)
        if PHASE != "before":
            assert not indicator.isEmpty() and group.rect().contains(indicator)
        assert dialog.grab().save(str(OUTPUT / f"scale-bar-qt{QT_MAJOR}-{PHASE}-checked.png"))
        group.setChecked(False)
        QApplication.processEvents()
        assert dialog.grab().save(str(OUTPUT / f"scale-bar-qt{QT_MAJOR}-{PHASE}-unchecked.png"))
        if PHASE != "before":
            # The unchecked box must still contain a white face, not just the
            # group title's background. Sample only the indicator's own rect.
            image = group.grab().toImage()
            ratio = image.devicePixelRatio()
            whites = sum(image.pixelColor(x, y).name() == "#ffffff"
                         for y in range(round(indicator.top()*ratio), round((indicator.bottom()+1)*ratio))
                         for x in range(round(indicator.left()*ratio), round((indicator.right()+1)*ratio)))
            assert whites >= 20 * ratio**2, "Unchecked Scale Bar indicator has no visible face"
            QTest.mouseClick(group, Qt.MouseButton.LeftButton, pos=indicator.center())
            assert group.isChecked(), "Clicking Scale Bar checkbox did not enable the group"
            QTest.mouseClick(group, Qt.MouseButton.LeftButton, pos=indicator.center())
            assert not group.isChecked(), "Clicking Scale Bar checkbox did not disable the group"
            result["scale_bar_checkbox_render_and_click"] = "PASS"
            (OUTPUT / f"desktop-check-qt{QT_MAJOR}.json").write_text(json.dumps(result, indent=2)+"\n")
        print(json.dumps(result), flush=True)
        dialog.reject()  # Do not apply decoration settings to the project.
    except Exception:
        finish_error()


def check():
    try:
        qgis.utils.plugin_paths.insert(0, str(ROOT))
        qgis.utils.updateAvailablePlugins()
        assert qgis.utils.loadPlugin("qgis_but_its_1995")
        assert qgis.utils.startPlugin("qgis_but_its_1995")
        window = qgis.utils.iface.mainWindow()
        actions = [a for a in window.findChildren(QAction)
                   if "Scale Bar" in a.text().replace("&", "")]
        assert actions, "Could not find the actual Scale Bar Decoration action"
        QTimer.singleShot(300, inspect_dialog)
        actions[0].trigger()
        assert qgis.utils.unloadPlugin("qgis_but_its_1995")
        QgsProject.instance().setDirty(False)
        code = 0 if (PHASE == "before" or result.get("scale_bar_checkbox_render_and_click") == "PASS") else 1
        # Let the modal dialog and deferred plugin actions finish destruction,
        # then use QGIS's normal close path before terminating the event loop.
        def close_window():
            window.close()
            QApplication.exit(code)
        QTimer.singleShot(100, close_window)
    except Exception:
        finish_error()


QTimer.singleShot(800, check)
