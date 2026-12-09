"""Run in Rhino 9 Python with __rhino_doc__ and GLB_OUTPUT in scope."""
import json
import math
import struct
from pathlib import Path

import Rhino
from System.Drawing import Color

doc = __rhino_doc__
doc.ModelUnitSystem = Rhino.UnitSystem.Meters
palette = {
    "cranberry": (0.53, 0.022, 0.039),
    "ivory": (0.82, 0.68, 0.46),
    "rubber": (0.033, 0.049, 0.066),
    "metal": (0.18, 0.24, 0.31),
    "glass": (0.064, 0.20, 0.24),
    "amber": (1.0, 0.47, 0.066),
    "rear": (0.77, 0.035, 0.02),
}
batches = {name: Rhino.Geometry.Mesh() for name in palette}


def prism(bottom, top, color):
    count = len(bottom)
    item = Rhino.Geometry.Mesh()
    points = [Rhino.Geometry.Point3d(x, -z, y) for x, y, z in bottom + top]
    center = Rhino.Geometry.Point3d(*(sum(getattr(p, c) for p in points) / len(points) for c in "XYZ"))
    for point in points:
        item.Vertices.Add(point)

    def face(a, b, c):
        normal = Rhino.Geometry.Vector3d.CrossProduct(points[b] - points[a], points[c] - points[a])
        dot = normal * (points[a] - center)
        if dot < 0:
            item.Faces.AddFace(a, c, b)
        else:
            item.Faces.AddFace(a, b, c)

    for i in range(1, count - 1):
        face(0, i + 1, i)
        face(count, count + i, count + i + 1)
    for i in range(count):
        j = (i + 1) % count
        face(i, j, j + count)
        face(i, j + count, i + count)
    item.Normals.ComputeNormals()
    batches[color].Append(item)


def body(y, length, width, base, tint, crown_width=None, nose_drop=0, height=0.10):
    def outline(radius, altitude, drop):
        back = y - length / 2
        front = y + length / 2
        corner = min(0.18, length * 0.22)
        return [(-radius, altitude, back + corner), (-radius + corner, altitude, back),
                (radius - corner, altitude, back), (radius, altitude, back + corner),
                (radius, altitude - drop, front - corner), (radius - corner, altitude - drop, front),
                (-radius + corner, altitude - drop, front), (-radius, altitude - drop, front - corner)]
    prism(outline(width / 2, base, 0), outline((crown_width or width) / 2, base + height, nose_drop), tint)


def block(x, y, z, w, h, length, color):
    def rim(y_level):
        return [(x - w / 2, y_level, z + length / 2), (x - w / 2, y_level, z - length / 2),
                (x + w / 2, y_level, z - length / 2), (x + w / 2, y_level, z + length / 2)]
    prism(rim(y - h / 2), rim(y + h / 2), color)


def track_pod(x):
    rim = [(0.00, -1.11), (0.00, 1.04), (0.19, 1.27), (0.46, 0.99),
           (0.47, -1.0), (0.18, -1.24)]
    def side(x_side):
        return [(x_side, y, z) for y, z in rim]
    prism(side(x - 0.225), side(x + 0.225), "rubber")
    for knob in range(9):
        z = -0.96 + knob * 0.231
        block(x, 0.471, z, 0.432, 0.041, 0.065, "metal")
    for z, radius in [(-0.79, 0.176), (-0.27, 0.145), (0.27, 0.145), (0.79, 0.176)]:
        outside = 1 if x > 0 else -1
        def hub(xs):
            return [(xs, 0.235 + math.sin(j * math.tau / 12) * radius,
                     z + math.cos(j * math.tau / 12) * radius) for j in range(12)]
        inner, outer = x + outside * 0.204, x + outside * 0.255
        prism(hub(min(inner, outer)), hub(max(inner, outer)), "metal")


body(0, 2.72, 1.74, 0.34, "metal", height=0.22)
body(0.05, 2.61, 1.67, 0.52, "cranberry", nose_drop=0.10, height=0.27)
body(0.07, 2.34, 1.71, 0.635, "ivory", height=0.058)
body(0.86, 0.87, 1.48, 0.76, "cranberry", 1.28, 0.11, height=0.26)
body(-0.20, 1.27, 1.31, 0.805, "glass", 1.14, 0.10, height=0.61)
body(-0.20, 1.40, 1.27, 1.40, "cranberry", 1.10, 0.04, height=0.13)
body(-0.93, 0.51, 1.49, 0.79, "ivory", height=0.09)
block(0, 0.56, 1.35, 1.52, 0.105, 0.13, "metal")
block(0, 0.54, -1.34, 1.48, 0.11, 0.12, "metal")
block(0, 1.56, -0.12, 0.59, 0.12, 0.27, "metal")
block(0, 1.66, -0.12, 0.51, 0.10, 0.21, "amber")
block(0, 0.91, -1.10, 0.41, 0.064, 0.26, "metal")
for x in [-0.82, 0.82]:
    track_pod(x)
for x in [-0.57, 0.57]:
    block(x, 0.79, 1.27, 0.27, 0.11, 0.17, "amber")
    block(x, 0.785, -1.31, 0.23, 0.106, 0.12, "rear")
    block(x * 0.99, 1.12, 0.20, 0.056, 0.52, 0.068, "ivory")
    block(x * 1.02, 1.10, -0.69, 0.068, 0.53, 0.076, "cranberry")


blob = bytearray()
views, accessors, prims, materials = [], [], [], []


def upload(data, target):
    while len(blob) % 4:
        blob.append(0)
    index = len(views)
    views.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(data), target=target))
    blob.extend(data)
    return index


def float_accessor(values, bounds=False):
    data = struct.pack("<" + "f" * (3 * len(values)), *(c for v in values for c in v))
    accessor = dict(bufferView=upload(data, 34962), componentType=5126, count=len(values), type="VEC3")
    if bounds:
        accessor["min"] = [min(v[axis] for v in values) for axis in range(3)]
        accessor["max"] = [max(v[axis] for v in values) for axis in range(3)]
    accessors.append(accessor)
    return len(accessors) - 1


for name, tint in palette.items():
    part = batches[name]
    part.Faces.ConvertQuadsToTriangles()
    layer = Rhino.DocObjects.Layer()
    layer.Name = "Patrol - " + name
    layer.Color = Color.FromArgb(*(round((v ** (1 / 2.2)) * 255) for v in tint))
    layer_index = doc.Layers.Add(layer)
    attributes = Rhino.DocObjects.ObjectAttributes()
    attributes.LayerIndex = layer_index
    attributes.Name = name
    doc.Objects.AddMesh(part, attributes)
    pbr = dict(baseColorFactor=[*tint, 1.0], metallicFactor=0.38 if name in ("cranberry", "metal") else 0.06,
               roughnessFactor=0.29 if name == "glass" else 0.53)
    material = dict(name=name, pbrMetallicRoughness=pbr, doubleSided=True)
    if name in ("amber", "rear"):
        material["emissiveFactor"] = [c * 0.42 for c in tint]
    material_index = len(materials)
    materials.append(material)
    positions, normals = [], []
    for face in part.Faces:
        vertices = [part.Vertices[idx] for idx in (face.A, face.B, face.C)]
        coords = [Rhino.Geometry.Point3d(v.X, v.Z, -v.Y) for v in vertices]
        n = Rhino.Geometry.Vector3d.CrossProduct(coords[1] - coords[0], coords[2] - coords[0])
        if not n.Unitize():
            continue
        positions.extend((v.X, v.Y, v.Z) for v in coords)
        normals.extend((n.X, n.Y, n.Z) for _ in range(3))
    prims.append(dict(attributes=dict(POSITION=float_accessor(positions, True), NORMAL=float_accessor(normals)),
                      material=material_index, mode=4))

gltf = dict(asset=dict(version="2.0", generator="Rhino 9 RhinoCommon"), scene=0,
            scenes=[dict(nodes=[0])], nodes=[dict(mesh=0, name="Pine Ridge Patrol")],
            meshes=[dict(primitives=prims)], accessors=accessors, bufferViews=views,
            materials=materials, buffers=[dict(byteLength=len(blob))])
manifest = json.dumps(gltf, separators=(",", ":")).encode("utf8")
manifest += b" " * (-len(manifest) % 4)
while len(blob) % 4:
    blob.append(0)
header = struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(manifest) + 8 + len(blob))
chunks = struct.pack("<II", len(manifest), 0x4E4F534A) + manifest + struct.pack("<II", len(blob), 0x004E4942) + blob
Path(GLB_OUTPUT).write_bytes(header + chunks)
doc.Views.Redraw()
print("Rhino 9 patrol car: {} material batches, {} GLB bytes".format(len(prims), len(header + chunks)))
