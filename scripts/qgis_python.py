"""Use installed macOS QGIS Python with a disposable, offscreen profile."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def main():
    contents = Path(os.environ.get("QGIS_APP", "/Applications/QGIS-4.4.app")) / "Contents"
    resources = contents / "Resources"
    python = contents / "MacOS/python3.12"
    versions = sorted(resources.glob("python3.*"))
    if not python.exists() or not versions:
        raise SystemExit("QGIS Python not found. Set QGIS_APP to an installed macOS .app.")
    env = os.environ.copy()
    env.update(
        PYTHONHOME=str(contents / "Frameworks"),
        PYTHONPATH=os.pathsep.join([
            str(Path(__file__).resolve().parents[1]), str(resources / "qgis/python"),
            *[str(p) for version in versions for p in (version, version / "site-packages")],
        ]),
        QT_QPA_PLATFORM="offscreen",
        QGIS_PREFIX_PATH=str(resources / "qgis"),
    )
    for candidate in (resources / "qgis/proj", resources / "proj", resources / "share/proj"):
        if (candidate / "proj.db").exists():
            env["PROJ_DATA"] = str(candidate)
    with tempfile.TemporaryDirectory(prefix="retro95-qgis-") as profile:
        env["QGIS_CUSTOM_CONFIG_PATH"] = profile
        return subprocess.call([str(python), *sys.argv[1:]], env=env)


if __name__ == "__main__":
    sys.exit(main())
