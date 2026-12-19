"""Checkbox render and interaction checks using real Qt and QGIS widgets.

Run with QGIS Python, optionally with QT_SCALE_FACTOR=1.5 or 2.
"""
from pathlib import Path
import sys
import unittest

from qgis.core import QgsApplication, Qgis
from qgis.gui import QgsCollapsibleGroupBox
from qgis.PyQt.QtCore import Qt, QPoint, qVersion
from qgis.PyQt.QtTest import QTest
from qgis.PyQt.QtWidgets import (
    QCheckBox, QDialog, QGridLayout, QGroupBox, QLabel, QListWidget, QListWidgetItem,
    QMenu, QRadioButton, QStyle, QStyledItemDelegate, QStyleOptionButton,
    QStyleOptionGroupBox, QStyleOptionViewItem, QTableWidget, QTableWidgetItem,
    QTreeWidget, QTreeWidgetItem, QVBoxLayout,
)
from qgis_but_its_1995.theme import stylesheet
from qgis_but_its_1995.plugin import QAction
try:
    from qgis.PyQt.QtGui import QActionGroup
except ImportError:
    from qgis.PyQt.QtWidgets import QActionGroup

app = QgsApplication([], False)
app.initQgis()
app.setStyleSheet(stylesheet())
ROOT = Path(__file__).resolve().parents[1]
STATES = (Qt.CheckState.Unchecked, Qt.CheckState.Checked, Qt.CheckState.PartiallyChecked)
KINDS = ("checkbox", "group", "collapsible", "list", "tree", "table")


class AuditDelegate(QStyledItemDelegate):
    """Record the same initialized option Qt uses for the actual item paint."""
    indicator_rect = None

    def paint(self, painter, option, index):
        initialized = QStyleOptionViewItem(option)
        self.initStyleOption(initialized, index)
        widget = initialized.widget
        self.indicator_rect = widget.style().subElementRect(
            QStyle.SubElement.SE_ItemViewItemCheckIndicator, initialized, widget)
        super().paint(painter, option, index)


class Control:
    def __init__(self, kind, state, disabled=False, selected=False, row_disabled=False):
        self.kind, self.state = kind, state
        self.disabled = disabled or row_disabled
        self.item = None
        if kind == "checkbox":
            self.widget = QCheckBox("Option")
            self.widget.setTristate(True)
            self.widget.setCheckState(state)
        elif kind in ("group", "collapsible"):
            cls = QGroupBox if kind == "group" else QgsCollapsibleGroupBox
            self.widget = cls("Enable option")
            self.widget.setCheckable(True)
            self.widget.setChecked(state != Qt.CheckState.Unchecked)
            layout = QVBoxLayout(self.widget)
            self.child = QCheckBox("Child setting")
            layout.addWidget(self.child)
            if kind == "collapsible":
                self.widget.setCollapsed(False)
        elif kind == "list":
            self.widget = QListWidget()
            self.item = QListWidgetItem("Option")
            self.widget.addItem(self.item)
            self.item.setCheckState(state)
        elif kind == "tree":
            self.widget = QTreeWidget()
            self.widget.setHeaderHidden(True)
            self.item = QTreeWidgetItem(["Option"])
            self.widget.addTopLevelItem(self.item)
            self.item.setCheckState(0, state)
        else:
            self.widget = QTableWidget(1, 1)
            self.widget.horizontalHeader().hide()
            self.widget.verticalHeader().hide()
            self.item = QTableWidgetItem("Option")
            self.item.setCheckState(state)
            self.widget.setItem(0, 0, self.item)
        self.widget.setEnabled(not disabled)
        self.widget.resize(220, 75 if self.item else self.widget.sizeHint().height())
        if self.item:
            self.delegate = AuditDelegate(self.widget)
            self.widget.setItemDelegate(self.delegate)
            if row_disabled:
                self.item.setFlags(self.item.flags() & ~Qt.ItemFlag.ItemIsEnabled)
            self.widget.show()
            app.processEvents()
            self.widget.clearSelection()
            self.item.setSelected(selected)
        else:
            self.widget.show()
        app.processEvents()

    def rect_and_surface(self):
        w = self.widget
        if self.kind == "checkbox":
            option = QStyleOptionButton()
            w.initStyleOption(option)
            return w.style().subElementRect(QStyle.SubElement.SE_CheckBoxIndicator, option, w), w
        if self.kind in ("group", "collapsible"):
            option = QStyleOptionGroupBox()
            w.initStyleOption(option)
            return w.style().subControlRect(QStyle.ComplexControl.CC_GroupBox, option,
                                             QStyle.SubControl.SC_GroupBoxCheckBox, w), w
        w.viewport().repaint()
        assert self.delegate.indicator_rect is not None
        return self.delegate.indicator_rect, w.viewport()

    def dispose(self):
        self.widget.close()
        self.widget.deleteLater()


def indicator_pixels(control):
    rect, surface = control.rect_and_surface()
    if rect.isEmpty() or not surface.rect().contains(rect):
        raise AssertionError(f"Indicator clipped: {control.kind} {rect} in {surface.rect()}")
    image = surface.grab().toImage()
    ratio = image.devicePixelRatio()
    x0, y0 = round(rect.left()*ratio), round(rect.top()*ratio)
    x1, y1 = round((rect.right()+1)*ratio), round((rect.bottom()+1)*ratio)
    return [[image.pixelColor(x, y).name() for x in range(x0, x1)]
            for y in range(y0, y1)], ratio


class CheckboxTests(unittest.TestCase):
    def test_frames_marks_and_disabled_states(self):
        cases = 0
        for kind in KINDS:
            states = STATES[:2] if kind in ("group", "collapsible") else STATES
            for state in states:
                for disabled, selected, row_disabled in (
                    ((False, False, False), (True, False, False)) if kind in KINDS[:3]
                    else ((False, False, False), (True, False, False),
                          (False, True, False), (False, False, True),
                          (False, True, True), (True, True, False))
                ):
                    with self.subTest(kind=kind, state=state, disabled=disabled,
                                      selected=selected, row_disabled=row_disabled):
                        control = Control(kind, state, disabled, selected, row_disabled)
                        try:
                            pixels, ratio = indicator_pixels(control)
                            flat = [pixel for row in pixels for pixel in row]
                            edge = "#999999" if control.disabled else "#808080"
                            band = max(2, round(2*ratio))
                            edges = (
                                [p for row in pixels[:band] for p in row],
                                [p for row in pixels[-band:] for p in row],
                                [p for row in pixels for p in row[:band]],
                                [p for row in pixels for p in row[-band:]],
                            )
                            for side in edges:
                                self.assertGreaterEqual(side.count(edge), 3*ratio,
                                                        "One frame edge is missing")
                            face = "#c0c0c0" if control.disabled else "#ffffff"
                            self.assertGreaterEqual(flat.count(face), 20*ratio**2)
                            mark = "#606060" if control.disabled else "#000000"
                            if state == Qt.CheckState.Unchecked:
                                self.assertEqual(flat.count(mark), 0, "Stale check mark")
                            else:
                                self.assertGreaterEqual(flat.count(mark), 4*ratio**2)
                            cases += 1
                        finally:
                            control.dispose()
        print(f"{cases} checkbox state/render cases passed", flush=True)

    def test_checkbox_and_group_clicks(self):
        for kind in KINDS[:3]:
            with self.subTest(kind=kind):
                control = Control(kind, Qt.CheckState.Unchecked)
                w = control.widget
                if kind == "checkbox":
                    w.setTristate(False)
                rect, surface = control.rect_and_surface()
                QTest.mouseClick(surface, Qt.MouseButton.LeftButton, pos=rect.center())
                self.assertTrue(w.isChecked())
                if kind != "checkbox":
                    self.assertTrue(control.child.isEnabled())
                QTest.mouseClick(surface, Qt.MouseButton.LeftButton, pos=rect.center())
                self.assertFalse(w.isChecked())
                if kind != "checkbox":
                    self.assertFalse(control.child.isEnabled())
                w.setEnabled(False)
                QTest.mouseClick(surface, Qt.MouseButton.LeftButton, pos=rect.center())
                self.assertFalse(w.isChecked())
                control.dispose()

    def test_view_item_clicks_and_disabled_rows(self):
        for kind in KINDS[3:]:
            for disabled in (False, True):
                with self.subTest(kind=kind, row_disabled=disabled):
                    control = Control(kind, Qt.CheckState.Unchecked, row_disabled=disabled)
                    rect, surface = control.rect_and_surface()
                    QTest.mouseClick(surface, Qt.MouseButton.LeftButton, pos=rect.center())
                    state = (control.item.checkState(0) if kind == "tree"
                             else control.item.checkState())
                    self.assertEqual(state, Qt.CheckState.Unchecked if disabled else Qt.CheckState.Checked)
                    control.dispose()

    def test_selected_menu_check_is_visible(self):
        menu = QMenu()
        action = QAction("Checked option", menu)
        action.setCheckable(True)
        action.setChecked(True)
        menu.addAction(action)
        menu.popup(QPoint(0, 0))
        menu.setActiveAction(action)
        app.processEvents()
        image = menu.grab().toImage()
        rect = menu.actionGeometry(action)
        ratio = image.devicePixelRatio()
        colors = [image.pixelColor(x, y).name()
                  for y in range(round(rect.top()*ratio), round((rect.bottom()+1)*ratio))
                  for x in range(round(5*ratio), round(21*ratio))]
        self.assertIn("#000080", colors)
        self.assertGreaterEqual(colors.count("#ffffff"), 4*ratio**2)
        action.setChecked(False)
        app.processEvents()
        unchecked = menu.grab().toImage()
        whites = sum(unchecked.pixelColor(x, y).name() == "#ffffff"
                     for y in range(round(rect.top()*ratio), round((rect.bottom()+1)*ratio))
                     for x in range(round(5*ratio), round(21*ratio)))
        self.assertEqual(whites, 0, "Unchecked menu kept the selected check mark")
        action.setChecked(True)
        action.setEnabled(False)
        menu.setActiveAction(None)
        app.processEvents()
        disabled = menu.grab().toImage()
        marks = sum(disabled.pixelColor(x, y).name() == "#606060"
                    for y in range(round(rect.top()*ratio), round((rect.bottom()+1)*ratio))
                    for x in range(round(5*ratio), round(21*ratio)))
        self.assertGreaterEqual(marks, 4*ratio**2)
        menu.close()
        menu.deleteLater()

    def test_radio_and_exclusive_menu_states_are_distinct(self):
        for disabled in (False, True):
            radio = QRadioButton("Radio")
            radio.setEnabled(not disabled)
            radio.show()
            app.processEvents()
            option = QStyleOptionButton()
            radio.initStyleOption(option)
            rect = radio.style().subElementRect(QStyle.SubElement.SE_RadioButtonIndicator, option, radio)
            radio.setChecked(False)
            before = radio.grab().toImage()
            radio.setChecked(True)
            after = radio.grab().toImage()
            ratio = after.devicePixelRatio()
            changed = sum(before.pixelColor(x, y) != after.pixelColor(x, y)
                          for y in range(round(rect.top()*ratio), round((rect.bottom()+1)*ratio))
                          for x in range(round(rect.left()*ratio), round((rect.right()+1)*ratio)))
            self.assertGreaterEqual(changed, 4*ratio**2)
            radio.close()
            radio.deleteLater()
        menu = QMenu()
        group = QActionGroup(menu)
        group.setExclusive(True)
        actions = []
        for text in ("First", "Second"):
            action = QAction(text, group)
            action.setCheckable(True)
            menu.addAction(action)
            actions.append(action)
        actions[0].setChecked(True)
        actions[1].setChecked(True)
        self.assertFalse(actions[0].isChecked())
        self.assertTrue(actions[1].isChecked())
        menu.popup(QPoint(0, 0))
        menu.setActiveAction(actions[1])
        app.processEvents()
        image = menu.grab().toImage()
        ratio = image.devicePixelRatio()
        rect = menu.actionGeometry(actions[1])
        colors = [image.pixelColor(x, y).name()
                  for y in range(round(rect.top()*ratio), round((rect.bottom()+1)*ratio))
                  for x in range(round(5*ratio), round(21*ratio))]
        self.assertGreaterEqual(colors.count("#ffffff"), 4*ratio**2)
        self.assertGreaterEqual(colors.count("#000000"), 4*ratio**2)
        menu.close()
        menu.deleteLater()


def save_gallery():
    dialog = QDialog()
    layout = QGridLayout(dialog)
    keep = []
    for column, label in enumerate(("Unchecked", "Checked", "Mixed", "Disabled checked"), 1):
        layout.addWidget(QLabel(label), 0, column)
    for row, kind in enumerate(KINDS, 1):
        layout.addWidget(QLabel(kind), row, 0)
        for column, state in enumerate((*STATES, Qt.CheckState.Checked), 1):
            if kind in ("group", "collapsible") and state == Qt.CheckState.PartiallyChecked:
                layout.addWidget(QLabel("Two-state only"), row, column)
                continue
            control = Control(kind, state, disabled=column == 4)
            control.widget.setMinimumWidth(130)
            if control.item:
                control.widget.setFixedHeight(44)
            layout.addWidget(control.widget, row, column)
            keep.append(control)
    dialog.show()
    app.processEvents()
    assert dialog.grab().save(str(ROOT / "docs/checkboxes/after.png"))
    dialog.close()


if __name__ == "__main__":
    print("QGIS", Qgis.QGIS_VERSION, "Qt", qVersion(), "DPR", app.devicePixelRatio())
    result = unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(CheckboxTests))
    if "--gallery" in sys.argv:
        save_gallery()
    app.exitQgis()
    sys.exit(not result.wasSuccessful())
