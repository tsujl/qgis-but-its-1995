"""Build an installable plugin ZIP, not a GitHub release."""
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "qgis_but_its_1995"


def build(destination=None):
    destination = Path(destination) if destination else ROOT / "dist/qgis_but_its_1995.zip"
    destination.parent.mkdir(parents=True, exist_ok=True)
    files = sorted(p for p in PACKAGE.rglob("*") if p.is_file()
                   and "__pycache__" not in p.parts and p.suffix not in (".pyc", ".pyo")
                   and p.name != ".DS_Store")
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
