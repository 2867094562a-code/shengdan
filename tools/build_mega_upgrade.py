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


def make_mat(name, color, metallic=0.0, roughness=0.5, emit=None, emit_strength=0.0, alpha=1.0):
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
    obj.data.polygons.foreach_set("use_smooth", [True] * len(obj.data.polygons))
    obj.data.update()


def add_box(name, loc, size, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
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


def add_sphere(name, loc, radius, mat, segs=10, rings=7, scale=(1, 1, 1), rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=rings, radius=radius, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    if scale != (1, 1, 1):
        obj.scale = scale
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    set_smooth(obj)
    obj.data.materials.append(mat)
    return obj


def add_torus(name, loc, major_r, minor_r, mat, maj_seg=18, min_seg=6, rot=(0, 0, 0)):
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
    set_smooth(obj)
    obj.data.materials.append(mat)
    return obj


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
# 1. REBUILT FERRIS CABIN — HOLLOW PANORAMIC INTERIOR + PLUSH SEATS + TABLE!
# Origin at top pivot (0,0,0), hangs down to Z = -2.42 (Three.js Y = -2.42)
# ============================================================================
def build_ferris_cabin():
    clear_scene()
    m_gold = make_mat("CabGold", (0.95, 0.78, 0.28, 1.0), metallic=0.86, roughness=0.22)
    m_red = make_mat("CabRed", (0.70, 0.11, 0.16, 1.0), metallic=0.22, roughness=0.38)
    m_velvet = make_mat("CabVelvet", (0.82, 0.14, 0.22, 1.0), metallic=0.05, roughness=0.72)
    m_cream = make_mat("CabCream", (0.95, 0.90, 0.80, 1.0), roughness=0.58)
    m_wood = make_mat("CabWood", (0.42, 0.24, 0.12, 1.0), roughness=0.52)
    m_glow = make_mat("CabGlow", (1.0, 0.94, 0.68, 1.0), roughness=0.18, emit=(1.0, 0.90, 0.55, 1.0), emit_strength=2.2)

    # Top hanger rod & ornate dome roof
    add_cyl("HangerRod", (0, 0, -0.26), 0.065, 0.52, m_gold, verts=8)
    add_cyl("RoofDome", (0, 0, -0.62), 1.18, 0.42, m_red, verts=8, r2=0.36)
    add_torus("RoofRim", (0, 0, -0.82), 1.16, 0.058, m_gold, maj_seg=20, min_seg=6)
    # 8 fairy lights around roof interior rim
    for i in range(8):
        a = (i / 8.0) * math.tau
        add_sphere(f"RoofLight_{i}", (math.cos(a) * 1.06, math.sin(a) * 1.06, -0.86), 0.042, m_glow, segs=6, rings=5)

    # Hardwood floor + cozy circular cream-red rug
    add_cyl("Floor", (0, 0, -2.38), 1.12, 0.12, m_wood, verts=8)
    add_cyl("FloorRug", (0, 0, -2.31), 0.72, 0.025, m_cream, verts=16)

    # HOLLOW 8-panel octagonal waist wall (leaves the ENTIRE interior open so seats are 100% visible!)
    for i in range(8):
        a = (i / 8.0) * math.tau + math.pi / 8.0
        wx = math.cos(a) * 1.06
        wy = math.sin(a) * 1.06
        # Exterior red panel
        add_box(f"WallExt_{i}", (wx, wy, -2.06), (0.06, 0.88, 0.56), m_red, rot=(0, 0, a))
        # Interior warm cream paneling
        add_box(f"WallInt_{i}", (math.cos(a) * 1.02, math.sin(a) * 1.02, -2.06), (0.025, 0.82, 0.52), m_cream, rot=(0, 0, a))

    # Gold waist handrail & lower trim
    add_torus("WaistGold", (0, 0, -1.77), 1.09, 0.045, m_gold, maj_seg=20, min_seg=6)
    add_torus("BaseGold", (0, 0, -2.36), 1.12, 0.042, m_gold, maj_seg=20, min_seg=6)

    # 8 slender corner window mullions (panoramic 360-degree view!)
    for i in range(8):
        a = (i / 8.0) * math.tau
        add_cyl(f"Mullion_{i}", (math.cos(a) * 1.06, math.sin(a) * 1.06, -1.30), 0.028, 0.96, m_gold, verts=6)

    # TWIN FACING PLUSH VELVET SEATS (BenchA at Y=-0.58, BenchB at Y=+0.58 -> Three.js Z=+0.58 / -0.58)
    for side_tag, sy in (("A", -0.58), ("B", 0.58)):
        sign = 1 if sy < 0 else -1
        # Wooden seat base
        add_box(f"SeatBase_{side_tag}", (0, sy, -2.14), (1.28, 0.44, 0.36), m_wood)
        # Plush crimson velvet cushion
        add_box(f"SeatCush_{side_tag}", (0, sy, -1.94), (1.30, 0.46, 0.11), m_velvet)
        # Padded tufted backrest
        add_box(f"SeatBack_{side_tag}", (0, sy - sign * 0.21, -1.68), (1.28, 0.10, 0.42), m_velvet)
        # Gold trim bar on backrest top & armrests
        add_box(f"BackTrim_{side_tag}", (0, sy - sign * 0.21, -1.46), (1.30, 0.06, 0.045), m_gold)
        for ax in (-0.63, 0.63):
            add_box(f"Arm_{side_tag}_{ax}", (ax, sy, -1.78), (0.06, 0.44, 0.06), m_gold)

    # Central miniature walnut coffee table + glowing brass candle lantern + 2 cocoa mugs
    add_cyl("TableLeg", (0, 0, -2.14), 0.055, 0.38, m_wood, verts=8)
    add_cyl("TableTop", (0, 0, -1.94), 0.28, 0.045, m_wood, verts=14)
    add_torus("TableRim", (0, 0, -1.94), 0.28, 0.015, m_gold, maj_seg=16, min_seg=5)
    add_cyl("LanternBase", (0, 0, -1.90), 0.065, 0.04, m_gold, verts=8)
    add_cyl("LanternGlass", (0, 0, -1.82), 0.052, 0.13, m_glow, verts=8)
    add_cyl("LanternCap", (0, 0, -1.74), 0.070, 0.04, m_gold, verts=8, r2=0.02)
    for mx in (-0.15, 0.15):
        add_cyl(f"Mug_{mx}", (mx, 0.06, -1.88), 0.036, 0.08, m_cream, verts=8)

    # Overhead crystal chandelier lamp
    add_cyl("LampStem", (0, 0, -0.88), 0.025, 0.18, m_gold, verts=6)
    add_sphere("CabLamp", (0, 0, -0.98), 0.13, m_glow, segs=10, rings=7)
    add_torus("LampRing", (0, 0, -0.96), 0.18, 0.02, m_gold, maj_seg=14, min_seg=5)

    return export_glb("ferris_cabin.glb")


# ============================================================================
# 2. CHRISTMAS OUTDOOR KITCHEN / COOKING HEARTH (linked to Greenhouse!)
# Footprint: 4.8m (X) x 3.4m (Y)
# ============================================================================
def build_cooking_hearth():
    clear_scene()
    m_brick = make_mat("KitBrick", (0.58, 0.26, 0.18, 1.0), roughness=0.88)
    m_stone = make_mat("KitStone", (0.76, 0.74, 0.70, 1.0), roughness=0.75)
    m_wood = make_mat("KitWood", (0.44, 0.25, 0.12, 1.0), roughness=0.72)
    m_butcher = make_mat("KitButcher", (0.76, 0.56, 0.34, 1.0), roughness=0.58)
    m_copper = make_mat("KitCopper", (0.86, 0.46, 0.24, 1.0), metallic=0.85, roughness=0.25)
    m_iron = make_mat("KitIron", (0.14, 0.16, 0.19, 1.0), metallic=0.75, roughness=0.38)
    m_roof = make_mat("KitRoof", (0.58, 0.10, 0.14, 1.0), roughness=0.68)
    m_snow = make_mat("KitSnow", (0.94, 0.97, 1.0, 1.0), roughness=0.75)
    m_fire = make_mat("KitFire", (1.0, 0.45, 0.06, 1.0), roughness=0.2, emit=(1.0, 0.42, 0.04, 1.0), emit_strength=2.8)
    m_soup = make_mat("KitSoup", (0.96, 0.58, 0.14, 1.0), roughness=0.25, emit=(0.85, 0.45, 0.08, 1.0), emit_strength=0.4)
    m_pine = make_mat("KitPine", (0.08, 0.38, 0.16, 1.0), roughness=0.72)
    m_gold = make_mat("KitGold", (0.95, 0.78, 0.28, 1.0), metallic=0.85, roughness=0.22)
    m_glow = make_mat("KitGlow", (1.0, 0.94, 0.65, 1.0), roughness=0.2, emit=(1.0, 0.90, 0.50, 1.0), emit_strength=2.2)

    # Timber floor deck
    add_box("Deck", (0, 0, 0.08), (5.0, 3.6, 0.16), m_wood)
    # 4 corner timber posts
    for px in (-2.25, 2.25):
        for py in (-1.55, 1.55):
            add_cyl(f"Post_{px}_{py}", (px, py, 1.48), 0.10, 2.75, m_wood, verts=8)
    # Pitched alpine roof + snow cap
    add_box("RoofN", (0, 0.95, 3.18), (5.5, 2.25, 0.14), m_roof, rot=(-0.38, 0, 0))
    add_box("RoofS", (0, -0.95, 3.18), (5.5, 2.25, 0.14), m_roof, rot=(0.38, 0, 0))
    add_box("SnowN", (0, 0.95, 3.27), (5.4, 2.15, 0.08), m_snow, rot=(-0.38, 0, 0))
    add_box("SnowS", (0, -0.95, 3.27), (5.4, 2.15, 0.08), m_snow, rot=(0.38, 0, 0))
    add_box("Ridge", (0, 0, 3.60), (5.55, 0.20, 0.20), m_wood)
    # Festive wreath & fairy lights on front eave (Blender -Y -> Three.js +Z)
    add_torus("Wreath", (0, -1.62, 2.78), 0.34, 0.085, m_pine, maj_seg=14, min_seg=6, rot=(math.pi / 2, 0, 0))
    for i in range(9):
        lx = -2.0 + i * 0.5
        add_sphere(f"EaveLight_{i}", (lx, -1.78, 2.72), 0.055, m_glow, segs=6, rings=5)

    # Left side: Brick Wood-Fired Stove + Tall Chimney + Glowing Firebox + Simmering Copper Cauldron
    add_box("StoveBase", (-1.15, 0.55, 0.56), (1.75, 1.25, 0.92), m_brick)
    add_box("StoveTop", (-1.15, 0.55, 1.05), (1.88, 1.36, 0.10), m_stone)
    add_box("Chimney", (-1.15, 0.95, 2.45), (0.68, 0.58, 2.85), m_brick)
    add_box("ChimneyCap", (-1.15, 0.95, 3.92), (0.82, 0.72, 0.12), m_stone)
    # Glowing firebox opening in front
    add_box("Firebox", (-1.15, -0.06, 0.54), (0.68, 0.12, 0.44), m_fire)
    # Iron grate & simmering copper soup cauldron
    add_cyl("StoveGrate", (-1.15, 0.45, 1.12), 0.38, 0.04, m_iron, verts=12)
    add_sphere("Cauldron", (-1.15, 0.45, 1.38), 0.36, m_copper, segs=12, rings=8, scale=(1.0, 1.0, 0.82))
    add_cyl("SoupSurface", (-1.15, 0.45, 1.56), 0.28, 0.04, m_soup, verts=12)
    add_torus("CauldronRim", (-1.15, 0.45, 1.58), 0.30, 0.025, m_gold, maj_seg=14, min_seg=5)
    # Wooden soup ladle leaning in cauldron
    add_cyl("Ladle", (-0.98, 0.45, 1.78), 0.02, 0.55, m_wood, verts=6, rot=(0, 0.35, 0))

    # Right side: Butcher-block Prep Counter + Cutting Board + Copper Pan + Spice Jars
    add_box("CounterBase", (0.95, 0.55, 0.54), (2.20, 1.15, 0.88), m_wood)
    add_box("CounterTop", (0.95, 0.55, 1.02), (2.34, 1.28, 0.10), m_butcher)
    # Cutting board & fresh veggies on counter
    add_box("CutBoard", (0.55, 0.45, 1.09), (0.68, 0.46, 0.04), m_wood)
    add_sphere("VeggieTom", (0.42, 0.42, 1.16), 0.065, m_roof, segs=8, rings=6)
    add_cyl("VeggieCar", (0.66, 0.48, 1.14), 0.032, 0.20, m_soup, verts=7, rot=(0, math.pi / 2, 0.4), r2=0.012)
    # Copper skillet on right side of counter
    add_cyl("Skillet", (1.48, 0.50, 1.12), 0.22, 0.08, m_copper, verts=12)
    add_cyl("SkilletHandle", (1.82, 0.50, 1.14), 0.022, 0.32, m_iron, verts=6, rot=(0, math.pi / 2, 0))
    # Overhead pot rack with 2 hanging copper pots
    add_cyl("PotBar", (0.95, 0.55, 2.38), 0.025, 2.1, m_iron, verts=6, rot=(0, math.pi / 2, 0))
    for hx in (0.45, 1.35):
        add_cyl(f"HangRod_{hx}", (hx, 0.55, 2.18), 0.012, 0.36, m_iron, verts=5)
        add_cyl(f"HangPot_{hx}", (hx, 0.55, 1.96), 0.16, 0.14, m_copper, verts=10)

    return export_glb("cooking_hearth.glb")


# ============================================================================
# 3. ALPINE SKI SUMMIT START GATE (for the new Downhill Ski Slope!)
# ============================================================================
def build_ski_lodge_gate():
    clear_scene()
    m_wood = make_mat("SkiWood", (0.46, 0.26, 0.13, 1.0), roughness=0.78)
    m_red = make_mat("SkiRed", (0.82, 0.12, 0.18, 1.0), roughness=0.45)
    m_white = make_mat("SkiWhite", (0.95, 0.97, 1.0, 1.0), roughness=0.55)
    m_gold = make_mat("SkiGold", (0.96, 0.80, 0.28, 1.0), metallic=0.85, roughness=0.22)
    m_pine = make_mat("SkiPine", (0.07, 0.36, 0.16, 1.0), roughness=0.75)
    m_glow = make_mat("SkiGlow", (1.0, 0.94, 0.62, 1.0), roughness=0.2, emit=(1.0, 0.90, 0.48, 1.0), emit_strength=2.5)
    m_cyan = make_mat("SkiCyan", (0.18, 0.72, 0.96, 1.0), metallic=0.3, roughness=0.25)

    # Twin timber gate towers (opening X in [-2.6, +2.6])
    for sx in (-2.9, 2.9):
        add_box(f"Base_{sx}", (sx, 0, 0.35), (0.65, 0.65, 0.70), m_wood)
        add_cyl(f"Col_{sx}", (sx, 0, 2.15), 0.18, 3.60, m_wood, verts=8)
        # Warm hanging alpine lantern on each tower
        add_box(f"Brk_{sx}", (sx * 0.85, -0.35, 3.15), (0.10, 0.45, 0.10), m_wood)
        add_cyl(f"Lan_{sx}", (sx * 0.85, -0.52, 2.92), 0.14, 0.28, m_glow, verts=6)
        add_cyl(f"LanCap_{sx}", (sx * 0.85, -0.52, 3.10), 0.18, 0.10, m_red, verts=6, r2=0.04)

    # Pitched alpine timber header roof + snow cap
    add_box("CrossBeam", (0, 0, 3.85), (6.8, 0.42, 0.36), m_wood)
    add_box("Banner", (0, -0.24, 3.45), (5.2, 0.08, 0.56), m_red)
    add_box("BannerTrimT", (0, -0.26, 3.74), (5.26, 0.10, 0.06), m_gold)
    add_box("BannerTrimB", (0, -0.26, 3.16), (5.26, 0.10, 0.06), m_gold)
    add_box("RoofF", (0, -0.55, 4.35), (7.2, 1.35, 0.14), m_red, rot=(0.42, 0, 0))
    add_box("RoofB", (0, 0.55, 4.35), (7.2, 1.35, 0.14), m_red, rot=(-0.42, 0, 0))
    add_box("SnowF", (0, -0.55, 4.44), (7.1, 1.25, 0.09), m_white, rot=(0.42, 0, 0))
    add_box("SnowB", (0, 0.55, 4.44), (7.1, 1.25, 0.09), m_white, rot=(-0.42, 0, 0))

    # Crossed decorative skis on both sides + pine wreath
    for sx in (-3.35, 3.35):
        add_box(f"SkiA_{sx}", (sx, -0.20, 1.65), (0.14, 0.04, 1.85), m_cyan, rot=(0, 0.24, 0))
        add_box(f"SkiB_{sx}", (sx, -0.24, 1.65), (0.14, 0.04, 1.85), m_red, rot=(0, -0.24, 0))
    add_torus("CenterWreath", (0, -0.32, 4.18), 0.36, 0.09, m_pine, maj_seg=14, min_seg=6, rot=(math.pi / 2, 0, 0))

    # Fairy lights along the start banner
    for i in range(9):
        lx = -2.4 + i * 0.6
        add_sphere(f"GateBulb_{i}", (lx, -0.32, 3.12), 0.06, m_glow, segs=6, rings=5)

    return export_glb("ski_lodge_gate.glb")


# ============================================================================
# 4. FESTIVE CHRISTMAS PERIMETER DECOR CLUSTER (Gift Stack + Mini Lit Pine + Lantern)
# Compact 1.35m footprint for enriching village facilities with Christmas atmosphere!
# ============================================================================
def build_xmas_decor_cluster():
    clear_scene()
    m_pine = make_mat("DecPine", (0.06, 0.34, 0.16, 1.0), roughness=0.78)
    m_snow = make_mat("DecSnow", (0.94, 0.97, 1.0, 1.0), roughness=0.75)
    m_red = make_mat("DecRed", (0.85, 0.12, 0.18, 1.0), roughness=0.36)
    m_green = make_mat("DecGreen", (0.10, 0.56, 0.28, 1.0), roughness=0.38)
    m_blue = make_mat("DecBlue", (0.16, 0.48, 0.88, 1.0), roughness=0.36)
    m_gold = make_mat("DecGold", (0.96, 0.80, 0.28, 1.0), metallic=0.86, roughness=0.22)
    m_iron = make_mat("DecIron", (0.14, 0.18, 0.22, 1.0), metallic=0.75, roughness=0.35)
    m_glow = make_mat("DecGlow", (1.0, 0.94, 0.62, 1.0), roughness=0.18, emit=(1.0, 0.90, 0.48, 1.0), emit_strength=2.6)

    # Mini snow-dusted potted Christmas tree with star topper & baubles
    add_cyl("Pot", (-0.25, 0, 0.18), 0.24, 0.36, m_red, verts=10, r2=0.28)
    add_cyl("TreeT1", (-0.25, 0, 0.68), 0.52, 0.72, m_pine, verts=10, r2=0.14)
    add_cyl("TreeT2", (-0.25, 0, 1.12), 0.38, 0.62, m_pine, verts=10, r2=0.06)
    add_cyl("TreeSnow", (-0.25, 0, 1.24), 0.34, 0.28, m_snow, verts=10, r2=0.05)
    add_sphere("StarTop", (-0.25, 0, 1.52), 0.10, m_glow, segs=6, rings=5)
    for k in range(6):
        a = (k / 6.0) * math.tau
        add_sphere(f"Orn_{k}", (-0.25 + math.cos(a) * 0.34, math.sin(a) * 0.34, 0.62 + (k % 2) * 0.34), 0.055, m_gold if k % 2 == 0 else m_red, segs=6, rings=5)

    # 3 Wrapped Christmas Gift Boxes with golden ribbons
    gifts = [
        (0.32, -0.18, 0.22, (0.42, 0.42, 0.42), m_red),
        (0.38, 0.24, 0.17, (0.34, 0.34, 0.34), m_blue),
        (0.32, -0.18, 0.54, (0.26, 0.26, 0.24), m_green),
    ]
    for i, (gx, gy, gz, gsz, gmat) in enumerate(gifts):
        add_box(f"Gift_{i}", (gx, gy, gz), gsz, gmat)
        add_box(f"RibA_{i}", (gx, gy, gz), (gsz[0] + 0.02, 0.05, gsz[2] + 0.02), m_gold)
        add_box(f"RibB_{i}", (gx, gy, gz), (0.05, gsz[1] + 0.02, gsz[2] + 0.02), m_gold)

    # Vintage wrought-iron warm Christmas lantern post
    add_cyl("LanPost", (-0.10, 0.38, 0.95), 0.04, 1.90, m_iron, verts=7)
    add_cyl("LanHead", (-0.10, 0.38, 2.02), 0.14, 0.28, m_glow, verts=6)
    add_cyl("LanRoof", (-0.10, 0.38, 2.22), 0.20, 0.14, m_iron, verts=6, r2=0.02)

    return export_glb("xmas_decor_cluster.glb")


if __name__ == "__main__":
    res = {
        "ferris_cabin.glb": build_ferris_cabin(),
        "cooking_hearth.glb": build_cooking_hearth(),
        "ski_lodge_gate.glb": build_ski_lodge_gate(),
        "xmas_decor_cluster.glb": build_xmas_decor_cluster(),
    }
    print("MEGA_UPGRADE_EXPORT_OK:", res, "TOTAL_KB:", round(sum(res.values()), 1))
