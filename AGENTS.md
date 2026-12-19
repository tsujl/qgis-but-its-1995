# Project conventions

- Preserve the display name **QGIS but it’s 1995** and package `qgis_but_its_1995`.
- The user has requested public GitHub publication. Keep the repository public.
  Do not create releases, tags for releases, or publish to the QGIS plugin catalog
  unless the user requests it.
- Use `qgis.PyQt` and support Qt 5/QGIS 3 and Qt 6/QGIS 4.
- Keep skin changes reversible. Own only the marked QSS block and selected icon
  replacements. Do not change map data, renderers, native OS chrome, or credentials.
- Use original pixel assets and local fonts. No network requests in plugin code.
- Keep runtime validation separate from the packaging-only CI checks.
- 日本語の読点は「，」，句点は「．」を使う．
