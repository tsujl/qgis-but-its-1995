"""Own only our QSS block and selected QAction icons; never touch project data."""
from pathlib import Path
import re

from qgis.PyQt import sip
from qgis.PyQt.QtGui import QFontDatabase, QIcon
from qgis.PyQt.QtWidgets import QApplication

ASSETS = Path(__file__).parent / "assets"
BEGIN = "/* QGIS_BUT_ITS_1995_BEGIN */"
END = "/* QGIS_BUT_ITS_1995_END */"
BLOCK = re.compile(re.escape(BEGIN) + r".*?" + re.escape(END), re.S)

# Public iface methods: no translated action text matching or QGIS internals.
ACTION_ICONS = {
    "actionNewProject": "new", "actionOpenProject": "open",
    "actionSaveProject": "save", "actionSaveProjectAs": "save",
    "actionZoomIn": "zoom-in", "actionZoomOut": "zoom-out",
    "actionZoomFullExtent": "extent", "actionZoomToLayer": "extent",
    "actionPan": "pan", "actionIdentify": "identify",
    "actionOpenTable": "table", "actionToggleEditing": "edit",
    "actionMeasure": "measure", "actionSelect": "select",
    "actionUndo": "undo", "actionRedo": "redo",
    "actionAddOgrLayer": "layers", "actionAddRasterLayer": "layers",
    "actionOptions": "settings", "actionShowPythonDialog": "terminal",
}


def without_retro(text):
    """Remove exactly the marked block, retaining other QGIS/plugin styles."""
    return BLOCK.sub("", text)


def stylesheet():
    try:
        families = set(QFontDatabase.families())  # Qt 6: static, no constructor
    except TypeError:
        families = set(QFontDatabase().families())  # Qt 5: instance method
    font = next((f for f in ("Tahoma", "MS Sans Serif", "Microsoft Sans Serif", "Arial")
                 if f in families), QApplication.font().family())
    source = (ASSETS / "classic.qss").read_text(encoding="utf-8")
    return source.replace("@FONT@", font.replace('"', '')).replace(
        "@ASSETS@", ASSETS.as_posix())


class RetroTheme:
    def __init__(self, iface):
        self.iface = iface
        self.enabled = False
        self.pixel_icons = True
        self._icons = []

    def enable(self, pixel_icons=True):
        self.pixel_icons = pixel_icons
        app = QApplication.instance()
        # A repeated enable is a refresh, not a second layer of global state.
        base = without_retro(app.styleSheet())
        app.setStyleSheet(base + BEGIN + "\n" + stylesheet() + "\n" + END)
        self.enabled = True
        self._restore_icons()
        if pixel_icons:
            for method, filename in ACTION_ICONS.items():
                getter = getattr(self.iface, method, None)
                if getter is None:
                    continue
                action = getter()
                if action is None or sip.isdeleted(action):
                    continue
                replacement = QIcon(str(ASSETS / "icons" / (filename + ".svg")))
                original = QIcon(action.icon())
                action.setIcon(replacement)
                self._icons.append((action, original, action.icon().cacheKey()))

    def _restore_icons(self):
        for action, original, applied_key in self._icons:
            # Do not overwrite an icon another plugin has since replaced.
            if not sip.isdeleted(action) and action.icon().cacheKey() == applied_key:
                action.setIcon(original)
        self._icons.clear()

    def disable(self):
        if not self.enabled:
            return
        app = QApplication.instance()
        current = app.styleSheet()
        cleaned = without_retro(current)
        if cleaned != current:
            app.setStyleSheet(cleaned)
        self._restore_icons()
        self.enabled = False
