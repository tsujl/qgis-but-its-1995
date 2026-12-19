# Toolbar clipping fix — 0.1.1

## Cause

The original `QToolButton::menu-button` had a width and separator but no matching
right padding on the parent `MenuButtonPopup` button. Qt could paint the split
menu over the right side of the icon. The native indicators for `DelayedPopup`
and `InstantPopup` also overlapped icons that filled the entire configured size.

With a solid 24 × 24 diagnostic icon on Qt 6 at scale 1, the original split button
retained only 432 of 576 icon pixels: six columns were covered. The other two
popup modes retained 554 pixels. The plain button retained all 576 pixels.

Qt's fixed-width toolbar extension button (`qt_toolbar_ext_button`) also inherited
the general tool-button padding and border, obscuring its overflow chevron.

## Change

- Normal tool buttons: 4 px padding instead of 3 px. This leaves a bottom padding
  strip for the 4 px-high non-split menu indicator.
- `popupMode="1"` (split menu): 18 px right padding; the 13 px menu panel plus its
  1 px separator occupy 14 px, leaving the normal 4 px content padding.
- Split menu panel: explicitly positioned at the top right of the padding box.
- Non-split menu indicator: explicitly positioned at the bottom right of the
  padding box, outside the icon.
- Native toolbar extension: zero padding and margins, with a 1 px classic border,
  so the native overflow chevron fits within Qt's fixed width.

The rules adjust Qt's size hints without forcing a fixed icon size or changing
actions, popup modes, toolbar placement, or map data. A wider button can naturally
move more tools into Qt's overflow UI; those tools remain available there.

## Validation

`tests/qgis_toolbar.py` verifies three behaviors using real Qt widgets:

1. Solid diagnostic icons retain every pixel for icon sizes 16, 24, 32, and 48;
   plain/delayed/split/instant modes; and icon-only/text-beside/text-under layouts.
   This is 48 render cases per run. Split-menu rectangles also stay inside the
   button and do not intersect the diagnostic icon.
2. Clicking the main split-button area triggers the main action; clicking the
   arrow opens the menu without triggering that main action.
3. A narrow toolbar shows a visible overflow chevron and keeps hidden actions
   accessible through Qt's native extension behavior.

The suite was run on macOS with QGIS 3.44.15 / Qt 5.15.19 and QGIS 4.4.0 /
Qt 6.11.3, at scale factors 1, 1.5, and 2. Each run reports its actual device pixel
ratio. This is offscreen validation on macOS, not Windows-native validation.
The existing seven restoration/lifecycle tests were also rerun on both QGIS versions.

```sh
python3 scripts/qgis_python.py tests/qgis_toolbar.py --gallery
QT_SCALE_FACTOR=1.5 python3 scripts/qgis_python.py tests/qgis_toolbar.py
QT_SCALE_FACTOR=2 python3 scripts/qgis_python.py tests/qgis_toolbar.py
QGIS_APP=/Applications/QGIS.app python3 scripts/qgis_python.py tests/qgis_toolbar.py
```

Before and after (solid magenta squares are diagnostic icons, not plugin artwork):

![Before: menu affordances cover the diagnostic icons](toolbar/before.png)

![After: whole icons and separate menu affordances](toolbar/after.png)

The QGIS 4.4 desktop screenshots were regenerated using the corrected skin.
Windows-native rendering and third-party widgets with their own size constraints
remain unverified.

Reference: [Qt's QToolButton stylesheet example](https://doc.qt.io/qt-6/stylesheet-examples.html#customizing-qtoolbutton).
