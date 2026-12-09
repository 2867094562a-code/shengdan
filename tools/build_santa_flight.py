"""Build the rig-compatible Santa flight model with Blender."""
from math import cos, pi, sin
from pathlib import Path

import bmesh
import bpy


def build():
    scene = bpy.context.scene
    collection = bpy.data.collections.new("Santa flight costume")
    scene.collection.children.link(collection)

    def part(name, parent, location=(0, 0, 0), mesh=None):
        obj = bpy.data.objects.new(name, mesh)
        collection.objects.link(obj)
        obj.parent = parent
        obj.location = location
        return obj

    def material(name, color, roughness=0.62, metal=0):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        shader = mat.node_tree.nodes.get("Principled BSDF")
        shader.inputs["Base Color"].default_value = (*color, 1)
        shader.inputs["Roughness"].default_value = roughness
        shader.inputs["Metallic"].default_value = metal
        return mat

    root = part("SantaFlight", None)
    velvet = material("Cranberry velvet", (0.43, 0.013, 0.028), 0.74)
    seams = material("Crimson stitching", (0.18, 0.005, 0.014))
    fur = material("Warm ivory wool", (0.93, 0.84, 0.73), 0.85)
    hair = material("Soft silver beard", (0.85, 0.87, 0.91), 0.72)
    skin = material("Winter peach", (0.84, 0.38, 0.24))
    rose = material("Rosy cheeks", (0.71, 0.16, 0.13))
    leather = material("Midnight leather", (0.027, 0.022, 0.026), 0.42)
    iris = material("Deep pine", (0.015, 0.053, 0.046), 0.34)
    gold = material("Antique brass", (0.83, 0.49, 0.13), 0.29, 0.73)

    def sphere(name, p, axes, mat, parent=root, segs=16, rings=10, tilt=0):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1)
        mesh = bpy.data.meshes.new(name)
        bm.to_mesh(mesh)
        bm.free()
        mesh.materials.append(mat)
        for face in mesh.polygons:
            face.use_smooth = True
        obj = part(name, parent, p, mesh)
        obj.scale, obj.rotation_euler.y = axes, tilt
        return obj

    def tube(name, points, radius, mat, parent=root, closed=False):
        curve = bpy.data.curves.new(name, "CURVE")
        curve.dimensions = "3D"
        curve.resolution_u = 5
        curve.bevel_depth = radius
        curve.bevel_resolution = 2
        curve.use_fill_caps = True
        line = curve.splines.new("BEZIER")
        line.bezier_points.add(len(points) - 1)
        for node, point in zip(line.bezier_points, points):
            node.co = point
            node.handle_left_type = node.handle_right_type = "AUTO"
        line.use_cyclic_u = closed
        curve.materials.append(mat)
        return part(name, parent, mesh=curve)

    def trim(name, z, axes, thickness, mat, parent=root, center=(0, 0)):
        points = [(center[0] + axes[0] * cos(i * pi / 9),
                   center[1] + axes[1] * sin(i * pi / 9),
                   z + 0.008 * sin(i * pi * 5 / 9)) for i in range(18)]
        return tube(name, points, thickness, mat, parent, closed=True)

    # The glTF exporter maps the front of the costume from Blender -Y to Three.js +Z.
    sphere("Velvet coat", (0, 0, 0.70), (0.414, 0.361, 0.50), velvet, segs=32, rings=20)
    trim("Wool coat hem", 0.34, (0.291, 0.253), 0.060, fur)
    trim("Wool collar", 1.105, (0.232, 0.198), 0.059, fur)
    tube("Front wool placket", [(0, -0.260, 0.34), (0, -0.347, 0.51),
                               (0, -0.359, 0.82), (0, -0.215, 1.09)], 0.040, fur)
    trim("Leather belt", 0.69, (0.410, 0.357), 0.048, leather)
    for z in (0.663, 0.718):
        trim("Belt topstitching", z, (0.449, 0.390), 0.005, seams)
    tube("Rounded brass buckle", [(-0.070, -0.423, 0.646), (0.070, -0.423, 0.646),
                                  (0.070, -0.423, 0.731), (-0.070, -0.423, 0.731)],
         0.016, gold, closed=True)
    tube("Buckle pin", [(-0.063, -0.435, 0.688), (0.043, -0.435, 0.688)], 0.010, gold)
    for z, y in ((0.815, -0.395), (0.921, -0.373)):
        sphere("Metal coat button", (0, y, z), (0.022, 0.011, 0.022), gold, segs=12, rings=8)

    sphere("Face", (0, -0.005, 1.347), (0.235, 0.198, 0.239), skin, segs=32, rings=20)
    sphere("Beard volume", (0, -0.166, 1.184), (0.217, 0.114, 0.231), hair, segs=26, rings=18)
    for side, arm_name in ((-1, "ArmL"), (1, "ArmR")):
        sphere("Ear", (side * 0.224, -0.019, 1.327), (0.036, 0.035, 0.056), skin)
        sphere("Cheek", (side * 0.137, -0.165, 1.290), (0.058, 0.028, 0.043), rose)
        sphere("Eye", (side * 0.081, -0.191, 1.363), (0.026, 0.015, 0.029), iris)
        sphere("Catchlight", (side * 0.081 + 0.007, -0.205, 1.374), (0.007, 0.004, 0.007), fur, segs=8, rings=6)
        tube("Wool eyebrow", [(side * 0.042, -0.179, 1.418), (side * 0.089, -0.183, 1.427),
                             (side * 0.134, -0.152, 1.414)], 0.014, hair)
        tube("Spectacle rim", [(side * 0.085 + 0.056 * cos(i * pi / 5), -0.213,
                                1.362 + 0.047 * sin(i * pi / 5)) for i in range(10)],
             0.0065, gold, closed=True)
        tube("Curled moustache", [(side * 0.011, -0.280, 1.274), (side * 0.060, -0.284, 1.262),
                                (side * 0.108, -0.273, 1.251), (side * 0.150, -0.245, 1.270)], 0.027, fur)
        for lock in range(4):
            x = side * (0.025 + lock * 0.048)
            tube("Sculpted beard lock", [(x * 1.04, -0.257, 1.257 + lock * 0.009),
                 (x, -0.280 + lock * 0.006, 1.145 + lock * 0.012),
                 (x * 0.61, -0.211, 0.990 + lock * 0.048)], 0.026, hair)

        arm = part(arm_name, root, (side * 0.371, 0, 1.020))
        sphere("Curved velvet sleeve", (side * 0.051, 0, -0.154), (0.090, 0.090, 0.207), velvet,
               arm, segs=20, rings=14, tilt=-side * 0.21)
        trim("Fur sleeve cuff", -0.315, (0.068, 0.069), 0.028, fur, arm, (side * 0.079, 0))
        sphere("Leather mitten", (side * 0.080, -0.004, -0.378), (0.060, 0.065, 0.083), leather, arm)
        sphere("Mitten thumb", (side * 0.045, -0.045, -0.367), (0.027, 0.029, 0.046), leather, arm)

        x = side * 0.151
        sphere(f"BootShaft_{side}", (x, 0, 0.141), (0.089, 0.083, 0.131), leather)
        sphere(f"BootToe_{side}", (x, -0.047, 0.071), (0.095, 0.132, 0.066), leather)
        sphere(f"BootSole_{side}", (x, -0.034, 0.024), (0.099, 0.147, 0.023), leather)
        sphere(f"BootCuff_{side}", (x, 0, 0.246), (0.103, 0.099, 0.041), fur)

    tube("Spectacle bridge", [(-0.031, -0.215, 1.369), (0, -0.224, 1.380),
                              (0.031, -0.215, 1.369)], 0.0065, gold)
    sphere("Nose", (0, -0.228, 1.311), (0.057, 0.050, 0.045), skin, segs=20, rings=14)
    trim("Shearling hat brim", 1.525, (0.226, 0.195), 0.055, fur)
    # The narrowing, asymmetric rings keep the cap curled over to one side.
    rings = [(0, 0, 1.526, .228, .197), (.013, .006, 1.574, .220, .192),
             (.025, .012, 1.637, .200, .169), (.051, .012, 1.711, .158, .139),
             (.099, .010, 1.775, .122, .106), (.153, .008, 1.814, .095, .081),
             (.212, .003, 1.826, .069, .063), (.271, -.011, 1.796, .047, .043),
             (.308, -.028, 1.751, .025, .028), (.331, -.041, 1.704, .009, .012)]
    sides = 32
    verts = [(x + rx * cos(i * 2 * pi / sides), y + ry * sin(i * 2 * pi / sides), z)
             for x, y, z, rx, ry in rings for i in range(sides)]
    faces = [(j * sides + i, j * sides + (i + 1) % sides,
              (j + 1) * sides + (i + 1) % sides, (j + 1) * sides + i)
             for j in range(len(rings) - 1) for i in range(sides)]
    faces.append(tuple(range((len(rings) - 1) * sides, len(rings) * sides)))
    hat = bpy.data.meshes.new("Swept velvet cap")
    hat.from_pydata(verts, [], faces)
    hat.materials.append(velvet)
    for face in hat.polygons:
        face.use_smooth = True
    part("Swept velvet cap", root, mesh=hat)
    tube("Cap seam", [(x, y - ry - 0.002, z) for x, y, z, _, ry in rings[1:]], 0.006, seams)
    sphere("Wool pom", (0.331, -0.042, 1.689), (0.072, 0.069, 0.068), fur, segs=22, rings=16)

    # Batch by animated parent so the glTF renderer can share materials and draw calls.
    view = bpy.context.view_layer
    selected, active = list(bpy.context.selected_objects), view.objects.active
    bpy.ops.object.select_all(action="DESELECT")
    for parent in [root, *(obj for obj in root.children if obj.type == "EMPTY")]:
        pieces = [obj for obj in parent.children if not obj.name.startswith("Boot")]
        pieces = [obj for obj in pieces if obj.type in {"MESH", "CURVE"}]
        for obj in pieces:
            obj.select_set(True)
        view.objects.active = next(obj for obj in pieces if obj.type == "MESH")
        bpy.ops.object.convert(target="MESH")
        bpy.ops.object.join()
        view.objects.active.name = f"{parent.name} surfaces"
        view.objects.active.select_set(False)

    for obj in collection.objects:
        obj.select_set(True)
    view.objects.active = root
    output = Path(__file__).resolve().parents[1] / "models" / "avatar_santa_flight.glb"
    bpy.ops.export_scene.gltf(filepath=str(output), export_format="GLB",
                             use_selection=True, export_texcoords=False, export_cameras=False)
    for obj in collection.objects:
        obj.select_set(False)
    for obj in selected:
        obj.select_set(True)
    view.objects.active = active
    return output


if __name__ == "__main__":
    print(build())
