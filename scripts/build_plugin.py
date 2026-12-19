"""Build an installable plugin ZIP, not a GitHub release."""
import ast
from pathlib import Path
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "qgis_but_its_1995"


def build(destination=None):
    destination = Path(destination) if destination else ROOT / "dist/qgis_but_its_1995.zip"
    destination.parent.mkdir(parents=True, exist_ok=True)
    # Include runtime files and referenced artwork only, never repository contents.
    paths = {"__init__.py", "plugin.py", "theme.py", "metadata.txt", "assets/classic.qss"}
    qss = (PACKAGE / "assets/classic.qss").read_text(encoding="utf-8")
    paths.update("assets/" + asset for asset in re.findall(r'@ASSETS@/([^"\)]+)', qss))
    paths.add("assets/icons/retro.svg")
    # Read the icon mapping without importing QGIS into the packaging process.
    tree = ast.parse((PACKAGE / "theme.py").read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
                isinstance(target, ast.Name) and target.id == "ACTION_ICONS"
                for target in node.targets):
            paths.update("assets/icons/" + name + ".svg"
                         for name in ast.literal_eval(node.value).values())
    files = [PACKAGE / name for name in sorted(paths)]
    with zipfile.ZipFile(destination, "w", zipfile.ZIP_DEFLATED) as archive:
        for source in files:
            # Stable dates for reproducible local installation archives.
            entry = zipfile.ZipInfo(source.relative_to(ROOT).as_posix(), (2026, 12, 15, 0, 0, 0))
            entry.compress_type = zipfile.ZIP_DEFLATED
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, source.read_bytes())
        for name in ("LICENSE", "COPYING"):
            source = ROOT / name
            if source.exists():
                entry = zipfile.ZipInfo("qgis_but_its_1995/" + name, (2026, 12, 15, 0, 0, 0))
                entry.compress_type = zipfile.ZIP_DEFLATED
                entry.external_attr = 0o100644 << 16
                archive.writestr(entry, source.read_bytes())
    return destination


if __name__ == "__main__":
    print(build())
