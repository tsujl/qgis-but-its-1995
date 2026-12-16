"""Original, entirely fictional digit-shaped islands for screenshots.

Contours are illustrative inset coastlines, not measurements or a real DEM.
The 9 and 5 are hand-defined paths; no font outlines or third-party map assets.
"""
import math
from pathlib import Path

from qgis.core import (
    QgsFeature, QgsField, QgsGeometry, QgsPointXY, QgsVectorLayer,
    QgsFillSymbol, QgsLineSymbol, QgsVectorFileWriter, QgsProject,
)
from qgis.PyQt.QtCore import QVariant


def bezier(a, b, c, d, count=90):
    points = []
    for i in range(count + 1):
        t = i / count
        points.append(QgsPointXY(*[
            (1-t)**3 * a[j] + 3*(1-t)**2*t*b[j] + 3*(1-t)*t*t*c[j] + t**3*d[j]
            for j in (0, 1)
        ]))
    return points


def roughen(geometry):
    """Small smooth normal displacements preserve the readable digit skeleton."""
    geometry = geometry.densifyByDistance(36)
    polygons = geometry.asMultiPolygon() if geometry.isMultipart() else [geometry.asPolygon()]
    output = []
    for polygon in polygons:
        rings = []
        for ring in polygon:
            vertices = ring[:-1]
            points = []
            for i, p in enumerate(vertices):
                a, b = vertices[i-1], vertices[(i+1) % len(vertices)]
                dx, dy = b.x()-a.x(), b.y()-a.y()
                length = math.hypot(dx, dy) or 1
                displacement = (18*math.sin(p.x()/155 + p.y()/230)
                                + 11*math.sin(p.x()/77 - p.y()/147)
                                + 6*math.cos(p.x()/41 + p.y()/63))
                points.append(QgsPointXY(p.x() - dy/length*displacement,
                                         p.y() + dx/length*displacement))
            points.append(points[0])
            rings.append(points)
        output.append(rings)
    result = QgsGeometry.fromMultiPolygonXY(output)
    if not result.isGeosValid():
        result = result.makeValid()
    return result


def island_geometries():
    ellipse = [QgsPointXY(1900 + 1120*math.cos(i*2*math.pi/240),
                          3650 + 1120*math.sin(i*2*math.pi/240)) for i in range(241)]
    nine_loop = QgsGeometry.fromPolylineXY(ellipse).buffer(365, 28)
    nine_tail = QgsGeometry.fromPolylineXY(bezier(
        (3020,3650), (3130,2300), (2810,720), (1340,480)
    )).buffer(365, 28)
    nine = roughen(nine_loop.combine(nine_tail))

    five_path = [QgsPointXY(8000,4780), QgsPointXY(5920,4780), QgsPointXY(5680,2930)]
    five_path += bezier((5680,2930), (7150,3520), (8310,2900), (8130,1610))[1:]
    five_path += bezier((8130,1610), (7950,250), (6300,20), (5500,760))[1:]
    five = roughen(QgsGeometry.fromPolylineXY(five_path).buffer(365, 28))
    return nine, five


def _persist(layer, destination, name, first=False):
    options = QgsVectorFileWriter.SaveVectorOptions()
    options.driverName = "GPKG"
    options.fileEncoding = "UTF-8"
    options.layerName = name
    options.actionOnExistingFile = (QgsVectorFileWriter.ActionOnExistingFile.CreateOrOverwriteFile
                                    if first else QgsVectorFileWriter.ActionOnExistingFile.CreateOrOverwriteLayer)
    result = QgsVectorFileWriter.writeAsVectorFormatV3(
        layer, str(destination), QgsProject.instance().transformContext(), options)
    if result[0] != QgsVectorFileWriter.WriterError.NoError:
        raise RuntimeError(f"Cannot save fictional demo layer: {result}")
    loaded = QgsVectorLayer(str(destination) + "|layername=" + name, layer.name(), "ogr")
    if not loaded.isValid():
        raise RuntimeError("Cannot reopen fictional demo GeoPackage")
    return loaded


def create_demo_layers(destination=None):
    islands = island_geometries()
    land = QgsVectorLayer("MultiPolygon?crs=EPSG:3857", "1995 Island - fictional land", "memory")
    land.dataProvider().addAttributes([QgsField("name", QVariant.String)])
    land.updateFields()
    features = []
    for digit, geometry in zip(("Nine Island", "Five Island"), islands):
        assert geometry.isGeosValid() and not geometry.isEmpty()
        feature = QgsFeature(land.fields())
        feature.setAttribute("name", digit)
        feature.setGeometry(geometry)
        features.append(feature)
    land.dataProvider().addFeatures(features)
    land.updateExtents()

    contours = QgsVectorLayer("MultiLineString?crs=EPSG:3857", "Illustrative contours - fictional", "memory")
    contours.dataProvider().addAttributes([QgsField("level", QVariant.Int)])
    contours.updateFields()
    features = []
    for geometry in islands:
        for index, inset in enumerate((48, 96, 144, 192, 240, 288, 330), 1):
            inner = geometry.buffer(-inset, 16)
            if inner.isEmpty():
                continue
            # Smoothing only the illustrative contour avoids overlapping rings.
            inner = inner.simplify(9).smooth(2, .22)
            polygons = inner.asMultiPolygon() if inner.isMultipart() else [inner.asPolygon()]
            for polygon in polygons:
                feature = QgsFeature(contours.fields())
                feature.setAttribute("level", index)
                feature.setGeometry(QgsGeometry.fromMultiPolylineXY(polygon))
                features.append(feature)
    contours.dataProvider().addFeatures(features)
    contours.updateExtents()
    if destination:
        destination = Path(destination)
        destination.parent.mkdir(parents=True, exist_ok=True)
        land = _persist(land, destination, "land", first=True)
        contours = _persist(contours, destination, "illustrative_contours")

    land.renderer().setSymbol(QgsFillSymbol.createSimple({
        "color": "218,222,181", "outline_color": "69,92,63", "outline_width": "0.45"}))
    contours.renderer().setSymbol(QgsLineSymbol.createSimple({
        "line_color": "142,115,75", "line_width": "0.22"}))
    for layer in (land, contours):
        layer.setAbstract("Entirely fictional 95-shaped islands. Hand-drawn digit paths and illustrative inset contours; not surveyed terrain or a real DEM.")
    return land, contours
