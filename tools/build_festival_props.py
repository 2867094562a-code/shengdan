"""Build the Christmas ski equipment and kitchen counter display in Blender."""
from pathlib import Path

import bpy
from mathutils import Vector


def material(name, color, metal=0.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.metallic = metal
    mat.roughness = 0.45
    return mat


def mesh_object(name, verts, faces, mat):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def rounded_box(name, center, dimensions, mat, bevel=0.025):
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    mod = obj.modifiers.new("Rounded edges", "BEVEL")
    mod.width = bevel
    mod.segments = 2
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return obj


def ring(name, center, radius, tube, mat):
    bpy.ops.mesh.primitive_torus_add(
        location=center, major_radius=radius, minor_radius=tube, major_segments=18, minor_segments=6
    )
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    return obj


def globe(name, center, scale, mat):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1, location=center)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    return obj


def use_collection(name):
    collection = bpy.data.collections.new(name)
    scene = bpy.context.scene
    scene.collection.children.link(collection)
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[collection.name]
    return collection


def export_collection(collection, target):
    bpy.ops.object.select_all(action="DESELECT")
    by_material = {}
    for obj in collection.objects:
        if obj.type == "MESH":
            by_material.setdefault(obj.data.materials[0], []).append(obj)
    for mat, meshes in by_material.items():
        if len(meshes) <= 1:
            continue
        for obj in meshes:
            obj.select_set(True)
        bpy.context.view_layer.objects.active = meshes[0]
        bpy.ops.object.join()
        bpy.context.object.name = mat.name
        bpy.context.object.select_set(False)
    for obj in collection.objects:
        obj.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(target), export_format="GLB", use_selection=True)


def build_skis(folder, red, brass, cream, charcoal):
    collection = use_collection("Aurora skis")
    for side in (-1, 1):
        y = side * 0.19
        profiles = [(-0.82, 0.053, 0.028), (-0.66, 0.079, 0.0), (-0.11, 0.058, 0.0),
                    (0.44, 0.075, 0.0), (0.74, 0.093, 0.029), (0.91, 0.068, 0.12), (0.99, 0.018, 0.18)]
        verts = []
        for x, width, z in profiles:
            verts.extend([(x, y - width, z), (x, y + width, z),
                          (x, y - width, z + 0.032), (x, y + width, z + 0.032)])
        faces = [(0, 2, 3, 1)]
        for index in range(0, len(verts) - 4, 4):
            faces.extend([(index, index + 1, index + 5, index + 4),
                          (index + 2, index + 6, index + 7, index + 3),
                          (index, index + 4, index + 6, index + 2),
                          (index + 1, index + 3, index + 7, index + 5)])
        n = len(verts)
        faces.append((n - 4, n - 3, n - 1, n - 2))
        obj = mesh_object("Red lacquer ski", verts, faces, red)
        bpy.context.view_layer.objects.active = obj
        obj.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.mesh.normals_make_consistent(inside=False)
        bpy.ops.object.mode_set(mode="OBJECT")
        obj.select_set(False)
        rounded_box("Ivory top stripe", (0.02, y, 0.032), (0.88, 0.039, 0.014), cream, 0.006)
        rounded_box("Front binding", (0.13, y, 0.067), (0.13, 0.13, 0.076), charcoal, 0.013)
        rounded_box("Heel binding", (-0.20, y, 0.059), (0.11, 0.12, 0.062), charcoal, 0.01)
        ring("Brass binding trim", (0.13, y, 0.11), 0.039, 0.008, brass)
    export_collection(collection, folder / "festival_skis.glb")


def build_counter(folder, red, brass, cream, charcoal):
    collection = use_collection("Kitchen serving counter")
    holly = material("Pine green ceramic", (0.07, 0.31, 0.20))
    orange = material("Clementine", (0.95, 0.26, 0.06))
    wooden = material("Maple board", (0.42, 0.19, 0.07))
    rounded_box("Serving board", (0, 0, 0.037), (1.16, 0.45, 0.074), wooden)
    rounded_box("Checked cloth", (-0.05, 0.018, 0.078), (0.68, 0.40, 0.014), red, 0.006)
    for i in range(-2, 3):
        rounded_box("Ivory cloth stripe", (-0.05 + i * 0.12, 0.018, 0.085), (0.021, 0.40, 0.006), cream, 0.002)
    for i, x in enumerate((-0.24, 0.03, 0.36)):
        ring("Ceramic dish rim", (x, 0, 0.108), 0.125, 0.013, holly if i % 2 else cream)
        globe("Spiced apple", (x + 0.024, -0.03, 0.146), (0.060, 0.062, 0.06), red if i % 2 else orange)
        globe("Orange garnish", (x - 0.045, 0.026, 0.117), (0.045, 0.037, 0.018), orange)
        stem = globe("Leaf", (x + 0.036, -0.023, 0.20), (0.035, 0.018, 0.008), holly)
        stem.rotation_euler = Vector((0.2, 0.15, i * 0.2))
    export_collection(collection, folder / "festival_kitchen_counter.glb")


def build(folder):
    props = (
        material("Cranberry lacquer", (0.63, 0.016, 0.07)),
        material("Brushed gold", (0.92, 0.62, 0.23), 0.45),
        material("Winter ivory", (0.97, 0.87, 0.68)),
        material("Graphite bindings", (0.065, 0.08, 0.12))
    )
    build_skis(folder, *props)
    build_counter(folder, *props)


if __name__ == "__main__":
    folder = Path(__file__).resolve().parents[1] / "models"
    build(folder)
