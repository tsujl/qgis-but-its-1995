"""QGIS but it’s 1995 — a reversible, deliberately old-fashioned skin."""


def classFactory(iface):
    from .plugin import RetroPlugin
    return RetroPlugin(iface)
