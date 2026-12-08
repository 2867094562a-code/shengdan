import bpy
import bmesh
import math
import os

OUT_DIR = "/Users/k/Desktop/shengdan/models"
os.makedirs(OUT_DIR, exist_ok=True)

def clear_scene():
    # Clear scene objects/meshes/materials WITHOUT resetting Blender addons (keeps live MCP server alive!)
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for mesh in list(bpy.data.meshes):
        if mesh.users == 0:
            bpy.data.meshes.remove(mesh)
    for mat in list(bpy.data.materials):
        if mat.users == 0:
            bpy.data.materials.remove(mat)

def make_mat(name, rgba, metallic=0.05, roughness=0.55, emit_rgba=None, emit_strength=0.0):
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emit_rgba and emit_strength > 0:
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = emit_rgba
        elif "Emission" in bsdf.inputs:
            bsdf.inputs["Emission"].default_value = emit_rgba
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = emit_strength
    return m

def assign_mat(obj, mat):
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)

def smooth_shade(obj):
    if obj.type == 'MESH':
        for p in obj.data.polygons:
            p.use_smooth = True

def add_bevel(obj, width=0.03, segments=1):
    mod = obj.modifiers.new(name="Bevel", type='BEVEL')
    mod.width = width
    mod.segments = segments
    mod.limit_method = 'ANGLE'

def export_glb(filename):
    path = os.path.join(OUT_DIR, filename)
    bpy.ops.export_scene.gltf(
        filepath=path,
        export_format='GLB',
        export_apply=True,
        export_yup=True,
        export_materials='EXPORT',
        export_normals=True,
        export_texcoords=False
    )
    return os.path.getsize(path)

# ============================================================
# 1. SANTA SLEIGH (santa_sleigh.glb)
# ============================================================
def build_santa_sleigh():
    clear_scene()
    m_red = make_mat("SleighRed", (0.72, 0.08, 0.10, 1.0), metallic=0.25, roughness=0.32)
    m_gold = make_mat("SleighGold", (0.96, 0.77, 0.28, 1.0), metallic=0.88, roughness=0.22)
    m_velvet = make_mat("VelvetSeat", (0.45, 0.04, 0.06, 1.0), metallic=0.0, roughness=0.88)
    m_wood = make_mat("DarkWood", (0.24, 0.12, 0.06, 1.0), metallic=0.05, roughness=0.72)
    m_sack = make_mat("GiftSack", (0.68, 0.12, 0.14, 1.0), metallic=0.0, roughness=0.85)
    m_trim = make_mat("WhiteFur", (0.95, 0.96, 0.98, 1.0), metallic=0.0, roughness=0.92)

    # Floor base
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0.48), scale=(1.76, 2.6, 0.14))
    fl = bpy.context.active_object; assign_mat(fl, m_wood); add_bevel(fl, 0.03, 1)

    # Curved sculpted side walls (left & right)
    for sx in (-0.86, 0.86):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx, -0.05, 0.86), scale=(0.12, 2.55, 0.72))
        w = bpy.context.active_object; assign_mat(w, m_red); add_bevel(w, 0.03, 2); smooth_shade(w)
        # Gold top sweeping trim rail
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.055, depth=2.66, location=(sx, -0.04, 1.24), rotation=(math.pi/2, 0, 0))
        tr = bpy.context.active_object; assign_mat(tr, m_gold); smooth_shade(tr)

    # Swept front prow + rolled gold crest
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 1.32, 0.92), scale=(1.82, 0.14, 0.82), rotation=(-0.38, 0, 0))
    fr = bpy.context.active_object; assign_mat(fr, m_red); add_bevel(fr, 0.04, 2); smooth_shade(fr)
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.11, depth=1.92, location=(0, 1.48, 1.28), rotation=(0, math.pi/2, 0))
    froll = bpy.context.active_object; assign_mat(froll, m_gold); smooth_shade(froll)

    # High curved backrest + fur trim
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, -1.28, 1.12), scale=(1.82, 0.16, 1.18), rotation=(0.2, 0, 0))
    bk = bpy.context.active_object; assign_mat(bk, m_red); add_bevel(bk, 0.05, 2); smooth_shade(bk)
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.11, depth=1.92, location=(0, -1.4, 1.72), rotation=(0, math.pi/2, 0))
    broll = bpy.context.active_object; assign_mat(broll, m_gold); smooth_shade(broll)

    # Plush tufted bench seat
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, -0.62, 0.68), scale=(1.54, 0.92, 0.26))
    st = bpy.context.active_object; assign_mat(st, m_velvet); add_bevel(st, 0.08, 2); smooth_shade(st)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, -1.12, 1.08), scale=(1.54, 0.22, 0.72), rotation=(0.18, 0, 0))
    sb = bpy.context.active_object; assign_mat(sb, m_velvet); add_bevel(sb, 0.06, 2); smooth_shade(sb)

    # Plump gift sack in front corner
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.38, location=(-0.38, 0.62, 0.84), scale=(1.0, 0.9, 1.12))
    sk = bpy.context.active_object; assign_mat(sk, m_sack); smooth_shade(sk)
    bpy.ops.mesh.primitive_torus_add(major_segments=12, minor_segments=6, major_radius=0.14, minor_radius=0.045, location=(-0.38, 0.62, 1.2))
    tie = bpy.context.active_object; assign_mat(tie, m_gold); smooth_shade(tie)

    # Golden curled runners + 4 support struts
    for rx in (-0.82, 0.82):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(rx, 0.05, 0.06), scale=(0.08, 3.25, 0.09))
        bl = bpy.context.active_object; assign_mat(bl, m_gold); add_bevel(bl, 0.02, 1)
        bpy.ops.mesh.primitive_torus_add(major_segments=14, minor_segments=6, major_radius=0.38, minor_radius=0.045, location=(rx, 1.66, 0.44), rotation=(0, math.pi/2, 0))
        cu = bpy.context.active_object; assign_mat(cu, m_gold); smooth_shade(cu)
        for sy in (-0.88, 0.82):
            bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.045, depth=0.46, location=(rx, sy, 0.28))
            sr = bpy.context.active_object; assign_mat(sr, m_gold); smooth_shade(sr)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(rx, 0.0, 1.18), scale=(0.14, 2.35, 0.08))
        fur = bpy.context.active_object; assign_mat(fur, m_trim); add_bevel(fur, 0.02, 1)

    return export_glb("santa_sleigh.glb")

# ============================================================
# 2. REINDEER (reindeer.glb)
# ============================================================
def build_reindeer():
    clear_scene()
    m_fur = make_mat("DeerFur", (0.48, 0.28, 0.14, 1.0), metallic=0.0, roughness=0.78)
    m_belly = make_mat("DeerBelly", (0.76, 0.62, 0.46, 1.0), metallic=0.0, roughness=0.82)
    m_hoof = make_mat("DeerHoof", (0.12, 0.09, 0.08, 1.0), metallic=0.1, roughness=0.45)
    m_antler = make_mat("DeerAntler", (0.82, 0.72, 0.54, 1.0), metallic=0.05, roughness=0.65)
    m_nose = make_mat("RudolphNose", (0.95, 0.12, 0.16, 1.0), metallic=0.15, roughness=0.22, emit_rgba=(1.0, 0.15, 0.18, 1.0), emit_strength=1.4)
    m_collar = make_mat("DeerCollar", (0.78, 0.08, 0.12, 1.0), metallic=0.1, roughness=0.55)
    m_gold = make_mat("BellGold", (0.96, 0.78, 0.26, 1.0), metallic=0.9, roughness=0.2)

    # Torso (sculpted ellipsoid) + belly
    bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.42, location=(0, 0, 1.08), scale=(0.82, 1.58, 0.92))
    body = bpy.context.active_object; assign_mat(body, m_fur); smooth_shade(body)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=8, radius=0.28, location=(0, 0.02, 0.92), scale=(0.75, 1.35, 0.7))
    belly = bpy.context.active_object; assign_mat(belly, m_belly); smooth_shade(belly)

    # Graceful arched neck + head + tapered snout
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.18, depth=0.72, location=(0, 0.56, 1.46), rotation=(-0.36, 0, 0))
    neck = bpy.context.active_object; assign_mat(neck, m_fur); smooth_shade(neck)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.24, location=(0, 0.74, 1.82), scale=(0.88, 1.15, 0.92))
    head = bpy.context.active_object; assign_mat(head, m_fur); smooth_shade(head)
    bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=0.16, radius2=0.09, depth=0.34, location=(0, 1.02, 1.76), rotation=(-math.pi/2 + 0.18, 0, 0))
    snout = bpy.context.active_object; assign_mat(snout, m_belly); smooth_shade(snout)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=8, radius=0.068, location=(0, 1.2, 1.78))
    nose = bpy.context.active_object; assign_mat(nose, m_nose); smooth_shade(nose)

    # Eyes & ears & branching antlers
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=0.036, location=(sx*0.14, 0.88, 1.88))
        eye = bpy.context.active_object; assign_mat(eye, m_hoof); smooth_shade(eye)
        bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.075, radius2=0.015, depth=0.24, location=(sx*0.2, 0.64, 1.98), rotation=(0.25, sx*0.85, 0))
        ear = bpy.context.active_object; assign_mat(ear, m_fur); smooth_shade(ear)
        # Main antler beam + 2 tines
        bpy.ops.mesh.primitive_cylinder_add(vertices=7, radius=0.028, depth=0.66, location=(sx*0.22, 0.66, 2.28), rotation=(-0.22, sx*0.42, 0))
        a1 = bpy.context.active_object; assign_mat(a1, m_antler); smooth_shade(a1)
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.02, depth=0.32, location=(sx*0.32, 0.76, 2.38), rotation=(-0.7, sx*0.2, 0))
        a2 = bpy.context.active_object; assign_mat(a2, m_antler); smooth_shade(a2)
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.018, depth=0.28, location=(sx*0.38, 0.6, 2.52), rotation=(0.2, sx*0.65, 0))
        a3 = bpy.context.active_object; assign_mat(a3, m_antler); smooth_shade(a3)

    # Festive red collar + 3 golden jingle bells
    bpy.ops.mesh.primitive_torus_add(major_segments=14, minor_segments=6, major_radius=0.22, minor_radius=0.045, location=(0, 0.56, 1.42), rotation=(-0.36, 0, 0))
    col = bpy.context.active_object; assign_mat(col, m_collar); smooth_shade(col)
    for bx, by in ((0, 0.78), (-0.16, 0.72), (0.16, 0.72)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=0.055, location=(bx, by, 1.32))
        bl = bpy.context.active_object; assign_mat(bl, m_gold); smooth_shade(bl)

    # 4 tapered legs + dark hooves + cute fluffy tail
    for lx in (-0.22, 0.22):
        for ly in (-0.42, 0.42):
            bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.068, depth=0.88, location=(lx, ly, 0.5))
            lg = bpy.context.active_object; assign_mat(lg, m_fur); smooth_shade(lg)
            bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.072, depth=0.14, location=(lx, ly, 0.07))
            hf = bpy.context.active_object; assign_mat(hf, m_hoof); smooth_shade(hf)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=0.12, location=(0, -0.68, 1.24), scale=(0.8, 1.2, 0.9))
    tl = bpy.context.active_object; assign_mat(tl, m_belly); smooth_shade(tl)

    return export_glb("reindeer.glb")

# ============================================================
# 3. CHRISTMAS PIRATE SHIP HULL (pirate_hull.glb)
# ============================================================
def build_pirate_hull():
    clear_scene()
    m_wood = make_mat("HullWood", (0.48, 0.11, 0.11, 1.0), metallic=0.18, roughness=0.52)
    m_plank = make_mat("DeckPlank", (0.32, 0.16, 0.08, 1.0), metallic=0.05, roughness=0.72)
    m_gold = make_mat("ShipGold", (0.96, 0.77, 0.28, 1.0), metallic=0.88, roughness=0.22)
    m_seat = make_mat("BenchRed", (0.68, 0.08, 0.10, 1.0), metallic=0.0, roughness=0.78)
    m_bulb = make_mat("WarmBulb", (1.0, 0.92, 0.55, 1.0), emit_rgba=(1.0, 0.88, 0.45, 1.0), emit_strength=1.8)

    # Sculpted curved canoe/galleon hull via bmesh lofted ribs along X (-6.8 .. +6.8)
    bm = bmesh.new()
    xs = [-6.6, -5.2, -3.5, 0.0, 3.5, 5.2, 6.6]
    rings = []
    for x in xs:
        t = abs(x) / 6.6
        half_w = max(0.18, 1.75 * (1.0 - t ** 1.85))
        keel_z = 0.05 + (t ** 2.1) * 1.65
        top_z = 1.55 + (t ** 2.0) * 1.15
        pts = [
            (x, 0.0, keel_z),
            (x, half_w * 0.68, keel_z + 0.42),
            (x, half_w, top_z),
            (x, half_w * 0.86, top_z),
            (x, -half_w * 0.86, top_z),
            (x, -half_w, top_z),
            (x, -half_w * 0.68, keel_z + 0.42),
        ]
        rings.append([bm.verts.new(p) for p in pts])
    for i in range(len(rings) - 1):
        r1, r2 = rings[i], rings[i + 1]
        n = len(r1)
        for j in range(n):
            jn = (j + 1) % n
            bm.faces.new((r1[j], r1[jn], r2[jn], r2[j]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("PirateHullMesh")
    bm.to_mesh(mesh); bm.free()
    hull = bpy.data.objects.new("PirateHull", mesh)
    bpy.context.collection.objects.link(hull)
    assign_mat(hull, m_wood); smooth_shade(hull)

    # Inner wooden deck floor
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0.82), scale=(9.2, 2.75, 0.14))
    dk = bpy.context.active_object; assign_mat(dk, m_plank)

    # Gold gunwale trim + festive glowing bulbs along both sides
    for sy in (-1.72, 1.72):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, sy, 1.62), scale=(9.6, 0.16, 0.18))
        tr = bpy.context.active_object; assign_mat(tr, m_gold); add_bevel(tr, 0.03, 1)
        for bx in (-4.0, -2.4, -0.8, 0.8, 2.4, 4.0):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=0.11, location=(bx, sy * 1.04, 1.76))
            b = bpy.context.active_object; assign_mat(b, m_bulb); smooth_shade(b)

    # Sweeping golden reindeer figureheads & bells at both prows
    for sx in (-6.5, 6.5):
        bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=0.34, radius2=0.12, depth=0.52, location=(sx, 0, 2.85))
        bl = bpy.context.active_object; assign_mat(bl, m_gold); smooth_shade(bl)
        for ay in (-0.36, 0.36):
            bpy.ops.mesh.primitive_cylinder_add(vertices=7, radius=0.06, depth=1.18, location=(sx, ay, 3.35), rotation=(ay * 1.1, 0, 0))
            an = bpy.context.active_object; assign_mat(an, m_gold); smooth_shade(an)

    # 5 plush bench rows inside
    for sr in (-2, -1, 0, 1, 2):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sr * 1.68, 0, 1.12), scale=(0.64, 2.55, 0.42))
        bn = bpy.context.active_object; assign_mat(bn, m_seat); add_bevel(bn, 0.06, 1); smooth_shade(bn)

    return export_glb("pirate_hull.glb")

# ============================================================
# 4. HERO TREASURE CHEST BASE (chest_hero.glb)
# ============================================================
def build_chest_hero():
    clear_scene()
    m_wood = make_mat("ChestWood", (0.52, 0.11, 0.13, 1.0), metallic=0.15, roughness=0.42)
    m_gold = make_mat("ChestGold", (0.96, 0.77, 0.28, 1.0), metallic=0.9, roughness=0.2)
    m_gem = make_mat("ChestGem", (1.0, 0.88, 0.32, 1.0), metallic=0.85, roughness=0.12, emit_rgba=(1.0, 0.76, 0.15, 1.0), emit_strength=1.25)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0.40), scale=(1.58, 1.0, 0.80))
    base = bpy.context.active_object; assign_mat(base, m_wood); add_bevel(base, 0.04, 2); smooth_shade(base)
    for bz in (0.12, 0.76):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, bz), scale=(1.64, 1.06, 0.11))
        bd = bpy.context.active_object; assign_mat(bd, m_gold); add_bevel(bd, 0.02, 1)
    for bx in (-0.76, 0.76):
        for by in (-0.48, 0.48):
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(bx, by, 0.40), scale=(0.12, 0.12, 0.82))
            cb = bpy.context.active_object; assign_mat(cb, m_gold); add_bevel(cb, 0.02, 1)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0.53, 0.62), scale=(0.34, 0.1, 0.38))
    lk = bpy.context.active_object; assign_mat(lk, m_gold); add_bevel(lk, 0.03, 2)
    for gx, gy, gz, sc in ((-0.38, -0.1, 0.86, 0.18), (0.0, 0.06, 0.90, 0.22), (0.36, -0.05, 0.85, 0.17), (-0.18, 0.18, 0.84, 0.15), (0.22, 0.16, 0.85, 0.16)):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=sc, location=(gx, gy, gz))
        gm = bpy.context.active_object; assign_mat(gm, m_gem)

    return export_glb("chest_hero.glb")

# ============================================================
# 5. HAUNTED MANSION 3 THEME GHOSTS (ghost_nun / ghost_asylum / ghost_clown)
# ============================================================
def build_ghost_nun():
    clear_scene()
    m_robe = make_mat("NunRobe", (0.08, 0.02, 0.04, 1.0), roughness=0.92)
    m_trim = make_mat("NunBlood", (0.48, 0.04, 0.06, 1.0), roughness=0.72)
    m_face = make_mat("PorcelainFace", (0.88, 0.89, 0.92, 1.0), roughness=0.35)
    m_eye = make_mat("CrimsonEye", (1.0, 0.08, 0.12, 1.0), emit_rgba=(1.0, 0.05, 0.08, 1.0), emit_strength=3.5)

    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.68, radius2=0.22, depth=1.95, location=(0, 0, 1.02))
    robe = bpy.context.active_object; assign_mat(robe, m_robe); smooth_shade(robe)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.36, location=(0, -0.04, 2.08), scale=(0.95, 1.05, 1.18))
    hood = bpy.context.active_object; assign_mat(hood, m_robe); smooth_shade(hood)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=10, radius=0.24, location=(0, 0.14, 2.04), scale=(0.88, 0.72, 1.15))
    face = bpy.context.active_object; assign_mat(face, m_face); smooth_shade(face)
    for sx in (-0.09, 0.09):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=0.042, location=(sx, 0.29, 2.09))
        e = bpy.context.active_object; assign_mat(e, m_eye); smooth_shade(e)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0.27, 1.68), scale=(0.06, 0.04, 0.34))
    c1 = bpy.context.active_object; assign_mat(c1, m_trim)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0.27, 1.76), scale=(0.22, 0.04, 0.06))
    c2 = bpy.context.active_object; assign_mat(c2, m_trim)
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.08, depth=0.92, location=(sx*0.42, 0.32, 1.62), rotation=(1.15, 0, sx*0.25))
        arm = bpy.context.active_object; assign_mat(arm, m_robe); smooth_shade(arm)
        bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.055, radius2=0.01, depth=0.22, location=(sx*0.36, 0.74, 1.44), rotation=(1.4, 0, 0))
        cl = bpy.context.active_object; assign_mat(cl, m_face)
    return export_glb("ghost_nun.glb")

def build_ghost_asylum():
    clear_scene()
    m_gown = make_mat("AsylumGown", (0.72, 0.78, 0.84, 1.0), roughness=0.88)
    m_band = make_mat("Bandage", (0.86, 0.88, 0.90, 1.0), roughness=0.78)
    m_eye = make_mat("FrostEye", (0.25, 0.85, 1.0, 1.0), emit_rgba=(0.2, 0.85, 1.0, 1.0), emit_strength=3.6)

    bpy.ops.mesh.primitive_cone_add(vertices=14, radius1=0.58, radius2=0.24, depth=1.88, location=(0, 0, 0.98))
    gown = bpy.context.active_object; assign_mat(gown, m_gown); smooth_shade(gown)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=10, radius=0.28, location=(0, 0.14, 2.04), scale=(0.92, 1.0, 1.18))
    hd = bpy.context.active_object; assign_mat(hd, m_band); smooth_shade(hd)
    for bz in (1.92, 2.02, 2.14):
        bpy.ops.mesh.primitive_torus_add(major_segments=12, minor_segments=6, major_radius=0.26, minor_radius=0.032, location=(0, 0.14, bz), rotation=(0.18, 0.12, 0))
        b = bpy.context.active_object; assign_mat(b, m_gown); smooth_shade(b)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=0.055, location=(0.09, 0.36, 2.06))
    eye = bpy.context.active_object; assign_mat(eye, m_eye); smooth_shade(eye)
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.075, depth=1.05, location=(sx*0.44, 0.36, 1.56), rotation=(1.25, 0, sx*0.18))
        arm = bpy.context.active_object; assign_mat(arm, m_band); smooth_shade(arm)
    return export_glb("ghost_asylum.glb")

def build_ghost_clown():
    clear_scene()
    m_suit = make_mat("ClownSuit", (0.14, 0.08, 0.22, 1.0), roughness=0.72)
    m_ruff = make_mat("ClownYellow", (0.94, 0.72, 0.10, 1.0), roughness=0.55)
    m_face = make_mat("ClownMask", (0.98, 0.97, 0.92, 1.0), roughness=0.32)
    m_red = make_mat("ClownRed", (0.92, 0.12, 0.14, 1.0), emit_rgba=(0.95, 0.12, 0.14, 1.0), emit_strength=2.2)
    m_gold = make_mat("KeyGold", (0.96, 0.78, 0.22, 1.0), metallic=0.9, roughness=0.2)

    bpy.ops.mesh.primitive_cone_add(vertices=14, radius1=0.62, radius2=0.26, depth=1.82, location=(0, 0, 0.95))
    body = bpy.context.active_object; assign_mat(body, m_suit); smooth_shade(body)
    bpy.ops.mesh.primitive_torus_add(major_segments=14, minor_segments=6, major_radius=0.38, minor_radius=0.11, location=(0, 0, 1.78))
    rf = bpy.context.active_object; assign_mat(rf, m_ruff); smooth_shade(rf)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.32, location=(0, 0.04, 2.12))
    hd = bpy.context.active_object; assign_mat(hd, m_face); smooth_shade(hd)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=0.075, location=(0, 0.34, 2.10))
    ns = bpy.context.active_object; assign_mat(ns, m_red); smooth_shade(ns)
    for sx in (-0.12, 0.12):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=0.048, location=(sx, 0.30, 2.20))
        e = bpy.context.active_object; assign_mat(e, m_red); smooth_shade(e)
    # Oversized golden wind-up key on its back
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.055, depth=0.45, location=(0, -0.45, 1.55), rotation=(math.pi/2, 0, 0))
    ks = bpy.context.active_object; assign_mat(ks, m_gold)
    for kz in (1.76, 1.34):
        bpy.ops.mesh.primitive_torus_add(major_segments=12, minor_segments=6, major_radius=0.18, minor_radius=0.042, location=(0, -0.68, kz), rotation=(0, math.pi/2, 0))
        kr = bpy.context.active_object; assign_mat(kr, m_gold); smooth_shade(kr)
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.085, depth=0.92, location=(sx*0.44, 0.28, 1.62), rotation=(1.1, 0, sx*0.25))
        arm = bpy.context.active_object; assign_mat(arm, m_suit); smooth_shade(arm)
    return export_glb("ghost_clown.glb")

sizes = {
    "santa_sleigh.glb": build_santa_sleigh(),
    "reindeer.glb": build_reindeer(),
    "pirate_hull.glb": build_pirate_hull(),
    "chest_hero.glb": build_chest_hero(),
    "ghost_nun.glb": build_ghost_nun(),
    "ghost_asylum.glb": build_ghost_asylum(),
    "ghost_clown.glb": build_ghost_clown(),
}
result = {"status": "ok", "models": {k: f"{v/1024:.1f} KB" for k, v in sizes.items()}}
print("BLENDER_WAVE1_EXPORT:", result)
