"""
Blender Wave 2 & Wave 3 Lightweight Hero Model Generator for 3D Christmas Snow Village
Exports 12 strictly web-optimized .glb files (< 60 KB each, PBR materials, zero bloat textures)
into /Users/k/Desktop/shengdan/models/
Note: Never calls read_factory_settings() so the live Blender MCP addon stays connected!
"""
import bpy
import bmesh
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


def add_cyl(name, loc, r, h, mat, verts=12, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(mat)
    return o


def add_cone(name, loc, r1, r2, h, mat, verts=12, rot=(0, 0, 0)):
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
# WAVE 2: AMUSEMENT RIDES & HERO LANDMARKS (6 MODELS)
# ============================================================

def build_pendulum_gondola():
    clear_scene()
    m_red = make_mat("PendRed", (0.78, 0.11, 0.15, 1), metallic=0.35, roughness=0.32)
    m_gold = make_mat("PendGold", (0.95, 0.76, 0.28, 1), metallic=0.88, roughness=0.22)
    m_dark = make_mat("PendDark", (0.12, 0.16, 0.24, 1), metallic=0.65, roughness=0.38)
    m_glow = make_mat("PendGlow", (1.0, 0.92, 0.55, 1), metallic=0.1, roughness=0.2, emission=(1.0, 0.85, 0.35, 1), emission_strength=2.2)

    # Main outer ring & structural floor deck (Blender Z-up -> exported Y-up!)
    add_torus("OuterRing", (0, 0, 0.0), 4.55, 0.38, m_red, maj_seg=14, min_seg=5)
    add_torus("GoldTrimTop", (0, 0, 0.28), 4.65, 0.10, m_gold, maj_seg=14, min_seg=5)
    add_torus("InnerRing", (0, 0, 0.0), 2.1, 0.24, m_gold, maj_seg=12, min_seg=5)
    add_cyl("CenterHub", (0, 0, 0.15), 1.45, 0.95, m_gold, verts=12)
    add_sphere("CenterDome", (0, 0, 0.72), 1.15, m_glow, segs=9, rings=6, scale=(1, 1, 0.55))

    # 6 radial heavy steel spokes
    for i in range(6):
        a = (i / 6.0) * math.pi * 2
        add_box(f"Spoke_{i}", (math.cos(a) * 2.3, math.sin(a) * 2.3, -0.05), (4.4, 0.32, 0.26), m_dark, rot=(0, 0, a))

    # 12 outward-facing sculpted seats with overhead shoulder harness bars
    for i in range(12):
        a = (i / 12.0) * math.pi * 2
        sx, sy = math.cos(a) * 4.35, math.sin(a) * 4.35
        # Seat cushion & backrest
        add_box(f"SeatBase_{i}", (sx, sy, 0.22), (0.68, 0.62, 0.18), m_dark, rot=(0, 0, a))
        add_box(f"SeatBack_{i}", (math.cos(a) * 4.02, math.sin(a) * 4.02, 0.78), (0.18, 0.58, 1.05), m_red, rot=(0, 0, a))
        # Overhead safety shoulder bar
        add_torus(f"Harness_{i}", (math.cos(a) * 4.32, math.sin(a) * 4.32, 0.92), 0.28, 0.045, m_gold, maj_seg=8, min_seg=4, rot=(math.pi / 2, 0, a))
        # Rim light bulb
        add_sphere(f"Bulb_{i}", (math.cos(a) * 4.92, math.sin(a) * 4.92, 0.05), 0.13, m_glow, segs=6, rings=5)

    return export_glb("pendulum_gondola.glb")


def build_ferris_cabin():
    clear_scene()
    m_gold = make_mat("CabGold", (0.94, 0.76, 0.30, 1), metallic=0.85, roughness=0.24)
    m_red = make_mat("CabRed", (0.72, 0.12, 0.16, 1), metallic=0.25, roughness=0.4)
    m_wood = make_mat("CabWood", (0.45, 0.25, 0.13, 1), metallic=0.05, roughness=0.6)
    m_glow = make_mat("CabGlow", (1.0, 0.92, 0.65, 1), emission=(1.0, 0.88, 0.5, 1), emission_strength=1.8)

    # Origin at top pivot (0,0,0), cabin hangs down to Z = -2.45 (which becomes Y = -2.45 in Y-up)
    add_cyl("HangerRod", (0, 0, -0.26), 0.07, 0.52, m_gold, verts=8)
    add_cone("RoofDome", (0, 0, -0.62), 1.18, 0.38, 0.42, m_red, verts=8)
    add_torus("RoofRim", (0, 0, -0.82), 1.14, 0.065, m_gold, maj_seg=16, min_seg=6)
    # Floor & lower waist wall
    add_cyl("Floor", (0, 0, -2.35), 1.08, 0.14, m_wood, verts=8)
    add_cyl("LowerWall", (0, 0, -2.02), 1.12, 0.58, m_red, verts=8)
    add_torus("WaistGold", (0, 0, -1.72), 1.14, 0.055, m_gold, maj_seg=16, min_seg=6)
    # 4 corner window mullions (leaving panoramic glass open)
    for i in range(4):
        a = (i / 4.0) * math.pi * 2 + math.pi / 4
        add_cyl(f"Mullion_{i}", (math.cos(a) * 1.02, math.sin(a) * 1.02, -1.28), 0.045, 0.96, m_gold, verts=6)
    # Twin facing plush benches inside
    add_box("BenchA", (0, -0.58, -1.96), (1.15, 0.42, 0.16), m_gold)
    add_box("BenchB", (0, 0.58, -1.96), (1.15, 0.42, 0.16), m_gold)
    # Interior warm ceiling lamp
    add_sphere("CabLamp", (0, 0, -0.92), 0.14, m_glow, segs=8, rings=6)

    return export_glb("ferris_cabin.glb")


def build_carousel_horse():
    clear_scene()
    m_ivory = make_mat("HorseIvory", (0.96, 0.93, 0.86, 1), metallic=0.08, roughness=0.35)
    m_gold = make_mat("HorseGold", (0.95, 0.76, 0.25, 1), metallic=0.88, roughness=0.22)
    m_saddle = make_mat("HorseSaddle", (0.76, 0.11, 0.18, 1), metallic=0.2, roughness=0.42)
    m_mane = make_mat("HorseMane", (0.85, 0.62, 0.22, 1), metallic=0.35, roughness=0.4)

    # Brass spiral pole
    add_cyl("Pole", (0, 0, 1.45), 0.045, 3.1, m_gold, verts=8)
    # Horse facing +Y in Blender -> exported facing -Z (rotate 180 or face -Y -> +Z in Three.js)
    # In Three.js glTF export with Y-up: Blender (x, y, z) -> Three.js (x, z, -y).
    # So to face +Z in Three.js, face -Y in Blender!
    add_sphere("Torso", (0, 0, 1.02), 0.34, m_ivory, segs=9, rings=6, scale=(0.82, 1.75, 0.92))
    add_cyl("Neck", (0, -0.48, 1.38), 0.14, 0.62, m_ivory, verts=10, rot=(0.45, 0, 0))
    add_sphere("Head", (0, -0.72, 1.66), 0.16, m_ivory, segs=10, rings=7, scale=(0.78, 1.35, 0.85), rot=(0.35, 0, 0))
    add_cone("EarL", (-0.08, -0.62, 1.82), 0.04, 0.01, 0.14, m_ivory, verts=6)
    add_cone("EarR", (0.08, -0.62, 1.82), 0.04, 0.01, 0.14, m_ivory, verts=6)
    # Sculpted mane & flowing tail
    add_box("Mane", (0, -0.36, 1.52), (0.08, 0.35, 0.48), m_mane, rot=(0.42, 0, 0))
    add_cone("Tail", (0, 0.68, 0.88), 0.11, 0.03, 0.56, m_mane, verts=8, rot=(-0.55, 0, 0))
    # Plush red & gold saddle
    add_box("Saddle", (0, 0.02, 1.24), (0.56, 0.52, 0.16), m_saddle)
    add_torus("SaddleTrim", (0, 0.02, 1.18), 0.28, 0.035, m_gold, maj_seg=12, min_seg=5)
    # 4 dynamic prancing legs
    add_cyl("LegFL", (-0.16, -0.45, 0.72), 0.06, 0.58, m_ivory, verts=8, rot=(-0.55, 0, 0))
    add_cyl("LegFR", (0.16, -0.38, 0.66), 0.06, 0.58, m_ivory, verts=8, rot=(-0.22, 0, 0))
    add_cyl("LegBL", (-0.16, 0.44, 0.64), 0.065, 0.62, m_ivory, verts=8, rot=(0.35, 0, 0))
    add_cyl("LegBR", (0.16, 0.48, 0.68), 0.065, 0.62, m_ivory, verts=8, rot=(0.52, 0, 0))

    return export_glb("carousel_horse.glb")


def build_coaster_car():
    clear_scene()
    m_red = make_mat("CoasterRed", (0.82, 0.10, 0.16, 1), metallic=0.45, roughness=0.25)
    m_gold = make_mat("CoasterGold", (0.96, 0.78, 0.26, 1), metallic=0.88, roughness=0.20)
    m_seat = make_mat("CoasterSeat", (0.12, 0.14, 0.20, 1), metallic=0.15, roughness=0.55)
    m_light = make_mat("CoasterLight", (1.0, 0.95, 0.75, 1), emission=(1.0, 0.92, 0.6, 1), emission_strength=2.5)

    # Facing -Y in Blender (+Z in Three.js)
    add_box("Chassis", (0, 0, 0.38), (1.36, 2.25, 0.48), m_red)
    add_sphere("AeroNose", (0, -1.12, 0.40), 0.66, m_red, segs=9, rings=6, scale=(1.02, 0.75, 0.42))
    # Side gold sleigh rails
    for sx in (-0.70, 0.70):
        add_box(f"Rail_{sx}", (sx, 0, 0.64), (0.08, 2.18, 0.09), m_gold)
        add_cyl(f"WheelF_{sx}", (sx * 0.92, -0.72, 0.12), 0.18, 0.14, m_seat, verts=10, rot=(0, math.pi / 2, 0))
        add_cyl(f"WheelB_{sx}", (sx * 0.92, 0.72, 0.12), 0.18, 0.14, m_seat, verts=10, rot=(0, math.pi / 2, 0))
    # Twin padded seats + safety lap bar + roll bar
    add_box("SeatBench", (0, 0.15, 0.56), (1.12, 0.72, 0.18), m_seat)
    add_box("SeatBack", (0, 0.62, 0.96), (1.14, 0.22, 0.72), m_seat)
    add_cyl("LapBar", (0, -0.25, 0.78), 0.04, 1.18, m_gold, verts=8, rot=(0, math.pi / 2, 0))
    add_torus("RollBar", (0, 0.74, 1.18), 0.56, 0.045, m_gold, maj_seg=14, min_seg=6, rot=(math.pi / 2, 0, 0))
    # Dual warm headlights
    add_sphere("HeadL", (-0.42, -1.52, 0.44), 0.11, m_light, segs=8, rings=6)
    add_sphere("HeadR", (0.42, -1.52, 0.44), 0.11, m_light, segs=8, rings=6)

    return export_glb("coaster_car.glb")


def build_bumper_car():
    clear_scene()
    m_rubber = make_mat("BumpRubber", (0.09, 0.10, 0.13, 1), metallic=0.05, roughness=0.88)
    m_body = make_mat("BumpBody", (0.14, 0.58, 0.88, 1), metallic=0.55, roughness=0.22)
    m_gold = make_mat("BumpGold", (0.95, 0.78, 0.28, 1), metallic=0.88, roughness=0.20)
    m_glass = make_mat("BumpGlass", (0.78, 0.93, 1.0, 1), metallic=0.1, roughness=0.08)
    m_light = make_mat("BumpLight", (1.0, 0.96, 0.78, 1), emission=(1.0, 0.92, 0.6, 1), emission_strength=2.2)

    # Heavy wrap-around rubber bumper ring
    add_torus("RubberBumper", (0, 0, 0.28), 0.86, 0.24, m_rubber, maj_seg=14, min_seg=5)
    # Retro rounded shell
    add_cyl("ShellBase", (0, 0, 0.46), 0.82, 0.36, m_body, verts=16)
    add_sphere("FrontHood", (0, -0.45, 0.62), 0.52, m_body, segs=9, rings=6, scale=(1.1, 0.9, 0.45))
    add_box("SeatBack", (0, 0.48, 0.86), (0.86, 0.20, 0.58), m_gold)
    # Windshield & steering wheel
    add_box("Windshield", (0, -0.35, 0.88), (0.82, 0.06, 0.32), m_glass, rot=(0.45, 0, 0))
    add_torus("SteeringWheel", (0, -0.18, 0.82), 0.16, 0.025, m_rubber, maj_seg=12, min_seg=5, rot=(0.55, 0, 0))
    # Rear electric power pole + glowing tip
    add_cyl("PowerPole", (0, 0.78, 1.65), 0.028, 2.35, m_gold, verts=6)
    add_sphere("PoleSpark", (0, 0.78, 2.84), 0.08, m_light, segs=8, rings=6)
    # Front headlights
    add_sphere("HL", (-0.36, -0.88, 0.58), 0.09, m_light, segs=8, rings=6)
    add_sphere("HR", (0.36, -0.88, 0.58), 0.09, m_light, segs=8, rings=6)

    return export_glb("bumper_car.glb")


def build_christmas_star():
    clear_scene()
    m_gold = make_mat("StarGold", (1.0, 0.86, 0.32, 1), metallic=0.92, roughness=0.14, emission=(1.0, 0.78, 0.18, 1), emission_strength=1.4)
    m_core = make_mat("StarCore", (1.0, 0.97, 0.82, 1), metallic=0.3, roughness=0.1, emission=(1.0, 0.94, 0.62, 1), emission_strength=2.8)

    # Sculpted 8-ray 3D faceted golden starburst
    for i in range(8):
        a = (i / 8.0) * math.pi * 2
        length = 0.72 if i % 2 == 0 else 0.48
        rad = 0.16 if i % 2 == 0 else 0.11
        add_cone(f"Ray_{i}", (math.cos(a) * length * 0.5, 0, math.sin(a) * length * 0.5),
                 rad, 0.01, length, m_gold, verts=4, rot=(0, math.pi / 2 - a, 0))
    # Front/back star points
    add_cone("RayF", (0, -0.22, 0), 0.18, 0.01, 0.44, m_gold, verts=4, rot=(math.pi / 2, 0, 0))
    add_cone("RayB", (0, 0.22, 0), 0.18, 0.01, 0.44, m_gold, verts=4, rot=(-math.pi / 2, 0, 0))
    add_sphere("StarCore", (0, 0, 0), 0.22, m_core, segs=10, rings=8)
    # Twin intersecting royal halo rings
    add_torus("HaloOuter", (0, 0, 0), 0.86, 0.032, m_gold, maj_seg=14, min_seg=5, rot=(math.pi / 2, 0, 0))
    add_torus("HaloInner", (0, 0, 0), 0.62, 0.022, m_gold, maj_seg=14, min_seg=5, rot=(math.pi / 2, 0.45, 0))

    return export_glb("christmas_star.glb")


# ============================================================
# WAVE 3: VILLAGE SHOPS, HEARTH & STREET PROPS (6 MODELS)
# ============================================================

def build_teapot_brazier():
    clear_scene()
    m_clay = make_mat("TeaClay", (0.58, 0.22, 0.10, 1), metallic=0.05, roughness=0.58)
    m_iron = make_mat("TeaIron", (0.16, 0.16, 0.18, 1), metallic=0.72, roughness=0.42)
    m_copper = make_mat("TeaCopper", (0.85, 0.52, 0.24, 1), metallic=0.85, roughness=0.25)
    m_ember = make_mat("TeaEmber", (1.0, 0.38, 0.06, 1), emission=(1.0, 0.35, 0.05, 1), emission_strength=2.6)
    m_orange = make_mat("TeaOrange", (0.96, 0.45, 0.08, 1), roughness=0.45)

    # Origin at table surface (0,0,0) -> sits cleanly on teaTbl at y = 0.80
    add_cone("BrazierBowl", (0, 0, 0.18), 0.42, 0.58, 0.36, m_clay, verts=16)
    add_torus("BrazierRim", (0, 0, 0.36), 0.57, 0.045, m_copper, maj_seg=14, min_seg=5)
    # Copper side ear handles
    add_torus("EarL", (-0.58, 0, 0.24), 0.09, 0.022, m_copper, maj_seg=8, min_seg=4, rot=(math.pi / 2, 0, 0))
    add_torus("EarR", (0.58, 0, 0.24), 0.09, 0.022, m_copper, maj_seg=8, min_seg=4, rot=(math.pi / 2, 0, 0))
    # Glowing coal bed & iron grill mesh
    add_cyl("CoalBed", (0, 0, 0.31), 0.48, 0.08, m_ember, verts=14)
    for g in range(-3, 4):
        add_box(f"Grate_{g}", (0, g * 0.13, 0.38), (0.96, 0.022, 0.022), m_iron)
    # Sculpted clay teapot on center of grate
    add_sphere("PotBody", (0, 0, 0.58), 0.26, m_clay, segs=10, rings=7, scale=(1.08, 1.08, 0.82))
    add_cyl("PotLid", (0, 0, 0.79), 0.15, 0.05, m_clay, verts=12)
    add_sphere("PotKnob", (0, 0, 0.84), 0.045, m_copper, segs=8, rings=6)
    add_cone("PotSpout", (0.28, 0, 0.62), 0.055, 0.028, 0.24, m_clay, verts=8, rot=(0, 1.05, 0))
    add_torus("PotHandle", (-0.25, 0, 0.60), 0.11, 0.024, m_clay, maj_seg=8, min_seg=4, rot=(math.pi / 2, 0, 0))
    # 5 roasted oranges around teapot
    for i in range(5):
        a = (i / 5.0) * math.pi * 2 + 0.3
        add_sphere(f"Orange_{i}", (math.cos(a) * 0.42, math.sin(a) * 0.42, 0.46), 0.085, m_orange, segs=8, rings=6)

    return export_glb("teapot_brazier.glb")


def build_bbq_grill():
    clear_scene()
    m_iron = make_mat("BbqIron", (0.11, 0.12, 0.14, 1), metallic=0.75, roughness=0.38)
    m_steel = make_mat("BbqSteel", (0.76, 0.80, 0.84, 1), metallic=0.88, roughness=0.22)
    m_wood = make_mat("BbqWood", (0.52, 0.30, 0.15, 1), roughness=0.72)
    m_ember = make_mat("BbqEmber", (1.0, 0.32, 0.04, 1), emission=(1.0, 0.32, 0.04, 1), emission_strength=2.5)

    # Cast-iron barrel firebox & vented smoke hood
    add_box("Firebox", (0, 0, 0.92), (2.4, 0.92, 0.44), m_iron)
    add_box("CoalGlow", (0, 0, 1.12), (2.22, 0.78, 0.06), m_ember)
    add_box("HoodBack", (0, 0.42, 1.38), (2.44, 0.12, 0.56), m_iron)
    add_box("HoodTop", (0, 0.18, 1.62), (2.44, 0.62, 0.10), m_iron, rot=(0.25, 0, 0))
    add_cyl("Chimney", (0.92, 0.32, 2.02), 0.11, 0.85, m_steel, verts=10)
    add_cone("ChimneyCap", (0.92, 0.32, 2.48), 0.19, 0.04, 0.14, m_iron, verts=10)
    # Stainless steel side prep trays & handle
    add_box("TrayL", (-1.52, 0, 0.98), (0.62, 0.82, 0.06), m_wood)
    add_box("TrayR", (1.52, 0, 0.98), (0.62, 0.82, 0.06), m_wood)
    add_cyl("FrontBar", (0, -0.54, 1.05), 0.028, 2.1, m_steel, verts=8, rot=(0, math.pi / 2, 0))
    # 4 legs + lower storage shelf
    for lx in (-1.08, 1.08):
        for ly in (-0.38, 0.38):
            add_cyl(f"Leg_{lx}_{ly}", (lx, ly, 0.42), 0.045, 0.84, m_iron, verts=8)
    add_box("LowerShelf", (0, 0, 0.28), (2.22, 0.78, 0.05), m_wood)

    return export_glb("bbq_grill.glb")


def build_vending_shell():
    clear_scene()
    m_red = make_mat("VendRed", (0.78, 0.11, 0.16, 1), metallic=0.35, roughness=0.30)
    m_bezel = make_mat("VendBezel", (0.12, 0.15, 0.22, 1), metallic=0.75, roughness=0.28)
    m_gold = make_mat("VendGold", (0.95, 0.78, 0.28, 1), metallic=0.88, roughness=0.22)
    m_snow = make_mat("VendSnow", (0.93, 0.96, 1.0, 1), roughness=0.82)

    # Hollow recessed shell matching vending machine dimensions (leaves display window open!)
    add_box("CabBack", (0, 0.23, 1.24), (1.50, 0.56, 2.48), m_red)
    add_box("CabBottom", (0, -0.28, 0.33), (1.50, 0.46, 0.66), m_red)
    add_box("CabTop", (0, -0.28, 2.29), (1.50, 0.46, 0.38), m_red)
    add_box("CabLeft", (-0.68, -0.28, 1.39), (0.14, 0.46, 1.46), m_red)
    add_box("CabRight", (0.53, -0.28, 1.39), (0.44, 0.46, 1.46), m_red)
    # Sculpted rounded vertical corner trims + festive gold crown
    for cx in (-0.74, 0.74):
        add_cyl(f"CornerF_{cx}", (cx, -0.50, 1.24), 0.055, 2.48, m_gold, verts=8)
    add_box("SnowRoof", (0, 0, 2.53), (1.58, 1.12, 0.12), m_snow)
    # Hollow 4-bar metallic bezel frame
    add_box("BzTop", (-0.15, -0.505, 2.11), (1.02, 0.05, 0.05), m_bezel)
    add_box("BzBot", (-0.15, -0.505, 0.65), (1.02, 0.05, 0.05), m_bezel)
    add_box("BzL", (-0.64, -0.505, 1.38), (0.05, 0.05, 1.46), m_bezel)
    add_box("BzR", (0.34, -0.505, 1.38), (0.05, 0.05, 1.46), m_bezel)

    return export_glb("vending_shell.glb")


def build_milktea_kiosk_cup():
    clear_scene()
    m_cup = make_mat("CupTea", (0.86, 0.64, 0.42, 1), metallic=0.05, roughness=0.35)
    m_cream = make_mat("CupCream", (1.0, 0.97, 0.92, 1), roughness=0.45)
    m_lid = make_mat("CupLid", (0.96, 0.78, 0.85, 1), metallic=0.1, roughness=0.22)
    m_straw = make_mat("CupStraw", (0.88, 0.14, 0.28, 1), roughness=0.32)
    m_boba = make_mat("CupBoba", (0.12, 0.06, 0.04, 1), roughness=0.25)

    # Giant rooftop signature boba cup sculpture (~1.8m tall)
    add_cone("CupBody", (0, 0, 0.65), 0.38, 0.54, 1.30, m_cup, verts=16)
    add_torus("CupRim", (0, 0, 1.30), 0.55, 0.045, m_lid, maj_seg=12, min_seg=5)
    add_sphere("WhippedCream", (0, 0, 1.42), 0.46, m_cream, segs=9, rings=6, scale=(1, 1, 0.62))
    add_cyl("GiantStraw", (0.14, 0, 1.65), 0.065, 1.15, m_straw, verts=10, rot=(0, 0.22, 0))
    # Decorative boba pearls ringing the base
    for i in range(8):
        a = (i / 8.0) * math.pi * 2
        add_sphere(f"Boba_{i}", (math.cos(a) * 0.36, math.sin(a) * 0.36, 0.16), 0.085, m_boba, segs=8, rings=6)

    return export_glb("milktea_kiosk_cup.glb")


def build_cabin_fireplace():
    clear_scene()
    m_stone = make_mat("FpStone", (0.48, 0.22, 0.14, 1), roughness=0.88)
    m_wood = make_mat("FpWood", (0.28, 0.15, 0.07, 1), roughness=0.72)
    m_iron = make_mat("FpIron", (0.10, 0.11, 0.13, 1), metallic=0.75, roughness=0.45)
    m_log = make_mat("FpLog", (0.36, 0.20, 0.09, 1), roughness=0.92)

    # Hearth base, side stone pillars, lintel & chimney breast
    add_box("HearthSlab", (0, -0.08, 0.10), (3.15, 1.25, 0.20), m_stone)
    add_box("PillarL", (-1.12, 0, 1.10), (0.68, 1.02, 1.92), m_stone)
    add_box("PillarR", (1.12, 0, 1.10), (0.68, 1.02, 1.92), m_stone)
    add_box("BackWall", (0, 0.32, 1.10), (1.65, 0.36, 1.92), m_stone)
    add_box("Lintel", (0, 0, 1.82), (2.92, 1.06, 0.48), m_stone)
    add_box("MantelShelf", (0, -0.06, 2.15), (3.25, 1.20, 0.18), m_wood)
    add_box("ChimneyStack", (0, 0.02, 4.95), (1.48, 1.02, 5.65), m_stone)
    # Wrought-iron fire grate + stacked logs
    for gx in (-0.52, -0.26, 0, 0.26, 0.52):
        add_box(f"GrateBar_{gx}", (gx, -0.32, 0.36), (0.04, 0.04, 0.34), m_iron)
    add_cyl("Log1", (0, -0.05, 0.34), 0.11, 0.95, m_log, verts=8, rot=(0, math.pi / 2, 0.15))
    add_cyl("Log2", (0, -0.08, 0.48), 0.095, 0.88, m_log, verts=8, rot=(0, math.pi / 2, -0.22))

    return export_glb("cabin_fireplace.glb")


def build_lantern_post():
    clear_scene()
    m_iron = make_mat("LampIron", (0.11, 0.14, 0.20, 1), metallic=0.78, roughness=0.34)
    m_gold = make_mat("LampGold", (0.94, 0.78, 0.30, 1), metallic=0.88, roughness=0.22)
    m_glow = make_mat("LampGlow", (1.0, 0.94, 0.70, 1), emission=(1.0, 0.88, 0.48, 1), emission_strength=2.6)
    m_snow = make_mat("LampSnow", (0.93, 0.96, 1.0, 1), roughness=0.82)

    # Victorian snow streetlamp (3.9m tall, origin at ground)
    add_cone("BasePedestal", (0, 0, 0.28), 0.22, 0.12, 0.56, m_iron, verts=8)
    add_cyl("MainPole", (0, 0, 1.85), 0.068, 3.30, m_iron, verts=8)
    add_torus("CollarMid", (0, 0, 1.25), 0.10, 0.025, m_gold, maj_seg=12, min_seg=5)
    add_torus("CollarTop", (0, 0, 3.42), 0.12, 0.028, m_gold, maj_seg=12, min_seg=5)
    # Hexagonal glowing lantern head + cap + snow top
    add_cone("LanternGlass", (0, 0, 3.72), 0.15, 0.25, 0.46, m_glow, verts=6)
    add_cone("LanternRoof", (0, 0, 4.08), 0.34, 0.05, 0.28, m_iron, verts=6)
    add_cone("LanternSnow", (0, 0, 4.14), 0.31, 0.06, 0.20, m_snow, verts=6)
    add_sphere("Finial", (0, 0, 4.28), 0.055, m_gold, segs=8, rings=6)

    return export_glb("lantern_post.glb")


if __name__ == "__main__":
    results = {
        # Wave 2
        "pendulum_gondola.glb": build_pendulum_gondola(),
        "ferris_cabin.glb": build_ferris_cabin(),
        "carousel_horse.glb": build_carousel_horse(),
        "coaster_car.glb": build_coaster_car(),
        "bumper_car.glb": build_bumper_car(),
        "christmas_star.glb": build_christmas_star(),
        # Wave 3
        "teapot_brazier.glb": build_teapot_brazier(),
        "bbq_grill.glb": build_bbq_grill(),
        "vending_shell.glb": build_vending_shell(),
        "milktea_kiosk_cup.glb": build_milktea_kiosk_cup(),
        "cabin_fireplace.glb": build_cabin_fireplace(),
        "lantern_post.glb": build_lantern_post(),
    }
    total_kb = round(sum(results.values()), 1)
    print("WAVE23_EXPORT_OK:", results, "TOTAL_KB:", total_kb)
