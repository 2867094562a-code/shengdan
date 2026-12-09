"""Generate the two drivable snow-village vehicles."""
from pathlib import Path
from math import pi

import bpy

from build_festival_props import material, rounded_box, use_collection


def tire(name, x, y, z, black, rim):
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(x, y, z))
    pivot = bpy.context.object
    pivot.name = name
    for radius, depth, offset, mat in ((0.45, 0.33, 0, black), (0.24, 0.35, 0, rim),
                                        (0.10, 0.37, 0, black)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=radius, depth=depth)
        mesh = bpy.context.object
        mesh.name = name + " tread"
        mesh.parent = pivot
        mesh.location.x = offset
        mesh.rotation_euler.y = pi / 2
        mesh.data.materials.append(mat)


def export(collection, output):
    bpy.ops.object.select_all(action="DESELECT")
    by_material = {}
    for obj in collection.objects:
        if obj.type == "MESH" and obj.parent is None:
            by_material.setdefault(obj.data.materials[0], []).append(obj)
    for mat, meshes in by_material.items():
        if len(meshes) > 1:
            for obj in meshes:
                obj.select_set(True)
            bpy.context.view_layer.objects.active = meshes[0]
            bpy.ops.object.join()
            bpy.context.object.name = mat.name
            bpy.context.object.select_set(False)
    for obj in collection.objects:
        obj.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(output), export_format="GLB", use_selection=True)


def buggy(folder, mats):
    red, ice, black, gold, white, glass = mats
    collection = use_collection("Christmas trail buggy")
    rounded_box("Underframe", (0, 0, 0.44), (1.53, 2.55, 0.20), black)
    rounded_box("Red body", (0, 0.02, 0.68), (1.65, 2.34, 0.37), red, 0.095)
    rounded_box("Ivory hood", (0, -0.76, 0.90), (1.38, 0.88, 0.17), white, 0.05)
    rounded_box("Front bumper", (0, -1.24, 0.53), (1.57, 0.16, 0.15), black)
    rounded_box("Rear bumper", (0, 1.21, 0.54), (1.54, 0.17, 0.15), black)
    rounded_box("Seats", (0, 0.27, 0.95), (1.18, 0.42, 0.14), black)
    rounded_box("Backrest", (0, 0.49, 1.06), (1.13, 0.14, 0.41), black)
    rounded_box("Windshield", (0, -0.39, 1.20), (1.24, 0.095, 0.40), glass)
    for side in (-1, 1):
        rounded_box("Roll bar", (side * 0.62, 0.53, 1.24), (0.09, 0.10, 0.68), gold)
        rounded_box("Headlamp", (side * 0.50, -1.23, 0.79), (0.29, 0.11, 0.15), white)
        rounded_box("Taillamp", (side * 0.56, 1.2, 0.80), (0.23, 0.10, 0.12), gold)
        for end in (-1, 1):
            tire(("WheelL" if side < 0 else "WheelR") + ("Front" if end < 0 else "Rear"),
                 side * 0.83, end * 0.81, 0.45, black, gold)
    rounded_box("Roll hoop", (0, 0.56, 1.58), (1.35, 0.12, 0.12), gold)
    export(collection, folder / "village_trail_buggy.glb")


def crawler(folder, mats):
    red, ice, black, gold, white, glass = mats
    collection = use_collection("Northern lights snow crawler")
    rounded_box("Crawler chassis", (0, 0.04, 0.34), (1.43, 2.40, 0.26), black)
    rounded_box("Ice-blue body", (0, 0.04, 0.71), (1.5, 2.32, 0.52), ice, 0.10)
    rounded_box("Ivory hood", (0, -0.71, 0.97), (1.27, 0.72, 0.12), white)
    rounded_box("Open rear bench", (0, 0.45, 1.00), (1.20, 0.40, 0.18), black)
    rounded_box("Windshield", (0, -0.28, 1.26), (1.24, 0.083, 0.51), glass)
    rounded_box("Snow light bar", (0, -1.12, 0.83), (1.17, 0.16, 0.16), white)
    rounded_box("Roof rails", (0, 0.71, 1.29), (1.48, 0.09, 0.09), gold)
    for side in (-1, 1):
        x = side * 0.76
        rounded_box("Enclosed tread", (x, 0.04, 0.25), (0.40, 2.43, 0.49), black, 0.18)
        rounded_box("Tread guard", (x, 0.04, 0.46), (0.40, 2.22, 0.11), white)
        for n in (-0.77, 0, 0.77):
            bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.145, depth=0.035,
                                               location=(x + side * 0.21, n, 0.25), rotation=(0, pi / 2, 0))
            bpy.context.object.data.materials.append(gold)
        for end in (-1, 1):
            rounded_box("Tow loops", (side * 0.39, end * 1.18, 0.55), (0.19, 0.14, 0.13), red)
    export(collection, folder / "village_snow_crawler.glb")


def build(folder):
    mats = (
        material("Cranberry enamel", (0.64, 0.035, 0.095), 0.18),
        material("Glacier paint", (0.05, 0.33, 0.61), 0.21),
        material("Charcoal rubber", (0.032, 0.04, 0.051)),
        material("Brass fittings", (0.92, 0.62, 0.20), 0.40),
        material("Ivory finish", (0.97, 0.89, 0.73), 0.12),
        material("Blue-gray visor", (0.12, 0.26, 0.34), 0.56)
    )
    for mat in mats:
        # Blender 5.3's glTF exporter reads Principled inputs rather than viewport colors.
        mat.use_nodes = True
        surface = mat.node_tree.nodes.get("Principled BSDF")
        surface.inputs["Base Color"].default_value = mat.diffuse_color
        surface.inputs["Metallic"].default_value = mat.metallic
        surface.inputs["Roughness"].default_value = mat.roughness
    buggy(folder, mats)
    crawler(folder, mats)


if __name__ == "__main__":
    build(Path(__file__).resolve().parents[1] / "models")
