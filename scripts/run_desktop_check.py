"""Launch a fresh desktop offscreen; no installed plugins or user settings."""
import os
from pathlib import Path
import plistlib
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
app = Path(os.environ.get("QGIS_APP", "/Applications/QGIS-4.4.app"))
with (app / "Contents/Info.plist").open("rb") as info:
    executable = plistlib.load(info)["CFBundleExecutable"]
env = os.environ.copy()
resources = app / "Contents/Resources"
versions = sorted(resources.glob("python3.*"))
env.update(
    QT_QPA_PLATFORM="offscreen", QT_SCALE_FACTOR="1", QT_QUICK_BACKEND="software",
    RETRO95_PROJECT_ROOT=str(ROOT),
    PYTHONHOME=str(app / "Contents/Frameworks"),
    PYTHONPATH=os.pathsep.join([
        str(ROOT), str(resources / "qgis/python"),
        *[str(p) for version in versions for p in (version, version / "site-packages")],
    ]),
)
with tempfile.TemporaryDirectory(prefix="retro95-desktop-") as directory:
    # QGIS 4 otherwise initializes macOS Keychain for a new profile before Python
    # starts. This disposable, offline visual test needs no credential storage.
    profile = Path(directory) / "profiles/retro95-test/qgis.org"
    profile.mkdir(parents=True)
    defaults = "[authentication]\nuse-password-helper=false\ngenerate-random-password-for-keychain=false\n"
    for filename in ("QGIS4.ini", "QGIS3.ini"):
        (profile / filename).write_text(defaults)
    result = subprocess.run([
        str(app / "Contents/MacOS" / executable), "--nologo", "--noplugins", "--noversioncheck",
        "--profiles-path", directory, "--profile", "retro95-test", "--lang", "en",
        "--code", str(ROOT / "scripts/desktop_check.py"),
    ], env=env, timeout=90)
    raise SystemExit(result.returncode)
