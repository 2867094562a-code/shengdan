"""
Blender Wave 4 & Wave 5 Final Lightweight Hero Model Generator for 3D Christmas Snow Village
Exports 10 strictly web-optimized .glb files (< 55 KB each, PBR materials, zero bloat textures)
into /Users/k/Desktop/shengdan/models/
Note: Never calls read_factory_settings() so the live Blender MCP addon stays connected!
"""
import bpy
import math
import os

OUT_DIR = "/Users/k/Desktop/shengdan/models"
os.makedirs(OUT_DIR, exist_ok=True)


def clear_scene():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for mesh in list(bpy.data.meshes):
        if mesh.users == 0:
            bpy.data.meshes.remove(mesh)
    for mat in list(bpy.data.materials):
        if mat.users == 0:
            bpy.data.materials.remove(mat)


def make_mat(name, rgba, metallic=0.1, roughness=0.45, emission=None, emission_strength=1.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        if emission is not None and "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = emission
            bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def add_box(name, loc, scale, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    o.data.materials.append(mat)
    return o


def add_cyl(name, loc, r, h, mat, verts=10, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(mat)
    return o


def add_cone(name, loc, r1, r2, h, mat, verts=10, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=h, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(mat)
    return o


def add_sphere(name, loc, r, mat, segs=9, rings=6, scale=(1, 1, 1), rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=rings, radius=r, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    o.data.materials.append(mat)
    return o


def add_torus(name, loc, major_r, minor_r, mat, maj_seg=14, min_seg=5, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(
        major_radius=major_r, minor_radius=minor_r,
        major_segments=maj_seg, minor_segments=min_seg,
        location=loc, rotation=rot
    )
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(mat)
    return o


def export_glb(filename):
    path = os.path.join(OUT_DIR, filename)
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(
        filepath=path,
        export_format='GLB',
        use_selection=True,
        export_apply=True,
        export_yup=True,
        export_materials='EXPORT',
        export_draco_mesh_compression_enable=False
    )
    return round(os.path.getsize(path) / 1024.0, 1)


# ============================================================
# WAVE 4: ARCHITECTURAL LANDMARKS & RIDES (5 MODELS)
# ============================================================

def build_drop_carriage():
    clear_scene()
    m_gold = make_mat("DropGold", (0.95, 0.78, 0.28, 1), metallic=0.88, roughness=0.22)
    m_red = make_mat("DropRed", (0.78, 0.11, 0.16, 1), metallic=0.35, roughness=0.32)
    m_dark = make_mat("DropDark", (0.12, 0.15, 0.22, 1), metallic=0.65, roughness=0.38)
    m_neon = make_mat("DropNeon", (0.22, 0.85, 0.98, 1), emission=(0.22, 0.85, 0.98, 1), emission_strength=2.2)

    add_torus("MainRing", (0, 0, 0), 2.35, 0.34, m_gold, maj_seg=16, min_seg=6)
    add_torus("NeonHalo", (0, 0, -0.30), 2.55, 0.08, m_neon, maj_seg=16, min_seg=5)
    for i in range(8):
        a = (i / 8.0) * math.pi * 2
        sx, sy = math.cos(a) * 2.52, math.sin(a) * 2.52
        add_box(f"Seat_{i}", (sx, sy, 0.25), (0.62, 0.56, 0.18), m_dark, rot=(0, 0, a))
        add_box(f"Back_{i}", (math.cos(a) * 2.25, math.sin(a) * 2.25, 0.72), (0.16, 0.52, 0.92), m_red, rot=(0, 0, a))
        add_torus(f"Bar_{i}", (math.cos(a) * 2.50, math.sin(a) * 2.50, 0.84), 0.24, 0.04, m_gold, maj_seg=8, min_seg=4, rot=(math.pi / 2, 0, a))

    return export_glb("drop_carriage.glb")


def build_pavilion_gazebo():
    clear_scene()
    m_wood = make_mat("PavWood", (0.42, 0.24, 0.12, 1), roughness=0.78)
    m_gold = make_mat("PavGold", (0.94, 0.76, 0.28, 1), metallic=0.85, roughness=0.25)
    m_snow = make_mat("PavSnow", (0.93, 0.96, 1.0, 1), roughness=0.82)
    m_glow = make_mat("PavGlow", (1.0, 0.92, 0.62, 1), emission=(1.0, 0.88, 0.45, 1), emission_strength=2.4)

    # Octagonal raised stone/timber deck + 8 ornate columns + tiered snow pagoda roof
    add_cyl("Base", (0, 0, 0.22), 4.25, 0.44, m_wood, verts=8)
    add_torus("EaveRing", (0, 0, 3.55), 4.45, 0.14, m_gold, maj_seg=16, min_seg=5)
    add_cone("RoofLow", (0, 0, 4.45), 4.95, 1.45, 1.85, m_snow, verts=8)
    add_cone("RoofTop", (0, 0, 5.55), 1.65, 0.15, 0.85, m_wood, verts=8)
    add_sphere("Finial", (0, 0, 6.08), 0.22, m_gold, segs=8, rings=6)
    add_cyl("CenterLantern", (0, 0, 3.25), 0.28, 0.48, m_glow, verts=6)
    for i in range(8):
        a = (i / 8.0) * math.pi * 2
        px, py = math.cos(a) * 3.72, math.sin(a) * 3.72
        add_cyl(f"Col_{i}", (px, py, 1.98), 0.14, 3.12, m_wood, verts=8)
        add_torus(f"Cap_{i}", (px, py, 3.45), 0.18, 0.04, m_gold, maj_seg=8, min_seg=4)

    return export_glb("pavilion_gazebo.glb")


def build_market_stall():
    clear_scene()
    m_wood = make_mat("MktWood", (0.48, 0.28, 0.14, 1), roughness=0.78)
    m_red = make_mat("MktRed", (0.80, 0.14, 0.18, 1), roughness=0.52)
    m_cream = make_mat("MktCream", (0.98, 0.95, 0.88, 1), roughness=0.55)
    m_green = make_mat("MktGreen", (0.12, 0.48, 0.24, 1), roughness=0.72)
    m_gold = make_mat("MktGold", (0.95, 0.78, 0.28, 1), metallic=0.85, roughness=0.25)

    # Rustic timber counter + 4 corner posts + striped awning roof + Christmas wreath
    add_box("CounterBase", (0, 0, 0.52), (4.2, 1.5, 1.04), m_wood)
    add_box("CounterTop", (0, 0, 1.08), (4.45, 1.72, 0.10), m_cream)
    for px in (-1.95, 1.95):
        for py in (-0.68, 0.68):
            add_cyl(f"Post_{px}_{py}", (px, py, 1.65), 0.075, 2.3, m_wood, verts=6)
    # Striped awning panels
    for s in range(7):
        sx = -1.95 + s * 0.65
        add_box(f"Awning_{s}", (sx, 0, 2.95), (0.64, 2.15, 0.12), m_red if s % 2 == 0 else m_cream, rot=(0.24, 0, 0))
    # Festive front wreath
    add_torus("Wreath", (0, -0.82, 2.55), 0.28, 0.075, m_green, maj_seg=12, min_seg=5, rot=(math.pi / 2, 0, 0))
    add_sphere("Bow", (0, -0.86, 2.26), 0.09, m_gold, segs=6, rings=5)

    return export_glb("market_stall.glb")


def build_target_booth():
    clear_scene()
    m_wood = make_mat("TgWood", (0.44, 0.25, 0.12, 1), roughness=0.8)
    m_red = make_mat("TgRed", (0.78, 0.12, 0.16, 1), roughness=0.45)
    m_gold = make_mat("TgGold", (0.95, 0.78, 0.28, 1), metallic=0.85, roughness=0.22)
    m_snow = make_mat("TgSnow", (0.93, 0.96, 1.0, 1), roughness=0.82)

    # Carnival shooting gallery frame, counter, scalloped valence & snowy roof
    add_box("Counter", (0, -2.0, 0.56), (6.6, 0.88, 1.12), m_wood)
    add_box("CounterTrim", (0, -2.0, 1.14), (6.75, 0.98, 0.09), m_gold)
    add_box("BackWall", (0, 2.1, 1.85), (6.6, 0.22, 3.7), m_wood)
    for px in (-3.2, 3.2):
        add_cyl(f"PF_{px}", (px, -2.0, 1.85), 0.12, 3.7, m_red, verts=8)
        add_cyl(f"PB_{px}", (px, 2.0, 1.85), 0.12, 3.7, m_red, verts=8)
    add_box("RoofDeck", (0, 0, 3.82), (7.2, 4.9, 0.24), m_red)
    add_box("RoofSnow", (0, 0, 3.98), (7.3, 5.0, 0.12), m_snow)
    add_box("FrontMarquee", (0, -2.42, 3.62), (6.8, 0.14, 0.48), m_gold)

    return export_glb("target_booth.glb")


def build_snow_snowman_npc():
    clear_scene()
    m_snow = make_mat("SmSnow", (0.95, 0.97, 1.0, 1), roughness=0.72)
    m_red = make_mat("SmRed", (0.85, 0.12, 0.18, 1), roughness=0.55)
    m_orange = make_mat("SmCarrot", (0.96, 0.45, 0.06, 1), roughness=0.45)
    m_dark = make_mat("SmCoal", (0.08, 0.09, 0.12, 1), roughness=0.6)
    m_wood = make_mat("SmTwig", (0.36, 0.20, 0.09, 1), roughness=0.9)

    add_sphere("Bot", (0, 0, 0.52), 0.58, m_snow, segs=10, rings=7)
    add_sphere("Mid", (0, 0, 1.24), 0.42, m_snow, segs=10, rings=7)
    add_sphere("Head", (0, 0, 1.82), 0.30, m_snow, segs=10, rings=7)
    # Scarf + top hat
    add_torus("Scarf", (0, 0, 1.56), 0.31, 0.08, m_red, maj_seg=12, min_seg=5)
    add_box("ScarfTail", (0.22, -0.26, 1.34), (0.14, 0.06, 0.42), m_red, rot=(0.25, 0, -0.3))
    add_cyl("HatBrim", (0, 0, 2.08), 0.36, 0.06, m_dark, verts=12)
    add_cyl("HatBand", (0, 0, 2.15), 0.24, 0.09, m_red, verts=12)
    add_cyl("HatTop", (0, 0, 2.34), 0.23, 0.34, m_dark, verts=12)
    # Carrot nose, coal eyes & buttons, twig arms
    add_cone("Nose", (0, -0.34, 1.82), 0.055, 0.01, 0.26, m_orange, verts=7, rot=(math.pi / 2, 0, 0))
    add_sphere("EyeL", (-0.11, -0.26, 1.90), 0.036, m_dark, segs=6, rings=5)
    add_sphere("EyeR", (0.11, -0.26, 1.90), 0.036, m_dark, segs=6, rings=5)
    for bz in (1.12, 1.28, 1.42):
        add_sphere(f"Btn_{bz}", (0, -0.40, bz), 0.04, m_dark, segs=6, rings=5)
    add_cyl("ArmL", (-0.54, 0, 1.34), 0.035, 0.62, m_wood, verts=6, rot=(0, 1.15, 0))
    add_cyl("ArmR", (0.54, 0, 1.34), 0.035, 0.62, m_wood, verts=6, rot=(0, -1.15, 0))

    return export_glb("snow_snowman_npc.glb")


# ============================================================
# WAVE 5: ATMOSPHERE, HEARTH & HERO PROPS (5 MODELS)
# ============================================================

def build_campfire_pit():
    clear_scene()
    m_stone = make_mat("CfStone", (0.42, 0.45, 0.50, 1), roughness=0.92)
    m_log = make_mat("CfLog", (0.34, 0.18, 0.08, 1), roughness=0.9)
    m_ember = make_mat("CfEmber", (1.0, 0.35, 0.05, 1), emission=(1.0, 0.35, 0.05, 1), emission_strength=2.8)

    # Ring of 12 sculpted snow-rimmed hearth stones
    for i in range(12):
        a = (i / 12.0) * math.pi * 2
        add_sphere(f"Stone_{i}", (math.cos(a) * 1.18, math.sin(a) * 1.18, 0.20), 0.28, m_stone, segs=7, rings=5, scale=(1.15, 0.9, 0.78))
    add_cyl("EmberBed", (0, 0, 0.12), 0.88, 0.16, m_ember, verts=12)
    # Tepee-stacked firewood logs
    for i in range(6):
        a = (i / 6.0) * math.pi * 2
        add_cyl(f"Log_{i}", (math.cos(a) * 0.36, math.sin(a) * 0.36, 0.38), 0.095, 1.05, m_log, verts=7, rot=(0.52 * math.sin(a), -0.52 * math.cos(a), a))

    return export_glb("campfire_pit.glb")


def build_hotspring_lantern():
    clear_scene()
    m_stone = make_mat("HsStone", (0.52, 0.54, 0.58, 1), roughness=0.88)
    m_glow = make_mat("HsGlow", (1.0, 0.90, 0.58, 1), emission=(1.0, 0.84, 0.42, 1), emission_strength=2.5)
    m_snow = make_mat("HsSnow", (0.94, 0.97, 1.0, 1), roughness=0.82)

    # Traditional Yukimi-doro snow-viewing stone lantern
    add_cyl("Base", (0, 0, 0.12), 0.34, 0.24, m_stone, verts=6)
    add_cyl("Post", (0, 0, 0.52), 0.14, 0.58, m_stone, verts=6)
    add_cyl("Platform", (0, 0, 0.86), 0.36, 0.12, m_stone, verts=6)
    add_cyl("FireBox", (0, 0, 1.12), 0.20, 0.42, m_glow, verts=6)
    add_cone("Roof", (0, 0, 1.48), 0.56, 0.12, 0.32, m_stone, verts=6)
    add_cone("SnowCap", (0, 0, 1.54), 0.52, 0.12, 0.22, m_snow, verts=6)
    add_sphere("Knob", (0, 0, 1.68), 0.08, m_stone, segs=6, rings=5)

    return export_glb("hotspring_lantern.glb")


def build_store_register():
    clear_scene()
    m_body = make_mat("RegBody", (0.14, 0.18, 0.26, 1), metallic=0.65, roughness=0.32)
    m_gold = make_mat("RegGold", (0.94, 0.76, 0.28, 1), metallic=0.88, roughness=0.22)
    m_screen = make_mat("RegScr", (0.22, 0.85, 0.62, 1), emission=(0.22, 0.85, 0.62, 1), emission_strength=1.8)

    add_box("Drawer", (0, 0, 0.08), (0.48, 0.42, 0.16), m_body)
    add_box("UpperBody", (0, 0.06, 0.26), (0.44, 0.28, 0.22), m_body)
    add_box("Keypad", (0, -0.10, 0.21), (0.38, 0.16, 0.08), m_gold, rot=(0.45, 0, 0))
    add_box("Display", (0, 0.06, 0.42), (0.28, 0.08, 0.14), m_screen)
    add_cyl("DisplayStem", (0, 0.06, 0.35), 0.03, 0.10, m_gold, verts=6)

    return export_glb("store_register.glb")


def build_haunted_arch():
    clear_scene()
    m_iron = make_mat("HauntIron", (0.08, 0.09, 0.12, 1), metallic=0.78, roughness=0.45)
    m_stone = make_mat("HauntStone", (0.22, 0.21, 0.26, 1), roughness=0.92)
    m_red = make_mat("HauntGlow", (0.95, 0.15, 0.18, 1), emission=(0.95, 0.15, 0.18, 1), emission_strength=2.6)

    # Twin Gothic stone gateposts + wrought-iron spiked arch + eerie crimson lanterns
    for sx in (-2.55, 2.55):
        add_box(f"Pillar_{sx}", (sx, 0, 2.2), (0.85, 0.85, 4.4), m_stone)
        add_cone(f"Cap_{sx}", (sx, 0, 4.75), 0.62, 0.08, 0.72, m_stone, verts=4)
        add_sphere(f"Lantern_{sx}", (sx, -0.52, 3.65), 0.18, m_red, segs=8, rings=6)
    add_torus("IronArch", (0, 0, 4.1), 2.55, 0.14, m_iron, maj_seg=16, min_seg=5, rot=(math.pi / 2, 0, 0))
    for i in range(9):
        a = (i / 8.0) * math.pi
        add_cone(f"Spike_{i}", (math.cos(a) * 2.65, 0, 4.1 + math.sin(a) * 2.65), 0.07, 0.01, 0.42, m_iron, verts=4)

    return export_glb("haunted_arch.glb")


def build_gift_hero():
    clear_scene()
    m_box = make_mat("GiftBox", (0.82, 0.10, 0.18, 1), roughness=0.38)
    m_rib = make_mat("GiftRibbon", (0.96, 0.78, 0.26, 1), metallic=0.82, roughness=0.22)

    # Unit 1m gift box (scaled by p.s in Three.js!)
    add_box("Base", (0, 0, 0.42), (1.0, 1.0, 0.84), m_box)
    add_box("Lid", (0, 0, 0.90), (1.08, 1.08, 0.18), m_box)
    add_box("RibX", (0, 0, 0.50), (1.10, 0.18, 1.01), m_rib)
    add_box("RibY", (0, 0, 0.50), (0.18, 1.10, 1.01), m_rib)
    add_torus("BowL", (-0.16, 0, 1.08), 0.16, 0.048, m_rib, maj_seg=10, min_seg=4, rot=(math.pi / 2, 0, 0.35))
    add_torus("BowR", (0.16, 0, 1.08), 0.16, 0.048, m_rib, maj_seg=10, min_seg=4, rot=(math.pi / 2, 0, -0.35))
    add_sphere("BowKnot", (0, 0, 1.04), 0.085, m_rib, segs=8, rings=5)

    return export_glb("gift_hero.glb")


if __name__ == "__main__":
    results = {
        # Wave 4
        "drop_carriage.glb": build_drop_carriage(),
        "pavilion_gazebo.glb": build_pavilion_gazebo(),
        "market_stall.glb": build_market_stall(),
        "target_booth.glb": build_target_booth(),
        "snow_snowman_npc.glb": build_snow_snowman_npc(),
        # Wave 5
        "campfire_pit.glb": build_campfire_pit(),
        "hotspring_lantern.glb": build_hotspring_lantern(),
        "store_register.glb": build_store_register(),
        "haunted_arch.glb": build_haunted_arch(),
        "gift_hero.glb": build_gift_hero(),
    }
    print("WAVE45_EXPORT_OK:", results, "TOTAL_KB:", round(sum(results.values()), 1))
