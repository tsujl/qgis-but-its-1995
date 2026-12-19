# QGIS but it’s 1995

QGIS, but the UI never made it past 1995.

A reversible Windows 95 inspired interface theme for QGIS: silver controls,
raised buttons, navy selections, and original pixel icons.

**[Download the installable ZIP — v0.1.2](https://github.com/tsujl/qgis-but-its-1995/raw/refs/heads/main/downloads/qgis_but_its_1995-0.1.2.zip)** ·
[日本語のインストール手順](docs/INSTALL_ja.md)

![QGIS main window with the 1995 theme and an Auckland basemap](docs/screenshots/main-window.png)

QGIS main window, displaying Auckland, New Zealand. Basemap: TopPlusOpen grayscale,
© [BKG](https://www.bkg.bund.de) (2026),
[dl-de/by-2-0](https://www.govdata.de/dl-de/by-2-0);
[data sources](https://sg.geodatenzentrum.de/web_public/gdz/datenquellen/datenquellen_topplusopen.pdf),
including © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright).
The basemap is a separate layer chosen for this screenshot.

Version 0.1.2 fixes missing checkbox frames on group headings and unifies ordinary,
item-view, mixed, and disabled check states. See [the checkbox audit](docs/CHECKBOX_FIX.md).
Version 0.1.1 fixes toolbar icons covered by popup arrows and restores the native
overflow chevron. See [the fix and render checks](docs/TOOLBAR_FIX.md).

## Install

1. Download [qgis_but_its_1995-0.1.2.zip](https://github.com/tsujl/qgis-but-its-1995/raw/refs/heads/main/downloads/qgis_but_its_1995-0.1.2.zip).
2. In QGIS, open **Plugins → Manage and Install Plugins → Install from ZIP**.
3. Select the downloaded ZIP and install it.
4. Enable **QGIS but it’s 1995**. The classic skin activates immediately on first use.

The installation ZIP is distributed directly from this public repository. There
are no GitHub releases or QGIS plugin-catalog publication. GitHub's **Code → Download
ZIP** downloads the source repository; use the installation ZIP linked above, or
build it from source with `python3 scripts/build_plugin.py`.

## Use

- Click the **95 CRT icon** in the Plugins toolbar to switch between 1995 and the present.
- Open **Plugins → QGIS but it’s 1995 → Control Panel…** for a larger switch and the pixel icon option.
- The selected mode and icon preference are remembered for the next QGIS start.
- Disabling or uninstalling the plugin restores the current session's appearance.

![The plugin's control panel](docs/control-panel.png)

## What changes

- Gray button faces, white highlights, dark hard edges, inset text fields.
- Classic tabs, table headers, checkboxes, radio buttons, scrollbars, sliders, menus, and tooltips.
- Navy titles for **docked** panels and navy selection highlights.
- Locally available Tahoma / Microsoft Sans Serif / Arial, with font fallback. No font downloads.
- Optional original pixel icons on common QGIS actions: project files, zoom, pan,
  identify, selection, attribute table, editing, measurement, layers, and Python console.
- A compact, keyboard-operable, classic control panel.

![QGIS Project Properties CRS dialog with the 1995 theme](docs/screenshots/project-crs.png)

Project Properties → CRS: themed lists, controls, and selection highlights.
These two screenshots were supplied by the project author. See
[screenshot credits](docs/SCREENSHOT_CREDITS.md) for the source images and basemap attribution.

The plugin appends a marked Qt stylesheet block and temporarily replaces selected
`QAction` icons. It does not switch Qt's global platform style, modify project files,
change map symbology, or write to QGIS's own theme preferences. Only its two
preferences under `qgis_but_its_1995/` are persisted.
As with other GUI layout changes, QGIS may mark the current project modified when
the canvas resizes. The plugin does not clear that flag or automatically save it.

## Scope and limitations

- Targets QGIS 3.40–4.x. Tested locally with QGIS **3.44.15 / Qt 5** and
  **4.4.0 / Qt 6** on macOS; Windows and Linux have not been checked.
- Native macOS menu bars, OS title bars, native file dialogs, and floating dock
  window decorations retain their system appearance.
- QSS covers Qt Widgets. Qt Quick/QML, embedded web views, custom-painted controls,
  and widgets with their own overriding stylesheet may retain their original look.
- This is a Windows 95 **inspired** skin, not an exact Windows UI emulator. Smaller
  type and compact desktop spacing are intentional. No Windows fonts or Microsoft
  artwork are bundled.
- Icons cover selected common actions, not every QGIS or third-party plugin icon.
- If another theme replaces the application stylesheet while 1995 mode is on,
  toggle the mode off and on to reapply it. Disable this skin before choosing a
  different theme. Removing this skin retains unrelated styles; icons subsequently
  changed by another plugin are left alone.
- Native dark appearance plus the light classic skin can expose custom widgets
  that draw their own colors. Check the dialogs you use before a long session.

## Development

No extra runtime dependencies beyond QGIS/PyQt. Runtime imports use `qgis.PyQt` and
support both Qt 5 and Qt 6.

```sh
python3 -m unittest discover -s tests -v
python3 -m compileall -q qgis_but_its_1995 scripts tests
python3 scripts/build_plugin.py
```

On this Mac, run the Qt/QGIS integration tests in a disposable offscreen profile:

```sh
python3 scripts/qgis_python.py tests/qgis_runtime.py
QGIS_APP=/Applications/QGIS.app python3 scripts/qgis_python.py tests/qgis_runtime.py
python3 scripts/run_desktop_check.py
```

`QGIS_APP` selects an installed macOS QGIS bundle. The desktop check loads the
plugin through QGIS's actual plugin loader, generates screenshots, toggles the skin,
and unloads it. All test profiles are temporary. The desktop test disables the
password helper **only in its disposable profile** to avoid macOS Keychain prompts.
The plugin does not change authentication settings.

## Fictional demo map

![1995 Island: landforms shaped like 9 and 5](docs/qgis-1995.png)

**1995 Island** consists of two fictional landforms shaped like **9** and **5**.
Open [the demo project](docs/demo/1995-island.qgz) with
[its GeoPackage](docs/demo/1995-island.gpkg) in the same folder to explore the map.
The theme itself does not create or replace map layers.

This demo map is **entirely fictional**, generated by hand-defined digit
paths in `scripts/demo_island.py` and captured by `scripts/desktop_check.py`.
The land and illustrative inset contours are saved in `docs/demo/1995-island.gpkg`.
It uses no external geospatial data or real elevation values. See
[validation](docs/VALIDATION.md) for checked behavior and limits.

[note article draft and image guide](docs/note/PUBLISHING.md) ·
[1280 × 670 cover image](docs/note-cover.png)

CI checks Python syntax and the completeness/reproducibility of the installation
archive. Local QGIS runtime checks are separate; CI does not claim to launch QGIS.
The CI ZIP is an Actions artifact, not a GitHub release.

Original pixel SVG artwork is generated by `scripts/generate_icons.py` and committed
with the plugin. The theme uses a silver/navy palette and hard bevels.

## License

GPL-3.0-or-later. See [LICENSE](LICENSE) and [COPYING](COPYING).
Third-party map content in screenshots retains its own licence; see
[screenshot credits](docs/SCREENSHOT_CREDITS.md).
An independent theme project; not affiliated with Microsoft or the QGIS project.
