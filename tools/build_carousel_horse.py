import bpy
import math
import os

OUT_DIR = "/Users/k/Desktop/shengdan/models"
os.makedirs(OUT_DIR, exist_ok=True)


def clear_scene():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m, do_unlink=True)
    for mat in list(bpy.data.materials):
        bpy.data.materials.remove(mat, do_unlink=True)


def make_mat(name, color, metallic=0.0, roughness=0.45, emit=None, emit_strength=0.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = color
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        if emit is not None and emit_strength > 0.0:
            if "Emission Color" in bsdf.inputs:
                bsdf.inputs["Emission Color"].default_value = emit
                bsdf.inputs["Emission Strength"].default_value = emit_strength
            elif "Emission" in bsdf.inputs:
                bsdf.inputs["Emission"].default_value = emit
    return m


def set_smooth(obj):
    if obj.type != "MESH" or not obj.data:
        return
    obj.data.polygons.foreach_set("use_smooth", [True] * len(obj.data.polygons))
    obj.data.update()


def add_sphere(name, loc, radius, mat, segs=12, rings=8, scale=(1, 1, 1), rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=rings, radius=radius, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    if scale != (1, 1, 1):
        obj.scale = scale
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    set_smooth(obj)
    obj.data.materials.append(mat)
    return obj


def add_cyl(name, loc, r1, depth, mat, verts=10, rot=(0, 0, 0), r2=None):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r1, depth=depth, location=loc, rotation=rot)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=depth, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    set_smooth(obj)
    obj.data.materials.append(mat)
    return obj


def add_torus(name, loc, major_r, minor_r, mat, maj_seg=18, min_seg=6, rot=(0, 0, 0), scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_torus_add(
        major_radius=major_r,
        minor_radius=minor_r,
        major_segments=maj_seg,
        minor_segments=min_seg,
        location=loc,
        rotation=rot,
    )
    obj = bpy.context.active_object
    obj.name = name
    if scale != (1, 1, 1):
        obj.scale = scale
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    set_smooth(obj)
    obj.data.materials.append(mat)
    return obj


def build_carousel_horse():
    """
    Sculpted Royal Macaron Carousel Horse (facing -Y in Blender -> +Z in Three.js).
    - Tail is seamlessly rooted inside the hindquarters (zero floating gap!).
    - Built-in glowing fairy-light jewels along bridle, breastplate harness, saddle trim & croup.
    - Clean material slots (HorseBody, HorseMane, HorseSaddle, HorseGold, HorseLight, HorseEye)
      so Three.js can tint each of the 8 horses into a unique Macaron pastel palette!
    """
    clear_scene()
    m_body = make_mat("HorseBody", (0.98, 0.90, 0.94, 1.0), metallic=0.06, roughness=0.30)
    m_mane = make_mat("HorseMane", (0.98, 0.62, 0.74, 1.0), metallic=0.12, roughness=0.38)
    m_saddle = make_mat("HorseSaddle", (0.95, 0.45, 0.58, 1.0), metallic=0.14, roughness=0.36)
    m_gold = make_mat("HorseGold", (0.96, 0.80, 0.30, 1.0), metallic=0.88, roughness=0.22)
    m_light = make_mat(
        "HorseLight",
        (1.0, 0.97, 0.78, 1.0),
        metallic=0.05,
        roughness=0.15,
        emit=(1.0, 0.94, 0.62, 1.0),
        emit_strength=2.4,
    )
    m_eye = make_mat("HorseEye", (0.06, 0.05, 0.08, 1.0), metallic=0.15, roughness=0.12)

    # --- 1. Sculpted Torso, Chest & Hindquarters (seamless anatomical silhouette) ---
    add_sphere("TorsoCore", (0, 0.0, 1.04), 0.32, m_body, segs=14, rings=10, scale=(0.82, 1.62, 0.90))
    add_sphere("Chest", (0, -0.36, 1.06), 0.28, m_body, segs=12, rings=8, scale=(0.86, 1.02, 0.96))
    add_sphere("Rump", (0, 0.38, 1.07), 0.28, m_body, segs=12, rings=8, scale=(0.88, 1.08, 0.96))

    # --- 2. Arched Neck, Sculpted Head, Muzzle, Ears & Eyes ---
    add_cyl("NeckLower", (0, -0.46, 1.32), 0.19, 0.42, m_body, verts=12, rot=(0.48, 0, 0), r2=0.15)
    add_cyl("NeckUpper", (0, -0.58, 1.56), 0.15, 0.34, m_body, verts=12, rot=(0.30, 0, 0), r2=0.12)
    add_sphere("Skull", (0, -0.68, 1.72), 0.145, m_body, segs=12, rings=8, scale=(0.80, 1.15, 0.92), rot=(0.25, 0, 0))
    add_cyl("Muzzle", (0, -0.82, 1.62), 0.105, 0.26, m_body, verts=10, rot=(1.12, 0, 0), r2=0.068)
    add_sphere("NoseTip", (0, -0.92, 1.56), 0.070, m_body, segs=10, rings=7, scale=(0.92, 0.88, 0.85))
    # Pointed ears
    add_cyl("EarL", (-0.075, -0.63, 1.88), 0.036, 0.14, m_body, verts=7, rot=(-0.15, -0.22, 0), r2=0.008)
    add_cyl("EarR", (0.075, -0.63, 1.88), 0.036, 0.14, m_body, verts=7, rot=(-0.15, 0.22, 0), r2=0.008)
    # Expressive glossy dark eyes
    add_sphere("EyeL", (-0.098, -0.74, 1.73), 0.026, m_eye, segs=8, rings=6)
    add_sphere("EyeR", (0.098, -0.74, 1.73), 0.026, m_eye, segs=8, rings=6)

    # --- 3. Sculpted Flowing Mane (5 overlapping curved locks along neck crest) ---
    mane_pts = [
        (0, -0.62, 1.82, 0.09, 0.14, 0.16, 0.35),
        (0, -0.52, 1.68, 0.09, 0.16, 0.18, 0.42),
        (0, -0.44, 1.54, 0.09, 0.17, 0.19, 0.48),
        (0, -0.36, 1.40, 0.09, 0.16, 0.18, 0.52),
        (0, -0.28, 1.28, 0.08, 0.15, 0.16, 0.56),
    ]
    for i, (mx, my, mz, sx, sy, sz, rx) in enumerate(mane_pts):
        add_sphere(f"Mane_{i}", (mx, my, mz), 1.0, m_mane, segs=8, rings=6, scale=(sx, sy, sz), rot=(rx, 0, 0))
    # Forelock tuft between ears
    add_sphere("Forelock", (0, -0.73, 1.83), 0.065, m_mane, segs=8, rings=6, scale=(0.85, 1.35, 0.90), rot=(0.4, 0, 0))

    # --- 4. SEAMLESS ATTACHED FLOWING TAIL (rooted deep inside rump at Y=+0.52, Z=1.10!) ---
    # Zero gap! Each segment overlaps the previous one and starts inside the Rump sphere (which ends at Y=+0.68).
    tail_segs = [
        (0, 0.56, 1.12, 0.095, 0.14, 0.10, -0.35),  # Root dock embedded cleanly inside rump
        (0, 0.67, 1.07, 0.105, 0.15, 0.12, -0.72),  # High graceful tail arch
        (0, 0.74, 0.94, 0.110, 0.12, 0.18, -0.22),  # Upper flowing plume
        (0, 0.78, 0.76, 0.100, 0.11, 0.19, 0.08),   # Mid wavy cascade
        (0, 0.75, 0.58, 0.078, 0.09, 0.17, 0.25),   # Lower taper
        (0, 0.71, 0.44, 0.048, 0.06, 0.12, 0.32),   # Flowing tip
    ]
    for i, (tx, ty, tz, sx, sy, sz, rx) in enumerate(tail_segs):
        add_sphere(f"Tail_{i}", (tx, ty, tz), 1.0, m_mane, segs=10, rings=7, scale=(sx, sy, sz), rot=(rx, 0, 0))

    # --- 5. Royal Saddle Blanket, Contoured Saddle & Gold Collar ---
    # Draped saddle cloth hugging torso
    add_sphere("SaddleBlanket", (0, 0.02, 1.08), 0.34, m_saddle, segs=14, rings=10, scale=(0.85, 0.92, 0.88))
    # Raised cantle & pommel seat
    add_sphere("SaddleSeat", (0, 0.02, 1.30), 0.22, m_saddle, segs=12, rings=8, scale=(1.05, 1.25, 0.45))
    add_torus("SaddleTrim", (0, 0.02, 1.25), 0.27, 0.028, m_gold, maj_seg=18, min_seg=6, scale=(0.95, 1.12, 1.0))
    # Decorative gold pole collar on saddle center
    add_torus("PoleCollar", (0, 0.0, 1.39), 0.085, 0.024, m_gold, maj_seg=12, min_seg=6)
    # Chest breastplate strap & bridle strap
    add_torus("BreastStrap", (0, -0.36, 1.08), 0.26, 0.022, m_gold, maj_seg=18, min_seg=6, rot=(0.55, 0, 0), scale=(0.95, 1.0, 1.0))
    add_torus("BridleRing", (0, -0.78, 1.65), 0.115, 0.014, m_gold, maj_seg=14, min_seg=5, rot=(1.15, 0, 0))

    # --- 6. FESTIVE FAIRY-LIGHT JEWEL ORNAMENTS ON THE HORSE (HorseLight emissive!) ---
    light_pts = []
    # 10 glowing pearls along left & right saddle blanket hem
    for side in (-1, 1):
        for k in range(5):
            ly = -0.22 + k * 0.11
            lz = 0.92 + abs(k - 2) * 0.035
            light_pts.append((side * 0.285, ly, lz, 0.032))
    # 7 glowing jewels curving across chest breastplate harness
    for k in range(7):
        ang = -1.05 + k * 0.35
        lx = math.sin(ang) * 0.265
        ly = -0.38 - math.cos(ang) * 0.24
        lz = 1.03 + abs(ang) * 0.05
        light_pts.append((lx, ly, lz, 0.030))
    # 5 glowing stars along croup / hip harness behind saddle
    for k in range(5):
        ang = -0.9 + k * 0.45
        lx = math.sin(ang) * 0.255
        ly = 0.36 + math.cos(ang) * 0.20
        lz = 1.18 - abs(ang) * 0.04
        light_pts.append((lx, ly, lz, 0.028))
    # 2 bridle cheek jewels + 1 forehead crown jewel
    light_pts.append((-0.105, -0.78, 1.65, 0.024))
    light_pts.append((0.105, -0.78, 1.65, 0.024))
    light_pts.append((0.0, -0.76, 1.79, 0.030))

    for idx, (lx, ly, lz, lr) in enumerate(light_pts):
        add_sphere(f"FairyLight_{idx}", (lx, ly, lz), lr, m_light, segs=7, rings=5)

    # --- 7. 4 Dynamic Jointed Prancing Legs + Golden Hooves ---
    legs = [
        # (name, x, upper_y, upper_z, upper_rot_x, knee_y, knee_z, lower_y, lower_z, lower_rot_x, hoof_y, hoof_z)
        ("FL", -0.15, -0.36, 0.80, -0.68, -0.49, 0.64, -0.53, 0.45, 0.32, -0.50, 0.28),
        ("FR",  0.15, -0.34, 0.78, -0.25, -0.40, 0.58, -0.42, 0.36, 0.08, -0.41, 0.16),
        ("BL", -0.16,  0.38, 0.80,  0.42,  0.47, 0.58,  0.54, 0.36, 0.30,  0.59, 0.16),
        ("BR",  0.16,  0.36, 0.80,  0.18,  0.41, 0.58,  0.45, 0.36, 0.15,  0.47, 0.16),
    ]
    for tag, lx, uy, uz, urot, ky, kz, ly, lz, lrot, hy, hz in legs:
        add_cyl(f"LegU_{tag}", (lx, uy, uz), 0.078, 0.36, m_body, verts=8, rot=(urot, 0, 0), r2=0.056)
        add_sphere(f"Knee_{tag}", (lx, ky, kz), 0.058, m_body, segs=8, rings=6)
        add_cyl(f"LegL_{tag}", (lx, ly, lz), 0.052, 0.36, m_body, verts=8, rot=(lrot, 0, 0), r2=0.042)
        add_cyl(f"Hoof_{tag}", (lx, hy, hz), 0.052, 0.09, m_gold, verts=8, r2=0.044)

    path = os.path.join(OUT_DIR, "carousel_horse.glb")
    bpy.ops.export_scene.gltf(
        filepath=path,
        export_format="GLB",
        export_yup=True,
        export_materials="EXPORT",
        export_normals=True,
        export_texcoords=False,
        export_apply=True,
    )
    return round(os.path.getsize(path) / 1024.0, 1)


if __name__ == "__main__":
    kb = build_carousel_horse()
    print(f"CAROUSEL_HORSE_OK: {kb} KB")
