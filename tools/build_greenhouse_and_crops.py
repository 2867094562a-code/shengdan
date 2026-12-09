import bpy
import bmesh
import math
import os
from mathutils import Vector, Euler

OUT_DIR = "/Users/k/Desktop/shengdan/models"
os.makedirs(OUT_DIR, exist_ok=True)


def clear_scene():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m, do_unlink=True)
    for mat in list(bpy.data.materials):
        bpy.data.materials.remove(mat, do_unlink=True)


def make_mat(name, color, metallic=0.0, roughness=0.55, emit=None, emit_strength=0.0, alpha=1.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = color
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        if alpha < 1.0:
            bsdf.inputs["Alpha"].default_value = alpha
            if hasattr(m, "blend_method"):
                m.blend_method = "BLEND"
            if hasattr(m, "use_backface_culling"):
                m.use_backface_culling = False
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
    mesh = obj.data
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    mesh.update()


def add_box(name, loc, size, mat, rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0.0:
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=2, affect="EDGES")
        bm.to_mesh(obj.data)
        bm.free()
        set_smooth(obj)
    obj.data.materials.append(mat)
    return obj


def add_cyl(name, loc, radius, depth, mat, verts=10, rot=(0, 0, 0), r2=None):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=radius, radius2=r2, depth=depth, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    set_smooth(obj)
    obj.data.materials.append(mat)
    return obj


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


def add_leaf(name, loc, length, width, mat, rot=(0, 0, 0)):
    # Sculpted curved diamond leaf
    return add_sphere(name, loc, 0.5, mat, segs=6, rings=4, scale=(length, width, 0.06), rot=rot)


def add_soil_mound(name, loc, rx, ry, rz, mat):
    return add_sphere(name, loc, 1.0, mat, segs=10, rings=5, scale=(rx, ry, rz))


def export_glb(filename):
    path = os.path.join(OUT_DIR, filename)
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


# ============================================================================
# 1. UNIFIED VICTORIAN CRYSTAL GREENHOUSE (replaces both overlapping structures)
# Exact footprint: X in [-6.15, 6.15], Three.js Z in [-4.45, 4.45] -> Blender Y in [-4.45, 4.45]
# South entrance (Three.js Z = +4.45 -> Blender Y = -4.45) wide open from X = -2.4 to +2.4!
# ============================================================================
def build_greenhouse_frame():
    clear_scene()
    m_iron = make_mat("GhIron", (0.10, 0.28, 0.21, 1.0), metallic=0.62, roughness=0.34)
    m_trim = make_mat("GhTrim", (0.93, 0.95, 0.96, 1.0), metallic=0.18, roughness=0.42)
    m_brick = make_mat("GhBrick", (0.56, 0.34, 0.24, 1.0), roughness=0.88)
    m_coping = make_mat("GhCoping", (0.82, 0.80, 0.76, 1.0), roughness=0.72)
    m_gold = make_mat("GhGold", (0.95, 0.78, 0.28, 1.0), metallic=0.88, roughness=0.22)
    m_glow = make_mat(
        "GhGrowLight",
        (1.0, 0.95, 0.65, 1.0),
        roughness=0.2,
        emit=(1.0, 0.92, 0.55, 1.0),
        emit_strength=2.2,
    )
    m_glass = make_mat("GhGlass", (0.82, 0.94, 1.0, 1.0), metallic=0.05, roughness=0.08, alpha=0.16)

    W = 6.15
    D = 4.45
    EAVE_Z = 2.85
    RIDGE_Z = 4.75
    WALL_H = 0.72
    DOOR_W = 2.55  # X in [-2.55, +2.55] completely open on South (Y = -D)

    # --- A. Low Brick Dwarf Walls + Stone Coping (West, East, North, South flanking wings) ---
    # West & East full depth
    for sx in (-W, W):
        add_box(f"BrickSide_{sx}", (sx, 0, WALL_H / 2), (0.24, D * 2 + 0.24, WALL_H), m_brick)
        add_box(f"CopeSide_{sx}", (sx, 0, WALL_H + 0.045), (0.30, D * 2 + 0.30, 0.09), m_coping)
    # North full width (Blender Y = +D -> Three.js Z = -4.45)
    add_box("BrickNorth", (0, D, WALL_H / 2), (W * 2, 0.24, WALL_H), m_brick)
    add_box("CopeNorth", (0, D, WALL_H + 0.045), (W * 2 + 0.10, 0.30, 0.09), m_coping)
    # South flanking wings (Blender Y = -D -> Three.js Z = +4.45), leaving center wide open
    wing_w = W - DOOR_W
    for side in (-1, 1):
        wx = side * (DOOR_W + wing_w / 2)
        add_box(f"BrickSouth_{side}", (wx, -D, WALL_H / 2), (wing_w, 0.24, WALL_H), m_brick)
        add_box(f"CopeSouth_{side}", (wx, -D, WALL_H + 0.045), (wing_w + 0.08, 0.30, 0.09), m_coping)

    # --- B. Wrought-Iron Structural Columns & Eave Beams ---
    col_xs = [-W, -DOOR_W, 0.0, DOOR_W, W]
    for cx in col_xs:
        # North wall columns
        add_box(f"ColN_{cx}", (cx, D, EAVE_Z / 2), (0.14, 0.14, EAVE_Z), m_iron)
        # South wall columns (skip center 0.0 so doorway is wide open!)
        if abs(cx) > 0.1:
            add_box(f"ColS_{cx}", (cx, -D, EAVE_Z / 2), (0.15, 0.15, EAVE_Z), m_iron)
    # West & East intermediate mullions
    for sx in (-W, W):
        for cy in (-1.48, 1.48):
            add_box(f"ColSide_{sx}_{cy}", (sx, cy, (EAVE_Z + WALL_H) / 2), (0.12, 0.12, EAVE_Z - WALL_H), m_iron)

    # Eave beams & mid transoms
    add_box("EaveNorth", (0, D, EAVE_Z), (W * 2 + 0.26, 0.16, 0.16), m_iron)
    add_box("EaveSouth", (0, -D, EAVE_Z), (W * 2 + 0.26, 0.16, 0.16), m_iron)
    for sx in (-W, W):
        add_box(f"EaveSide_{sx}", (sx, 0, EAVE_Z), (0.16, D * 2 + 0.26, 0.16), m_iron)
        add_box(f"TransomSide_{sx}", (sx, 0, 1.80), (0.09, D * 2, 0.09), m_trim)
    add_box("TransomNorth", (0, D, 1.80), (W * 2, 0.09, 0.09), m_trim)
    for side in (-1, 1):
        wx = side * (DOOR_W + wing_w / 2)
        add_box(f"TransomSouth_{side}", (wx, -D, 1.80), (wing_w, 0.09, 0.09), m_trim)

    # Entrance decorative arch header & brass lanterns on doorway posts
    add_box("DoorHeader", (0, -D, EAVE_Z - 0.16), (DOOR_W * 2, 0.14, 0.12), m_trim)
    for side in (-1, 1):
        px = side * DOOR_W
        add_box(f"LanternBracket_{side}", (px, -D - 0.18, 2.25), (0.06, 0.28, 0.06), m_iron)
        add_cyl(f"LanternCap_{side}", (px, -D - 0.30, 2.34), 0.13, 0.09, m_iron, verts=6, r2=0.04)
        add_cyl(f"LanternGlass_{side}", (px, -D - 0.30, 2.18), 0.09, 0.22, m_glow, verts=6)

    # --- C. Pitched Roof Rafters, Ridge Beam, Cresting & Grow-Light Bar ---
    slope_dy = D
    slope_dz = RIDGE_Z - EAVE_Z
    rafter_len = math.hypot(slope_dy, slope_dz) + 0.12
    slope_ang = math.atan2(slope_dz, slope_dy)  # ~0.403 rad

    for rx in (-W, -3.08, 0.0, 3.08, W):
        # North slope rafter (Y from 0 to +D)
        add_box(
            f"RafterN_{rx}",
            (rx, D / 2, (EAVE_Z + RIDGE_Z) / 2),
            (0.11, rafter_len, 0.13),
            m_trim,
            rot=(-slope_ang, 0, 0),
        )
        # South slope rafter (Y from -D to 0)
        add_box(
            f"RafterS_{rx}",
            (rx, -D / 2, (EAVE_Z + RIDGE_Z) / 2),
            (0.11, rafter_len, 0.13),
            m_trim,
            rot=(slope_ang, 0, 0),
        )
        # Horizontal tie rod at eave level for interior bays
        if abs(rx) < W - 0.5:
            add_cyl(f"TieRod_{rx}", (rx, 0, EAVE_Z), 0.035, D * 2, m_iron, verts=6, rot=(math.pi / 2, 0, 0))
            add_cyl(f"KingPost_{rx}", (rx, 0, (EAVE_Z + RIDGE_Z) / 2), 0.04, slope_dz, m_iron, verts=6)

    # Purlins mid-roof
    for side_y in (-D / 2, D / 2):
        add_box(f"Purlin_{side_y}", (0, side_y, (EAVE_Z + RIDGE_Z) / 2), (W * 2, 0.08, 0.08), m_trim)

    # Main Ridge Beam + Ornate Victorian Cresting + 3 Gold Finials
    add_box("RidgeBeam", (0, 0, RIDGE_Z), (W * 2 + 0.30, 0.18, 0.20), m_iron)
    add_box("RidgeCrestRail", (0, 0, RIDGE_Z + 0.24), (W * 2 - 0.2, 0.05, 0.05), m_iron)
    for i in range(-10, 11):
        add_cyl(f"CrestSpindle_{i}", (i * 0.58, 0, RIDGE_Z + 0.15), 0.022, 0.22, m_iron, verts=5)
    for fx in (-W, 0.0, W):
        add_cyl(f"FinialPost_{fx}", (fx, 0, RIDGE_Z + 0.24), 0.045, 0.42, m_gold, verts=8, r2=0.015)
        add_sphere(f"FinialOrb_{fx}", (fx, 0, RIDGE_Z + 0.44), 0.13, m_gold, segs=8, rings=6)

    # Warm Suspended Grow-Light Strip inside ridge
    add_box("GrowLightHousing", (0, 0, RIDGE_Z - 0.26), (9.6, 0.26, 0.07), m_iron)
    add_box("GrowLightBar", (0, 0, RIDGE_Z - 0.31), (9.4, 0.20, 0.05), m_glow)

    # --- D. Flush Crystal Glass Glazing Panes ---
    # Roof glass panes (North & South slopes)
    add_box(
        "GlassRoofN",
        (0, D / 2, (EAVE_Z + RIDGE_Z) / 2 + 0.02),
        (W * 2 - 0.06, rafter_len - 0.08, 0.03),
        m_glass,
        rot=(-slope_ang, 0, 0),
    )
    add_box(
        "GlassRoofS",
        (0, -D / 2, (EAVE_Z + RIDGE_Z) / 2 + 0.02),
        (W * 2 - 0.06, rafter_len - 0.08, 0.03),
        m_glass,
        rot=(slope_ang, 0, 0),
    )
    # Upper wall glass panes (above brick coping)
    glass_h = EAVE_Z - WALL_H - 0.12
    glass_cz = WALL_H + 0.08 + glass_h / 2
    for sx in (-W, W):
        add_box(f"GlassSide_{sx}", (sx, 0, glass_cz), (0.03, D * 2 - 0.14, glass_h), m_glass)
    add_box("GlassNorth", (0, D, glass_cz), (W * 2 - 0.14, 0.03, glass_h), m_glass)
    for side in (-1, 1):
        wx = side * (DOOR_W + wing_w / 2)
        add_box(f"GlassSouth_{side}", (wx, -D, glass_cz), (wing_w - 0.14, 0.03, glass_h), m_glass)

    return export_glb("greenhouse_frame.glb")


# ============================================================================
# 2. SCULPTED BLENDER FRUIT & VEGETABLE CROP MODELS (24 Crops + 1 Sprout)
# Each bed is 1.95m (X) x 1.85m (Y) with soil top at Z = 0.24m.
# Plants sit cleanly on Z = 0.22..0.24m inside X in [-0.75, 0.75], Y in [-0.65, 0.65].
# ============================================================================
def common_mats():
    return {
        "soil": make_mat("CropSoil", (0.28, 0.17, 0.09, 1.0), roughness=0.95),
        "leaf": make_mat("CropLeaf", (0.14, 0.64, 0.24, 1.0), roughness=0.58),
        "leaf_dk": make_mat("CropLeafDark", (0.07, 0.40, 0.15, 1.0), roughness=0.62),
        "leaf_lt": make_mat("CropLeafLight", (0.45, 0.80, 0.24, 1.0), roughness=0.55),
        "wood": make_mat("CropWood", (0.45, 0.29, 0.16, 1.0), roughness=0.85),
        "white": make_mat("CropWhite", (0.96, 0.96, 0.94, 1.0), roughness=0.45),
        "yellow": make_mat("CropYellow", (0.98, 0.82, 0.14, 1.0), roughness=0.38),
    }


def build_crop_sprout():
    clear_scene()
    M = common_mats()
    pts = [(-0.55, -0.32), (0.0, -0.35), (0.55, -0.30), (-0.52, 0.32), (0.02, 0.34), (0.54, 0.30)]
    for i, (px, py) in enumerate(pts):
        add_soil_mound(f"Mnd_{i}", (px, py, 0.23), 0.14, 0.14, 0.05, M["soil"])
        add_cyl(f"Stem_{i}", (px, py, 0.34), 0.018, 0.22, M["leaf_lt"], verts=6, r2=0.012)
        ang = i * 0.9
        add_leaf(f"L1_{i}", (px - 0.07 * math.cos(ang), py - 0.07 * math.sin(ang), 0.44), 0.18, 0.10, M["leaf_lt"], rot=(0.25, 0.4, ang))
        add_leaf(f"L2_{i}", (px + 0.07 * math.cos(ang), py + 0.07 * math.sin(ang), 0.44), 0.18, 0.10, M["leaf"], rot=(-0.25, -0.4, ang))
    return export_glb("crop_sprout.glb")


def build_bush_fruit(filename, fruit_col, shape_mode="round", fruit_r=0.095, count_plants=3):
    """Sculpted leafy bush/dwarf orchard plants for tomato, apple, peach, orange, pear, pepper, cherry."""
    clear_scene()
    M = common_mats()
    m_fruit = make_mat("FruitMat", fruit_col, roughness=0.28, emit=fruit_col, emit_strength=0.12)
    m_blush = make_mat("BlushMat", (min(1, fruit_col[0] + 0.12), max(0, fruit_col[1] - 0.08), fruit_col[2], 1.0), roughness=0.26)

    if count_plants == 2:
        centers = [(-0.46, -0.08), (0.46, 0.10)]
    else:
        centers = [(-0.56, -0.18), (0.0, 0.24), (0.56, -0.16)]

    for i, (cx, cy) in enumerate(centers):
        add_soil_mound(f"Mnd_{i}", (cx, cy, 0.23), 0.26, 0.26, 0.06, M["soil"])
        # Woody or green main stem
        stem_h = 0.42 if count_plants == 2 else 0.30
        stem_mat = M["wood"] if count_plants == 2 else M["leaf_dk"]
        add_cyl(f"Trunk_{i}", (cx, cy, 0.24 + stem_h / 2), 0.042, stem_h, stem_mat, verts=7, r2=0.028)

        # Layered organic foliage puffs
        base_z = 0.24 + stem_h
        puffs = [
            (0, 0, 0.14, 0.28),
            (-0.16, 0.10, 0.04, 0.22),
            (0.16, -0.09, 0.05, 0.22),
            (0.05, 0.16, 0.06, 0.20),
            (-0.08, -0.15, 0.03, 0.20),
        ]
        for j, (dx, dy, dz, pr) in enumerate(puffs):
            lmat = M["leaf"] if (i + j) % 2 == 0 else M["leaf_dk"]
            add_sphere(f"Fol_{i}_{j}", (cx + dx, cy + dy, base_z + dz), pr, lmat, segs=8, rings=6, scale=(1.1, 1.05, 0.85))

        # Sculpted fruits nestled visibly around canopy
        n_fruits = 6 if count_plants == 2 else 4
        for f in range(n_fruits):
            a = (f / n_fruits) * math.tau + i * 0.7
            rad = 0.27 if count_plants == 2 else 0.22
            fx = cx + math.cos(a) * rad
            fy = cy + math.sin(a) * rad
            fz = base_z + 0.02 + (f % 3) * 0.075
            if shape_mode == "pear":
                add_sphere(f"FrB_{i}_{f}", (fx, fy, fz), fruit_r, m_fruit, segs=10, rings=7, scale=(0.95, 0.95, 1.05))
                add_sphere(f"FrT_{i}_{f}", (fx, fy, fz + fruit_r * 0.78), fruit_r * 0.62, m_fruit, segs=8, rings=6, scale=(0.9, 0.9, 1.15))
                add_cyl(f"FSt_{i}_{f}", (fx, fy, fz + fruit_r * 1.45), 0.01, 0.06, M["wood"], verts=5)
            elif shape_mode == "pepper":
                for lb in range(3):
                    la = lb * (math.tau / 3)
                    add_sphere(f"Pep_{i}_{f}_{lb}", (fx + math.cos(la) * 0.032, fy + math.sin(la) * 0.032, fz), fruit_r * 0.78, m_fruit, segs=8, rings=6, scale=(0.95, 0.95, 1.25))
                add_cyl(f"PSt_{i}_{f}", (fx, fy, fz + fruit_r * 1.1), 0.014, 0.07, M["leaf_dk"], verts=5)
            elif shape_mode == "cherry":
                for pair in (-1, 1):
                    add_sphere(f"Ch_{i}_{f}_{pair}", (fx + pair * 0.05, fy, fz - 0.03), 0.055, m_fruit, segs=8, rings=6)
                    add_cyl(f"ChS_{i}_{f}_{pair}", (fx + pair * 0.025, fy, fz + 0.05), 0.008, 0.14, M["leaf_lt"], verts=4, rot=(0, pair * 0.35, 0))
            elif shape_mode == "peach":
                add_sphere(f"Pch_{i}_{f}", (fx, fy, fz), fruit_r, m_fruit, segs=10, rings=7, scale=(1.02, 0.94, 1.05))
                add_sphere(f"PchTip_{i}_{f}", (fx, fy, fz + fruit_r * 0.7), fruit_r * 0.48, m_blush, segs=8, rings=5)
            else:
                # tomato, apple, orange
                sc = (1.08, 1.08, 0.88) if shape_mode == "tomato" else (1.02, 1.02, 0.94)
                add_sphere(f"Fr_{i}_{f}", (fx, fy, fz), fruit_r, m_fruit, segs=10, rings=7, scale=sc)
                add_cyl(f"FCal_{i}_{f}", (fx, fy, fz + fruit_r * 0.9), 0.032, 0.025, M["leaf_dk"], verts=5, r2=0.008)

    return export_glb(filename)


def build_root_crop(filename, body_col, shoulder_col=None):
    """Carrot & White Radish: tapered ribbed roots poking from soil with feathery green tops."""
    clear_scene()
    M = common_mats()
    m_root = make_mat("RootMat", body_col, roughness=0.42, emit=body_col, emit_strength=0.08)
    m_sh = make_mat("ShoulderMat", shoulder_col or body_col, roughness=0.48)
    pts = [(-0.58, -0.28), (-0.18, -0.32), (0.24, -0.26), (0.60, -0.30), (-0.38, 0.30), (0.38, 0.28)]
    for i, (px, py) in enumerate(pts):
        add_soil_mound(f"Mnd_{i}", (px, py, 0.23), 0.16, 0.16, 0.055, M["soil"])
        # Tapered root body (wide top, narrow bottom in soil)
        add_cyl(f"Root_{i}", (px, py, 0.30), 0.035, 0.22, m_root, verts=10, r2=0.095)
        add_sphere(f"RootTop_{i}", (px, py, 0.40), 0.094, m_sh, segs=10, rings=6, scale=(1.0, 1.0, 0.55))
        # Feathery rosette fronds
        for f in range(5):
            a = (f / 5) * math.tau + i * 0.5
            add_leaf(
                f"Frond_{i}_{f}",
                (px + math.cos(a) * 0.10, py + math.sin(a) * 0.10, 0.55),
                0.28,
                0.08,
                M["leaf"] if f % 2 == 0 else M["leaf_lt"],
                rot=(0.45, 0.85, a),
            )
    return export_glb(filename)


def build_cabbage():
    clear_scene()
    M = common_mats()
    m_heart = make_mat("CabHeart", (0.88, 0.95, 0.72, 1.0), roughness=0.52)
    m_outer = make_mat("CabOuter", (0.48, 0.78, 0.26, 1.0), roughness=0.55)
    pts = [(-0.46, -0.32), (0.46, -0.30), (-0.44, 0.32), (0.46, 0.30)]
    for i, (px, py) in enumerate(pts):
        add_soil_mound(f"Mnd_{i}", (px, py, 0.23), 0.28, 0.28, 0.05, M["soil"])
        add_sphere(f"Heart_{i}", (px, py, 0.42), 0.19, m_heart, segs=10, rings=8, scale=(1.0, 1.0, 1.25))
        for k in range(6):
            a = (k / 6) * math.tau + i * 0.4
            add_sphere(
                f"CupLeaf_{i}_{k}",
                (px + math.cos(a) * 0.17, py + math.sin(a) * 0.17, 0.40),
                0.18,
                m_outer if k % 2 == 0 else M["leaf"],
                segs=8,
                rings=6,
                scale=(1.05, 0.55, 1.35),
                rot=(0.25, 0.0, a + math.pi / 2),
            )
    return export_glb("crop_cabbage.glb")


def build_broccoli():
    clear_scene()
    M = common_mats()
    m_stalk = make_mat("BrocStalk", (0.58, 0.82, 0.44, 1.0), roughness=0.58)
    m_floret = make_mat("BrocFloret", (0.08, 0.46, 0.17, 1.0), roughness=0.72, emit=(0.06, 0.28, 0.10, 1.0), emit_strength=0.10)
    pts = [(-0.46, -0.30), (0.46, -0.30), (-0.44, 0.30), (0.46, 0.30)]
    for i, (px, py) in enumerate(pts):
        add_soil_mound(f"Mnd_{i}", (px, py, 0.23), 0.26, 0.26, 0.05, M["soil"])
        add_cyl(f"Stalk_{i}", (px, py, 0.36), 0.085, 0.26, m_stalk, verts=8, r2=0.11)
        # Broad base leaves
        for k in range(4):
            a = (k / 4) * math.tau + 0.4
            add_leaf(f"BL_{i}_{k}", (px + math.cos(a) * 0.22, py + math.sin(a) * 0.22, 0.34), 0.32, 0.18, M["leaf_dk"], rot=(0.2, 0.35, a))
        # Dense dome of florets
        add_sphere(f"CrownC_{i}", (px, py, 0.54), 0.19, m_floret, segs=10, rings=7, scale=(1.1, 1.1, 0.85))
        for f in range(6):
            a = (f / 6) * math.tau
            add_sphere(f"Flor_{i}_{f}", (px + math.cos(a) * 0.14, py + math.sin(a) * 0.14, 0.51), 0.11, m_floret, segs=7, rings=5)
    return export_glb("crop_broccoli.glb")


def build_corn():
    clear_scene()
    M = common_mats()
    m_cob = make_mat("CornCob", (0.98, 0.80, 0.12, 1.0), roughness=0.34, emit=(0.95, 0.72, 0.10, 1.0), emit_strength=0.14)
    pts = [(-0.48, -0.28), (0.48, -0.26), (-0.46, 0.30), (0.46, 0.28)]
    for i, (px, py) in enumerate(pts):
        add_soil_mound(f"Mnd_{i}", (px, py, 0.23), 0.22, 0.22, 0.05, M["soil"])
        add_cyl(f"Stalk_{i}", (px, py, 0.68), 0.045, 0.92, M["leaf"], verts=8, r2=0.025)
        # Strap leaves
        for k in range(4):
            a = (k / 4) * math.tau + i * 0.5
            add_leaf(f"Leaf_{i}_{k}", (px + math.cos(a) * 0.18, py + math.sin(a) * 0.18, 0.45 + k * 0.12), 0.46, 0.10, M["leaf_lt"], rot=(0.35, 0.55, a))
        # Golden cob tucked at mid-stalk
        ca = i * 1.4 + 0.5
        cx = px + math.cos(ca) * 0.10
        cy = py + math.sin(ca) * 0.10
        add_sphere(f"Cob_{i}", (cx, cy, 0.68), 0.075, m_cob, segs=10, rings=7, scale=(0.95, 0.95, 2.2), rot=(0.35 * math.sin(ca), -0.35 * math.cos(ca), 0))
        # Tassel on top
        add_cyl(f"Tassel_{i}", (px, py, 1.18), 0.05, 0.18, M["yellow"], verts=6, r2=0.01)
    return export_glb("crop_corn.glb")


def build_eggplant():
    clear_scene()
    M = common_mats()
    m_egg = make_mat("EggplantMat", (0.34, 0.08, 0.52, 1.0), roughness=0.22, emit=(0.28, 0.05, 0.45, 1.0), emit_strength=0.14)
    pts = [(-0.46, -0.26), (0.46, -0.26), (-0.44, 0.28), (0.44, 0.28)]
    for i, (px, py) in enumerate(pts):
        add_soil_mound(f"Mnd_{i}", (px, py, 0.23), 0.24, 0.24, 0.05, M["soil"])
        add_cyl(f"Stem_{i}", (px, py, 0.42), 0.032, 0.38, M["leaf_dk"], verts=6)
        for k in range(4):
            a = (k / 4) * math.tau + i * 0.5
            add_leaf(f"EL_{i}_{k}", (px + math.cos(a) * 0.18, py + math.sin(a) * 0.18, 0.54), 0.30, 0.18, M["leaf_dk"], rot=(0.25, 0.3, a))
        # 2 glossy teardrop eggplants per bush
        for e in range(2):
            a = e * math.pi + i * 0.8
            ex, ey = px + math.cos(a) * 0.14, py + math.sin(a) * 0.14
            add_sphere(f"EggB_{i}_{e}", (ex, ey, 0.38), 0.085, m_egg, segs=10, rings=7, scale=(0.9, 0.9, 1.55), rot=(0.2, 0.15, a))
            add_cyl(f"EggCap_{i}_{e}", (ex, ey, 0.50), 0.055, 0.05, M["leaf"], verts=6, r2=0.015)
    return export_glb("crop_eggplant.glb")


def build_cucumber():
    clear_scene()
    M = common_mats()
    m_cuc = make_mat("CucMat", (0.08, 0.48, 0.18, 1.0), roughness=0.30, emit=(0.06, 0.35, 0.12, 1.0), emit_strength=0.10)
    # Mini bamboo A-frame trellis
    for sx in (-0.62, 0.0, 0.62):
        add_cyl(f"PoleA_{sx}", (sx, -0.22, 0.62), 0.022, 0.88, M["wood"], verts=6, rot=(-0.28, 0, 0))
        add_cyl(f"PoleB_{sx}", (sx, 0.22, 0.62), 0.022, 0.88, M["wood"], verts=6, rot=(0.28, 0, 0))
    add_cyl("RidgePole", (0, 0, 1.00), 0.024, 1.38, M["wood"], verts=6, rot=(0, math.pi / 2, 0))
    # Vine leaves & hanging ribbed cucumbers
    for i, sx in enumerate((-0.45, 0.0, 0.45)):
        for side in (-1, 1):
            add_leaf(f"CL_{i}_{side}", (sx, side * 0.18, 0.65 + (i % 2) * 0.12), 0.30, 0.22, M["leaf"], rot=(side * 0.4, 0, 0.3))
            add_sphere(f"Cuc_{i}_{side}", (sx + 0.08 * side, side * 0.24, 0.56), 0.055, m_cuc, segs=9, rings=6, scale=(0.9, 0.9, 2.7), rot=(side * 0.18, 0.12, 0))
            add_sphere(f"Flw_{i}_{side}", (sx - 0.08 * side, side * 0.20, 0.78), 0.035, M["yellow"], segs=6, rings=4)
    return export_glb("crop_cucumber.glb")


def build_potato():
    clear_scene()
    M = common_mats()
    m_pot = make_mat("PotMat", (0.78, 0.54, 0.24, 1.0), roughness=0.72, emit=(0.55, 0.38, 0.15, 1.0), emit_strength=0.06)
    pts = [(-0.46, -0.28), (0.46, -0.28), (-0.44, 0.28), (0.44, 0.28)]
    for i, (px, py) in enumerate(pts):
        add_soil_mound(f"Mnd_{i}", (px, py, 0.24), 0.28, 0.26, 0.08, M["soil"])
        # Clustered potatoes peeking from soil
        for p in range(3):
            a = (p / 3) * math.tau + i * 0.7
            add_sphere(f"Pot_{i}_{p}", (px + math.cos(a) * 0.16, py + math.sin(a) * 0.14, 0.29), 0.085, m_pot, segs=9, rings=6, scale=(1.28, 0.92, 0.80), rot=(0, 0, a))
        # Leafy potato bush above
        add_sphere(f"Bush_{i}", (px, py, 0.46), 0.20, M["leaf"], segs=8, rings=6, scale=(1.15, 1.05, 0.8))
    return export_glb("crop_potato.glb")


def build_onion():
    clear_scene()
    M = common_mats()
    m_oni = make_mat("OnionMat", (0.58, 0.20, 0.68, 1.0), roughness=0.28, emit=(0.45, 0.15, 0.55, 1.0), emit_strength=0.10)
    pts = [(-0.56, -0.28), (-0.18, -0.30), (0.22, -0.26), (0.58, -0.28), (-0.36, 0.30), (0.36, 0.28)]
    for i, (px, py) in enumerate(pts):
        add_soil_mound(f"Mnd_{i}", (px, py, 0.23), 0.16, 0.16, 0.05, M["soil"])
        add_sphere(f"Bulb_{i}", (px, py, 0.33), 0.115, m_oni, segs=12, rings=8, scale=(1.08, 1.08, 0.88))
        # Tall hollow green shoots
        for s in range(3):
            a = (s / 3) * math.tau + i
            add_cyl(f"Shoot_{i}_{s}", (px + math.cos(a) * 0.025, py + math.sin(a) * 0.025, 0.56), 0.016, 0.36, M["leaf_lt"], verts=6, r2=0.006, rot=(0.15 * math.sin(a), -0.15 * math.cos(a), 0))
    return export_glb("crop_onion.glb")


def build_pumpkin():
    clear_scene()
    M = common_mats()
    m_pump = make_mat("PumpMat", (0.95, 0.48, 0.06, 1.0), roughness=0.38, emit=(0.85, 0.40, 0.04, 1.0), emit_strength=0.12)
    centers = [(-0.44, -0.12, 0.28), (0.44, 0.14, 0.25)]
    for i, (px, py, r) in enumerate(centers):
        add_soil_mound(f"Mnd_{i}", (px, py, 0.23), r * 1.2, r * 1.2, 0.05, M["soil"])
        # 8-ribbed plump pumpkin
        for lb in range(6):
            a = (lb / 6) * math.pi
            add_sphere(f"Lobe_{i}_{lb}", (px, py, 0.24 + r * 0.78), r, m_pump, segs=10, rings=7, scale=(1.12, 0.58, 0.84), rot=(0, 0, a))
        # Curved woody stem
        add_cyl(f"Stem_{i}", (px + 0.03, py, 0.24 + r * 1.62), 0.038, 0.16, M["wood"], verts=6, r2=0.022, rot=(0, 0.3, 0))
        # Broad vine leaves
        for k in range(3):
            a = (k / 3) * math.tau + i
            add_leaf(f"PL_{i}_{k}", (px + math.cos(a) * (r + 0.16), py + math.sin(a) * (r + 0.16), 0.30), 0.34, 0.26, M["leaf_dk"], rot=(0.15, 0.2, a))
    return export_glb("crop_pumpkin.glb")


def build_watermelon():
    clear_scene()
    M = common_mats()
    m_mel = make_mat("MelonBase", (0.08, 0.44, 0.16, 1.0), roughness=0.30, emit=(0.05, 0.30, 0.10, 1.0), emit_strength=0.10)
    m_stripe = make_mat("MelonStripe", (0.28, 0.72, 0.28, 1.0), roughness=0.34)
    centers = [(-0.44, -0.12, 0.28), (0.44, 0.14, 0.25)]
    for i, (px, py, r) in enumerate(centers):
        add_soil_mound(f"Mnd_{i}", (px, py, 0.23), r * 1.2, r * 1.2, 0.05, M["soil"])
        add_sphere(f"Mel_{i}", (px, py, 0.24 + r * 0.85), r, m_mel, segs=14, rings=9, scale=(1.18, 0.96, 0.92), rot=(0, 0, i * 0.5))
        # Decorative lighter jade stripe ribs
        for s in range(4):
            a = (s / 4) * math.pi
            add_sphere(f"Str_{i}_{s}", (px, py, 0.24 + r * 0.85), r * 1.015, m_stripe, segs=10, rings=7, scale=(1.16, 0.22, 0.91), rot=(0, 0, a + i * 0.5))
        add_cyl(f"Stem_{i}", (px + r * 1.0, py, 0.24 + r * 0.95), 0.022, 0.14, M["leaf_dk"], verts=5, rot=(0, 1.1, 0))
        for k in range(3):
            a = (k / 3) * math.tau + i
            add_leaf(f"ML_{i}_{k}", (px + math.cos(a) * (r + 0.18), py + math.sin(a) * (r + 0.18), 0.29), 0.30, 0.22, M["leaf"], rot=(0.1, 0.15, a))
    return export_glb("crop_watermelon.glb")


def build_strawberry():
    clear_scene()
    M = common_mats()
    m_ber = make_mat("StrawMat", (0.94, 0.14, 0.26, 1.0), roughness=0.28, emit=(0.85, 0.12, 0.22, 1.0), emit_strength=0.14)
    pts = [(-0.48, -0.26), (0.48, -0.26), (-0.46, 0.28), (0.46, 0.28)]
    for i, (px, py) in enumerate(pts):
        add_soil_mound(f"Mnd_{i}", (px, py, 0.23), 0.24, 0.24, 0.05, M["soil"])
        add_sphere(f"Bush_{i}", (px, py, 0.36), 0.21, M["leaf_dk"], segs=8, rings=6, scale=(1.2, 1.1, 0.72))
        for b in range(5):
            a = (b / 5) * math.tau + i * 0.6
            bx, by = px + math.cos(a) * 0.21, py + math.sin(a) * 0.21
            add_cyl(f"Ber_{i}_{b}", (bx, by, 0.34), 0.014, 0.12, m_ber, verts=8, r2=0.062)
            add_cyl(f"Cal_{i}_{b}", (bx, by, 0.40), 0.048, 0.02, M["leaf_lt"], verts=5, r2=0.01)
        # Tiny white strawberry blossom
        add_sphere(f"Blos_{i}", (px + 0.06, py + 0.05, 0.50), 0.04, M["white"], segs=6, rings=4, scale=(1, 1, 0.4))
    return export_glb("crop_strawberry.glb")


def build_grape(filename, grape_col):
    clear_scene()
    M = common_mats()
    m_gr = make_mat("GrapeMat", grape_col, roughness=0.24, emit=grape_col, emit_strength=0.14)
    # Mini wooden vineyard trellis
    for sx in (-0.64, 0.64):
        add_cyl(f"Post_{sx}", (sx, 0, 0.64), 0.036, 0.86, M["wood"], verts=7)
    add_cyl("TopBar", (0, 0, 1.02), 0.032, 1.44, M["wood"], verts=7, rot=(0, math.pi / 2, 0))
    add_cyl("MidBar", (0, 0, 0.68), 0.022, 1.32, M["wood"], verts=6, rot=(0, math.pi / 2, 0))
    # Lush vine canopy along top bar
    for i, sx in enumerate((-0.46, 0.0, 0.46)):
        add_sphere(f"Can_{i}", (sx, 0, 0.96), 0.24, M["leaf"] if i % 2 == 0 else M["leaf_dk"], segs=8, rings=6, scale=(1.2, 0.85, 0.65))
        # Hanging grape clusters on both sides
        for side in (-1, 1):
            gx, gy = sx + side * 0.08, side * 0.18
            rows = [(0.80, 0.055, 4), (0.72, 0.042, 3), (0.65, 0.02, 1)]
            for rz, rad, cnt in rows:
                for k in range(cnt):
                    a = (k / max(1, cnt)) * math.tau + side
                    add_sphere(f"Gr_{i}_{side}_{rz}_{k}", (gx + math.cos(a) * rad, gy + math.sin(a) * rad, rz), 0.046, m_gr, segs=7, rings=5)
    return export_glb(filename)


def build_pineapple():
    clear_scene()
    M = common_mats()
    m_pine = make_mat("PineMat", (0.94, 0.68, 0.08, 1.0), roughness=0.44, emit=(0.85, 0.58, 0.06, 1.0), emit_strength=0.12)
    pts = [(-0.52, -0.14), (0.0, 0.20), (0.52, -0.14)]
    for i, (px, py) in enumerate(pts):
        add_soil_mound(f"Mnd_{i}", (px, py, 0.23), 0.24, 0.24, 0.05, M["soil"])
        # Spiky base rosette
        for k in range(6):
            a = (k / 6) * math.tau
            add_leaf(f"BaseL_{i}_{k}", (px + math.cos(a) * 0.22, py + math.sin(a) * 0.22, 0.34), 0.38, 0.09, M["leaf_dk"], rot=(0.35, 0.5, a))
        # Ovoid golden pineapple body
        add_sphere(f"Body_{i}", (px, py, 0.50), 0.14, m_pine, segs=10, rings=7, scale=(0.92, 0.92, 1.38))
        # Spiky crown leaves
        for k in range(5):
            a = (k / 5) * math.tau + 0.3
            add_leaf(f"Crn_{i}_{k}", (px + math.cos(a) * 0.07, py + math.sin(a) * 0.07, 0.74), 0.24, 0.06, M["leaf_lt"], rot=(0.25, 1.15, a))
    return export_glb("crop_pineapple.glb")


def build_blueberry():
    clear_scene()
    M = common_mats()
    m_blue = make_mat("BlueberryMat", (0.20, 0.34, 0.88, 1.0), roughness=0.30, emit=(0.16, 0.28, 0.82, 1.0), emit_strength=0.14)
    pts = [(-0.54, -0.14), (0.0, 0.20), (0.54, -0.14)]
    for i, (px, py) in enumerate(pts):
        add_soil_mound(f"Mnd_{i}", (px, py, 0.23), 0.24, 0.24, 0.05, M["soil"])
        add_sphere(f"Shrub_{i}", (px, py, 0.44), 0.24, M["leaf_dk"], segs=9, rings=6, scale=(1.1, 1.1, 0.95))
        for b in range(9):
            a = (b / 9) * math.tau + i * 0.5
            rad = 0.21 + (b % 2) * 0.04
            add_sphere(f"Bb_{i}_{b}", (px + math.cos(a) * rad, py + math.sin(a) * rad, 0.38 + (b % 3) * 0.08), 0.046, m_blue, segs=7, rings=5)
    return export_glb("crop_blueberry.glb")


def build_dragonfruit():
    clear_scene()
    M = common_mats()
    m_df = make_mat("DragonMat", (0.90, 0.10, 0.42, 1.0), roughness=0.32, emit=(0.82, 0.08, 0.38, 1.0), emit_strength=0.14)
    m_cac = make_mat("CactusMat", (0.14, 0.56, 0.22, 1.0), roughness=0.62)
    for i, sx in enumerate((-0.44, 0.44)):
        add_cyl(f"Post_{i}", (sx, 0, 0.56), 0.04, 0.70, M["wood"], verts=6)
        for k in range(3):
            a = (k / 3) * math.tau + i * 0.6
            ax, ay = sx + math.cos(a) * 0.16, math.sin(a) * 0.16
            add_cyl(f"Arm_{i}_{k}", (ax, ay, 0.64), 0.045, 0.46, m_cac, verts=5, rot=(0.55 * math.sin(a), -0.55 * math.cos(a), 0))
            fx, fy = sx + math.cos(a) * 0.27, math.sin(a) * 0.27
            add_sphere(f"Df_{i}_{k}", (fx, fy, 0.62), 0.095, m_df, segs=9, rings=6, scale=(0.92, 0.92, 1.32))
            # Lime-green scale tips
            add_cyl(f"Tip_{i}_{k}", (fx, fy, 0.74), 0.04, 0.07, M["leaf_lt"], verts=5, r2=0.008)
    return export_glb("crop_dragonfruit.glb")


if __name__ == "__main__":
    results = {}
    results["greenhouse_frame.glb"] = build_greenhouse_frame()
    results["crop_sprout.glb"] = build_crop_sprout()
    # 12 Vegetables
    results["crop_tomato.glb"] = build_bush_fruit("crop_tomato.glb", (0.94, 0.16, 0.16, 1.0), "tomato", 0.095, 3)
    results["crop_carrot.glb"] = build_root_crop("crop_carrot.glb", (0.96, 0.42, 0.06, 1.0))
    results["crop_radish.glb"] = build_root_crop("crop_radish.glb", (0.96, 0.97, 0.98, 1.0), (0.62, 0.88, 0.48, 1.0))
    results["crop_cabbage.glb"] = build_cabbage()
    results["crop_broccoli.glb"] = build_broccoli()
    results["crop_corn.glb"] = build_corn()
    results["crop_eggplant.glb"] = build_eggplant()
    results["crop_pepper.glb"] = build_bush_fruit("crop_pepper.glb", (0.14, 0.78, 0.24, 1.0), "pepper", 0.088, 3)
    results["crop_cucumber.glb"] = build_cucumber()
    results["crop_potato.glb"] = build_potato()
    results["crop_onion.glb"] = build_onion()
    results["crop_pumpkin.glb"] = build_pumpkin()
    # 12 Fruits
    results["crop_strawberry.glb"] = build_strawberry()
    results["crop_apple.glb"] = build_bush_fruit("crop_apple.glb", (0.88, 0.12, 0.14, 1.0), "apple", 0.095, 2)
    results["crop_grape.glb"] = build_grape("crop_grape.glb", (0.42, 0.12, 0.66, 1.0))
    results["crop_watermelon.glb"] = build_watermelon()
    results["crop_peach.glb"] = build_bush_fruit("crop_peach.glb", (0.98, 0.64, 0.70, 1.0), "peach", 0.095, 2)
    results["crop_orange.glb"] = build_bush_fruit("crop_orange.glb", (0.98, 0.48, 0.06, 1.0), "orange", 0.090, 2)
    results["crop_pineapple.glb"] = build_pineapple()
    results["crop_blueberry.glb"] = build_blueberry()
    results["crop_cherry.glb"] = build_bush_fruit("crop_cherry.glb", (0.72, 0.06, 0.12, 1.0), "cherry", 0.06, 2)
    results["crop_dragonfruit.glb"] = build_dragonfruit()
    results["crop_pear.glb"] = build_bush_fruit("crop_pear.glb", (0.95, 0.86, 0.28, 1.0), "pear", 0.085, 2)
    results["crop_green_grape.glb"] = build_grape("crop_green_grape.glb", (0.56, 0.86, 0.18, 1.0))
    print("GREENHOUSE_AND_CROPS_OK:", len(results), "files, TOTAL_KB:", round(sum(results.values()), 1))
    for k, v in results.items():
        print(f"  {k}: {v} KB")
