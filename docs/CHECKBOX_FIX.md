# Checkbox audit and fix — 0.1.2

## Reproduced issue

The actual **Scale Bar Decoration** dialog uses a checkable `QGroupBox` for
**Enable Scale Bar**. Styling `QCheckBox::indicator` did not style this indicator.
The previous skin left only the native check mark, and no visible box when the
group was unchecked. The same issue affected `QgsCollapsibleGroupBox` headings.

![Original unchecked Scale Bar heading](checkboxes/scale-bar-qt6-before-unchecked.png)

## Changes

- Give `QCheckBox::indicator`, `QGroupBox::indicator`, and
  `QAbstractItemView::indicator` the same complete SVG frame and state artwork.
- Draw all four frame edges in the SVG. White bottom/right QSS borders alone can
  blend into white list, tree, or table backgrounds.
- Supply separate unchecked, checked, and mixed artwork, including disabled
  variants. Group boxes are two-state controls and have no mixed state.
- Use 16 × 16 logical-pixel indicators: they rasterize to an integral 24 × 24 at
  150% scaling. Increase the group title's margin and vertical padding so the
  indicator is not clipped above the widget at fractional scaling.
- Use a white menu check on selected navy rows and a gray check for disabled
  actions. Exclusive menu items retain radio-button artwork.
- Supply disabled radio-button artwork with a visible difference between states.

These are QSS and artwork changes. No event filter, replacement checkbox widget,
or change to the controls' checkability or model flags is installed by the plugin.
The generation source remains `scripts/generate_icons.py`.

## Checked scope

`tests/qgis_checkboxes.py` has five test methods covering rendering and input.
Its render matrix contains **68 combinations per run**:

- ordinary `QCheckBox`, checkable `QGroupBox`, and `QgsCollapsibleGroupBox`;
- checks in `QListWidget`, `QTreeWidget`, and `QTableWidget`;
- unchecked, checked, and mixed states where supported;
- disabled controls, disabled individual rows, and selected rows.

For each indicator, the check verifies that its rectangle fits within the widget,
all four frame edges are present, the face remains visible, and its mark matches
the requested state. Item-view geometry is captured from the same initialized
delegate option used by Qt to paint the row, rather than approximated from row
coordinates. Separate tests click normal/group/view checkboxes, verify disabled
rows cannot be toggled, and inspect selected menu and radio states.

The matrix passed on macOS with QGIS 3.44.15 / Qt 5.15.19 and QGIS 4.4.0 /
Qt 6.11.3 at scale 1, 1.5, and 2: **408 render combinations** across six runs.
Windows-native drawing and third-party custom-painted controls are unverified.

![Repaired standard controls and item views](checkboxes/after.png)

## Actual QGIS dialogs

`scripts/checkbox_desktop_check.py` opens QGIS's real Scale Bar Decoration dialog
through its action. It captures both checked and unchecked states, verifies a
visible unchecked face, clicks the indicator twice, and confirms the group changes
state. The dialog is rejected without applying decoration settings. It then unloads
the plugin and follows the application's normal close path.

This passed with both installed QGIS 3.44.15 and 4.4.0 desktop applications using
temporary offscreen profiles. See `checkboxes/desktop-check-qt5.json` and
`checkboxes/desktop-check-qt6.json`.

![Repaired unchecked Scale Bar heading in QGIS 4](checkboxes/scale-bar-qt6-after-unchecked.png)

## Reproduce

```sh
python3 scripts/qgis_python.py tests/qgis_checkboxes.py --gallery
QT_SCALE_FACTOR=1.5 python3 scripts/qgis_python.py tests/qgis_checkboxes.py
QT_SCALE_FACTOR=2 python3 scripts/qgis_python.py tests/qgis_checkboxes.py
QGIS_APP=/Applications/QGIS.app python3 scripts/qgis_python.py tests/qgis_checkboxes.py
python3 scripts/run_desktop_check.py scripts/checkbox_desktop_check.py
QGIS_APP=/Applications/QGIS.app python3 scripts/run_desktop_check.py scripts/checkbox_desktop_check.py
```

The existing lifecycle/restoration and toolbar checks remain separate. GitHub
Actions runs the packaging/syntax checks; it does not run these QGIS checks.

References: [Qt indicator subcontrols](https://doc.qt.io/qt-6/stylesheet-reference.html),
[checkable group-box styling](https://doc.qt.io/qt-6/stylesheet-examples.html#customizing-qgroupbox).
