"""The 95 switch, a tiny control panel, and predictable unload cleanup."""
from qgis.PyQt.QtCore import QSettings, Qt
from qgis.PyQt.QtGui import QIcon
try:
    from qgis.PyQt.QtGui import QAction  # Qt 6 / QGIS 4
except ImportError:
    from qgis.PyQt.QtWidgets import QAction  # Qt 5 / QGIS 3
from qgis.PyQt.QtWidgets import (
    QCheckBox, QDialog, QFrame, QHBoxLayout, QLabel, QPushButton,
    QVBoxLayout,
)

from .theme import ASSETS, RetroTheme, stylesheet

NAME = "QGIS but it’s 1995"
PREFIX = "qgis_but_its_1995/"


class RetroPlugin:
    def __init__(self, iface):
        self.iface = iface
        self.theme = RetroTheme(iface)
        self.settings = QSettings()
        self.action = None
        self.panel_action = None
        self.dialog = None

    def initGui(self):
        icon = QIcon(str(ASSETS / "icons" / "retro.svg"))
        self.action = QAction(icon, "1995 mode", self.iface.mainWindow())
        self.action.setObjectName("qgisButIts1995Toggle")
        self.action.setCheckable(True)
        self.action.setToolTip("QGIS but it’s 1995 — toggle the classic skin")
        self.action.toggled.connect(self.set_enabled)
        self.panel_action = QAction(icon, "Control Panel…", self.iface.mainWindow())
        self.panel_action.setObjectName("qgisButIts1995ControlPanel")
        self.panel_action.triggered.connect(self.show_panel)
        self.iface.addToolBarIcon(self.action)
        self.iface.addPluginToMenu(NAME, self.action)
        self.iface.addPluginToMenu(NAME, self.panel_action)
        self.action.setChecked(self.settings.value(PREFIX + "enabled", True, type=bool))

    def set_enabled(self, enabled):
        if enabled:
            self.theme.enable(self.settings.value(PREFIX + "pixel_icons", True, type=bool))
        else:
            self.theme.disable()
        self.settings.setValue(PREFIX + "enabled", bool(enabled))
        self._sync_panel()

    def set_pixel_icons(self, enabled):
        self.settings.setValue(PREFIX + "pixel_icons", bool(enabled))
        if self.theme.enabled:
            self.theme.enable(enabled)

    def _sync_panel(self):
        if self.dialog is not None:
            self.mode_button.setText("Return to the present" if self.theme.enabled else "Take me to 1995")
            self.status.setText("1995 MODE: ON" if self.theme.enabled else "1995 MODE: OFF")

    def show_panel(self):
        if self.dialog is None:
            self._build_panel()
        self._sync_panel()
        self.dialog.show()
        self.dialog.raise_()
        self.dialog.activateWindow()

    def _build_panel(self):
        # The control panel keeps its own classic look even with the global skin off.
        self.dialog = QDialog(self.iface.mainWindow())
        self.dialog.setObjectName("retro95ControlPanel")
        self.dialog.setWindowTitle(NAME + " — Control Panel")
        self.dialog.setWindowIcon(QIcon(str(ASSETS / "icons" / "retro.svg")))
        self.dialog.setMinimumWidth(430)
        self.dialog.setStyleSheet(stylesheet())
        outer = QVBoxLayout(self.dialog)
        outer.setContentsMargins(4, 4, 4, 4)
        title = QLabel("  QGIS but it’s 1995")
        title.setObjectName("retro95Title")
        title.setMinimumHeight(28)
        outer.addWidget(title)
        body = QVBoxLayout()
        body.setContentsMargins(16, 16, 16, 12)
        body.setSpacing(14)
        heading_row = QHBoxLayout()
        badge = QLabel()
        badge.setPixmap(QIcon(str(ASSETS / "icons" / "retro.svg")).pixmap(64, 64))
        badge.setFixedSize(72, 72)
        heading_row.addWidget(badge)
        heading = QLabel("Your GIS.\nNow with more bevel.")
        heading.setObjectName("retro95Heading")
        heading_row.addWidget(heading, 1)
        body.addLayout(heading_row)
        description = QLabel("Silver buttons. Navy selections. Pixel icons.\nAll the spatial analysis power of today.")
        description.setWordWrap(True)
        body.addWidget(description)
        self.pixel_check = QCheckBox("Use classic pixel icons for common tools")
        self.pixel_check.setChecked(self.settings.value(PREFIX + "pixel_icons", True, type=bool))
        self.pixel_check.toggled.connect(self.set_pixel_icons)
        body.addWidget(self.pixel_check)
        note = QLabel("Your choice is remembered next time QGIS starts.\nmacOS window frames and the system menu stay native.")
        note.setWordWrap(True)
        body.addWidget(note)
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        body.addWidget(line)
        self.status = QLabel()
        self.status.setObjectName("retro95Status")
        body.addWidget(self.status)
        row = QHBoxLayout()
        self.mode_button = QPushButton()
        self.mode_button.setDefault(True)
        self.mode_button.clicked.connect(lambda: self.action.setChecked(not self.theme.enabled))
        row.addWidget(self.mode_button, 1)
        close = QPushButton("Close")
        close.clicked.connect(self.dialog.hide)
        row.addWidget(close)
        body.addLayout(row)
        outer.addLayout(body)
        footer = QLabel("  READY.                                      32-BIT ENERGY.  ")
        footer.setObjectName("retro95Footer")
        outer.addWidget(footer)

    def unload(self):
        # Keep the user's next-start preference, but restore the current session.
        self.theme.disable()
        if self.dialog is not None:
            self.dialog.close()
            self.dialog.deleteLater()
            self.dialog = None
        if self.action is not None:
            self.iface.removeToolBarIcon(self.action)
            self.iface.removePluginMenu(NAME, self.action)
            self.action.deleteLater()
            self.action = None
        if self.panel_action is not None:
            self.iface.removePluginMenu(NAME, self.panel_action)
            self.panel_action.deleteLater()
            self.panel_action = None
