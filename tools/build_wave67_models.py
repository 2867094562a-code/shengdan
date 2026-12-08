"""
Blender Wave 6 & Wave 7 Grand Finale Lightweight Hero Model Generator
Upgrades pirate_hull.glb (with 5 rows of contoured bench seats + brass lap bars!)
and exports 8 final web-optimized .glb models into /Users/k/Desktop/shengdan/models/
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
# WAVE 6: PIRATE SHIP WITH SEATS + HERO CHRISTMAS TREES + STOOL
# ============================================================

def build_pirate_hull_with_seats():
    """Upgraded Pirate Ship Hull with 5 full rows of contoured crimson/gold seats + brass lap bars!"""
    clear_scene()
    m_wood = make_mat("ShipWood", (0.48, 0.12, 0.10, 1), roughness=0.55)
    m_deck = make_mat("ShipDeck", (0.34, 0.18, 0.09, 1), roughness=0.72)
    m_gold = make_mat("ShipGold", (0.95, 0.78, 0.26, 1), metallic=0.88, roughness=0.22)
    m_seat = make_mat("ShipSeat", (0.78, 0.10, 0.16, 1), roughness=0.52)
    m_dark = make_mat("ShipDark", (0.14, 0.12, 0.16, 1), metallic=0.4, roughness=0.45)
    m_glow = make_mat("ShipGlow", (1.0, 0.92, 0.62, 1), emission=(1.0, 0.88, 0.45, 1), emission_strength=2.4)

    # Sculpted curved hull shell (open top so passenger seating rows are fully visible!)
    # Bottom keel + floor deck
    add_box("HullKeel", (0, 0, 0.42), (7.6, 2.35, 0.75), m_wood)
    add_box("DeckFloor", (0, 0, 0.84), (7.8, 2.55, 0.12), m_deck)
    # Left & right curved side gunwale walls
    for sy in (-1.34, 1.34):
        add_box(f"SideWall_{sy}", (0, sy, 1.48), (8.2, 0.22, 1.32), m_wood)
        add_box(f"GoldRail_{sy}", (0, sy, 2.18), (8.6, 0.28, 0.14), m_gold)
        # Decorative golden shields along outer hull
        for sx in (-2.8, -1.4, 0, 1.4, 2.8):
            add_cyl(f"Shield_{sy}_{sx}", (sx, sy * 1.10, 1.48), 0.28, 0.08, m_gold, verts=8, rot=(math.pi / 2, 0, 0))
    # Sweeping upturned bow (+X) and stern (-X) prows
    for side in (-1, 1):
        add_box(f"ProwLower_{side}", (side * 4.55, 0, 1.55), (1.85, 2.55, 1.55), m_wood, rot=(0, -side * 0.48, 0))
        add_box(f"ProwUpper_{side}", (side * 5.45, 0, 2.65), (1.45, 2.15, 1.35), m_wood, rot=(0, -side * 0.72, 0))
        add_box(f"ProwTrim_{side}", (side * 5.95, 0, 3.35), (0.35, 2.25, 0.22), m_gold)
        # Glowing bow/stern lanterns
        add_sphere(f"Lantern_{side}", (side * 6.05, 0, 3.72), 0.22, m_glow, segs=8, rings=6)
    # Golden reindeer figurehead on +X bow
    add_sphere("FigHead", (6.25, 0, 3.05), 0.34, m_gold, segs=8, rings=6, scale=(1.3, 0.8, 0.9))
    add_cone("AntlerL", (6.32, -0.22, 3.55), 0.06, 0.01, 0.65, m_gold, verts=5, rot=(-0.35, 0.2, 0))
    add_cone("AntlerR", (6.32, 0.22, 3.55), 0.06, 0.01, 0.65, m_gold, verts=5, rot=(0.35, 0.2, 0))

    # 5 FULL ROWS OF PASSENGER BENCH SEATS + BACKRESTS + BRASS SAFETY LAP BARS!
    # Row X positions: -3.4, -1.7, 0.0, +1.7, +3.4 (matches rider seat at x=+3.4, y=1.38!)
    seat_rows = [
        (-3.4, 1.18, 1),   # stern row facing +X (inward)
        (-1.7, 1.06, 1),   # mid-stern row facing +X
        (0.0,  1.00, 1),   # center row
        (1.7,  1.06, -1),  # mid-bow row facing -X
        (3.4,  1.18, -1),  # bow row facing -X (where player sits at x=3.4!)
    ]
    for idx, (rx, rz, face_dir) in enumerate(seat_rows):
        # Raised stepped platform under outer rows
        if rz > 1.02:
            add_box(f"Step_{idx}", (rx, 0, rz - 0.18), (1.35, 2.38, 0.22), m_deck)
        # Plush crimson seat bench cushion
        add_box(f"BenchSeat_{idx}", (rx, 0, rz + 0.14), (0.68, 2.28, 0.18), m_seat)
        # Tall contoured backrest (behind the seat away from center)
        add_box(f"BenchBack_{idx}", (rx - face_dir * 0.34, 0, rz + 0.64), (0.16, 2.28, 0.92), m_dark)
        add_box(f"BackPad_{idx}", (rx - face_dir * 0.25, 0, rz + 0.64), (0.08, 2.16, 0.78), m_seat)
        # Gleaming brass safety lap bar in front of knees + twin side stanchions
        bar_x = rx + face_dir * 0.38
        add_cyl(f"LapBar_{idx}", (bar_x, 0, rz + 0.54), 0.042, 2.24, m_gold, verts=8, rot=(math.pi / 2, 0, 0))
        for sy in (-1.05, 1.05):
            add_cyl(f"Stanchion_{idx}_{sy}", (bar_x, sy, rz + 0.28), 0.036, 0.56, m_gold, verts=6)

    return export_glb("pirate_hull.glb")


def build_christmas_tree_hero():
    """Lush 8-tier scalloped snow-draped hero Christmas tree body + bark trunk + velvet skirt."""
    clear_scene()
    m_pine_dark = make_mat("HeroPineDark", (0.04, 0.24, 0.14, 1), roughness=0.82)
    m_pine_mid = make_mat("HeroPineMid", (0.07, 0.32, 0.18, 1), roughness=0.78)
    m_snow = make_mat("HeroSnow", (0.92, 0.96, 1.0, 1), roughness=0.76)
    m_trunk = make_mat("HeroTrunk", (0.28, 0.16, 0.08, 1), roughness=0.92)
    m_velvet = make_mat("HeroVelvet", (0.62, 0.06, 0.09, 1), roughness=0.85)
    m_gold = make_mat("HeroGold", (0.95, 0.78, 0.26, 1), metallic=0.88, roughness=0.22)

    # Plush velvet tree skirt + gold embroidery border
    add_cyl("VelvetSkirt", (0, 0, 0.05), 3.30, 0.10, m_velvet, verts=20)
    add_torus("SkirtTrim", (0, 0, 0.09), 3.30, 0.075, m_gold, maj_seg=20, min_seg=5)
    # Tapered carved trunk with flared root collar
    add_cone("Trunk", (0, 0, 1.15), 0.64, 0.34, 2.30, m_trunk, verts=10)
    # 8 overlapping lush scalloped pine tiers (from z=1.9m up to z=9.3m!)
    tiers = [
        (2.10, 3.25, 1.45, 1.85),
        (3.15, 2.90, 1.25, 1.75),
        (4.15, 2.55, 1.05, 1.65),
        (5.10, 2.18, 0.88, 1.55),
        (6.00, 1.80, 0.72, 1.45),
        (6.85, 1.42, 0.56, 1.35),
        (7.65, 1.04, 0.38, 1.25),
        (8.48, 0.66, 0.05, 1.45),
    ]
    for i, (tz, r1, r2, h) in enumerate(tiers):
        mat = m_pine_dark if i % 2 == 0 else m_pine_mid
        add_cone(f"Tier_{i}", (0, 0, tz), r1, r2, h, mat, verts=12, rot=(0, 0, i * 0.26))
        # Soft snow drape ring crowning the bough rim
        add_cone(f"SnowTier_{i}", (0, 0, tz + h * 0.16), r1 * 0.96, r2 * 0.94, h * 0.44, m_snow, verts=12, rot=(0, 0, i * 0.26 + 0.12))

    return export_glb("christmas_tree_hero.glb")


def build_pine_tree_decor():
    """Reusable sculpted decorated secondary Christmas tree (shared across 12 village trees!)."""
    clear_scene()
    m_pine = make_mat("SecPine", (0.06, 0.29, 0.17, 1), roughness=0.82)
    m_snow = make_mat("SecSnow", (0.93, 0.96, 1.0, 1), roughness=0.78)
    m_trunk = make_mat("SecTrunk", (0.28, 0.16, 0.09, 1), roughness=0.92)
    m_gold = make_mat("SecGold", (0.96, 0.80, 0.28, 1), metallic=0.88, roughness=0.22, emission=(1.0, 0.82, 0.25, 1), emission_strength=1.2)
    m_red = make_mat("SecRed", (0.85, 0.10, 0.15, 1), metallic=0.65, roughness=0.22)

    add_cone("Trunk", (0, 0, 0.55), 0.30, 0.18, 1.10, m_trunk, verts=8)
    for i in range(5):
        tz = 1.45 + i * 0.88
        r1 = 1.62 - i * 0.29
        r2 = max(0.03, r1 * 0.32 if i < 4 else 0.02)
        h = 1.55 - i * 0.12
        add_cone(f"Tier_{i}", (0, 0, tz), r1, r2, h, m_pine, verts=10, rot=(0, 0, i * 0.3))
        add_cone(f"Snow_{i}", (0, 0, tz + h * 0.18), r1 * 0.92, r2 * 0.92, h * 0.42, m_snow, verts=10, rot=(0, 0, i * 0.3 + 0.15))
        # Festive hanging ornaments around each tier
        if i < 4:
            for k in range(4):
                a = (k / 4.0) * math.pi * 2 + i * 0.7
                add_sphere(f"Orb_{i}_{k}", (math.cos(a) * (r1 - 0.08), math.sin(a) * (r1 - 0.08), tz - h * 0.38),
                           0.11, m_red if (i + k) % 2 == 0 else m_gold, segs=6, rings=5)
    # Top star
    add_sphere("TopStar", (0, 0, 5.65), 0.22, m_gold, segs=6, rings=5)

    return export_glb("pine_tree_decor.glb")


def build_wooden_stool():
    """Reusable carved wooden stool with plush red cushion (shared across 11 village stools!)."""
    clear_scene()
    m_wood = make_mat("StWood", (0.46, 0.27, 0.13, 1), roughness=0.78)
    m_cush = make_mat("StCush", (0.74, 0.10, 0.14, 1), roughness=0.72)
    m_gold = make_mat("StGold", (0.94, 0.76, 0.28, 1), metallic=0.85, roughness=0.25)

    add_cyl("SeatWood", (0, 0, 0.50), 0.35, 0.08, m_wood, verts=12)
    add_cyl("Cushion", (0, 0, 0.57), 0.32, 0.07, m_cush, verts=12)
    add_torus("Trim", (0, 0, 0.54), 0.33, 0.022, m_gold, maj_seg=12, min_seg=4)
    add_torus("FootRing", (0, 0, 0.20), 0.22, 0.022, m_wood, maj_seg=12, min_seg=4)
    for k in range(4):
        a = (k / 4.0) * math.pi * 2 + math.pi / 4
        add_cyl(f"Leg_{k}", (math.cos(a) * 0.21, math.sin(a) * 0.21, 0.25), 0.036, 0.52, m_wood, verts=7,
                rot=(math.sin(a) * 0.14, -math.cos(a) * 0.14, 0))

    return export_glb("wooden_stool.glb")


# ============================================================
# WAVE 7: VILLAGE LANDMARK & PROP FINALE (5 MODELS)
# ============================================================

def build_noticeboard_frame():
    """Carved wooden village noticeboard frame + pitched snow roof + warm hanging lanterns."""
    clear_scene()
    m_wood = make_mat("NbWood", (0.36, 0.20, 0.10, 1), roughness=0.82)
    m_gold = make_mat("NbGold", (0.94, 0.76, 0.28, 1), metallic=0.85, roughness=0.25)
    m_snow = make_mat("NbSnow", (0.93, 0.96, 1.0, 1), roughness=0.82)
    m_glow = make_mat("NbGlow", (1.0, 0.92, 0.62, 1), emission=(1.0, 0.88, 0.45, 1), emission_strength=2.2)

    for px in (-1.92, 1.92):
        add_cyl(f"Post_{px}", (px, 0, 1.55), 0.13, 3.10, m_wood, verts=8)
        add_box(f"Foot_{px}", (px, 0, 0.12), (0.38, 0.38, 0.24), m_wood)
        add_sphere(f"Lamp_{px}", (px * 0.78, -0.45, 2.95), 0.13, m_glow, segs=7, rings=5)
    add_box("TopBeam", (0, 0, 3.12), (4.25, 0.26, 0.24), m_wood)
    add_box("BotBeam", (0, 0, 0.88), (3.85, 0.22, 0.16), m_wood)
    add_box("RoofL", (0, -0.35, 3.42), (4.55, 0.92, 0.14), m_wood, rot=(0.35, 0, 0))
    add_box("RoofR", (0, 0.35, 3.42), (4.55, 0.92, 0.14), m_wood, rot=(-0.35, 0, 0))
    add_box("SnowL", (0, -0.35, 3.52), (4.62, 0.95, 0.08), m_snow, rot=(0.35, 0, 0))
    add_box("SnowR", (0, 0.35, 3.52), (4.62, 0.95, 0.08), m_snow, rot=(-0.35, 0, 0))
    add_torus("Crest", (0, -0.18, 3.12), 0.20, 0.04, m_gold, maj_seg=10, min_seg=4, rot=(math.pi / 2, 0, 0))

    return export_glb("noticeboard_frame.glb")


def build_pool_table_frame():
    """Carved mahogany American pool table cabinet, turned legs & brass corner castings (keeps green felt & physics intact!)."""
    clear_scene()
    m_wood = make_mat("PtWood", (0.38, 0.18, 0.09, 1), roughness=0.42)
    m_gold = make_mat("PtGold", (0.94, 0.76, 0.28, 1), metallic=0.88, roughness=0.20)
    m_dark = make_mat("PtDark", (0.08, 0.09, 0.11, 1), roughness=0.65)

    # Outer carved mahogany rails around 4.2m x 2.1m felt (y = PT_H = 1.02)
    add_box("ApronN", (0, -1.16, 0.88), (4.54, 0.20, 0.36), m_wood)
    add_box("ApronS", (0, 1.16, 0.88), (4.54, 0.20, 0.36), m_wood)
    add_box("ApronW", (-2.22, 0, 0.88), (0.20, 2.38, 0.36), m_wood)
    add_box("ApronE", (2.22, 0, 0.88), (0.20, 2.38, 0.36), m_wood)
    # 6 heavy turned ball-and-claw mahogany legs with brass collars
    for lx in (-1.92, 0, 1.92):
        for ly in (-0.98, 0.98):
            add_cyl(f"Leg_{lx}_{ly}", (lx, ly, 0.38), 0.14, 0.76, m_wood, verts=10)
            add_torus(f"Collar_{lx}_{ly}", (lx, ly, 0.66), 0.15, 0.03, m_gold, maj_seg=10, min_seg=4)
            add_sphere(f"Foot_{lx}_{ly}", (lx, ly, 0.09), 0.16, m_gold, segs=8, rings=5)
    # 4 ornate brass corner pocket castings
    for cx in (-2.22, 2.22):
        for cy in (-1.16, 1.16):
            add_cyl(f"Corner_{cx}_{cy}", (cx, cy, 1.04), 0.20, 0.12, m_gold, verts=10)
            add_cyl(f"Pocket_{cx}_{cy}", (cx * 0.94, cy * 0.88, 0.96), 0.13, 0.18, m_dark, verts=8)

    return export_glb("pool_table_frame.glb")


def build_candy_cane_hero():
    """Reusable sculpted giant plaza candy cane with red-white stripes & golden festive bow."""
    clear_scene()
    m_white = make_mat("CcWhite", (0.98, 0.97, 0.95, 1), roughness=0.25)
    m_red = make_mat("CcRed", (0.86, 0.08, 0.16, 1), roughness=0.25)
    m_gold = make_mat("CcGold", (0.96, 0.78, 0.26, 1), metallic=0.88, roughness=0.20)

    # Origin at center (matches buildCandyCane(2.15) at y + 1.05!)
    add_cyl("Stem", (0, 0, -0.32), 0.12, 1.35, m_white, verts=10)
    # Alternating red candy stripe rings along stem
    for i in range(6):
        add_torus(f"Stripe_{i}", (0, 0, -0.85 + i * 0.22), 0.125, 0.025, m_red, maj_seg=10, min_seg=4, rot=(0.25, 0, 0))
    # Curved hook arch
    for k in range(7):
        a = (k / 6.0) * math.pi
        hx = -0.30 + math.cos(a) * 0.30
        hz = 0.34 + math.sin(a) * 0.30
        add_sphere(f"Hook_{k}", (hx, 0, hz), 0.125, m_red if k % 2 == 0 else m_white, segs=8, rings=6)
    # Festive gold bow tied around neck
    add_torus("BowL", (-0.12, -0.12, 0.12), 0.12, 0.035, m_gold, maj_seg=10, min_seg=4, rot=(math.pi / 2, 0, 0.4))
    add_torus("BowR", (0.12, -0.12, 0.12), 0.12, 0.035, m_gold, maj_seg=10, min_seg=4, rot=(math.pi / 2, 0, -0.4))

    return export_glb("candy_cane_hero.glb")


def build_gingerbread_statue():
    """Sculpted plaza welcome gingerbread statue with icing trim, Santa hat & gumdrops."""
    clear_scene()
    m_cookie = make_mat("GbCookie", (0.68, 0.36, 0.14, 1), roughness=0.72)
    m_icing = make_mat("GbIcing", (0.98, 0.96, 0.92, 1), roughness=0.35)
    m_red = make_mat("GbRed", (0.86, 0.10, 0.16, 1), roughness=0.32)
    m_green = make_mat("GbGreen", (0.10, 0.62, 0.28, 1), roughness=0.32)

    add_sphere("Head", (0, 0, 0.85), 0.44, m_cookie, segs=10, rings=7, scale=(1.0, 0.55, 1.0))
    add_sphere("Torso", (0, 0, 0.10), 0.52, m_cookie, segs=10, rings=7, scale=(0.95, 0.55, 1.15))
    for sx in (-1, 1):
        add_cyl(f"Arm_{sx}", (sx * 0.56, 0, 0.32), 0.14, 0.64, m_cookie, verts=8, rot=(0, sx * 1.15, 0))
        add_cyl(f"Leg_{sx}", (sx * 0.24, 0, -0.58), 0.16, 0.66, m_cookie, verts=8, rot=(0, -sx * 0.18, 0))
        add_sphere(f"Eye_{sx}", (sx * 0.14, -0.22, 0.92), 0.055, m_icing, segs=6, rings=5)
    # Festive Santa hat + bowtie + gumdrop buttons
    add_torus("HatFur", (0, 0, 1.24), 0.36, 0.09, m_icing, maj_seg=12, min_seg=5)
    add_cone("HatCone", (0.06, 0, 1.56), 0.34, 0.04, 0.64, m_red, verts=10, rot=(0, 0.22, 0))
    add_sphere("HatPom", (0.14, 0, 1.88), 0.11, m_icing, segs=7, rings=5)
    add_box("Bowtie", (0, -0.26, 0.48), (0.34, 0.09, 0.14), m_red)
    add_sphere("Btn1", (0, -0.28, 0.22), 0.085, m_red, segs=6, rings=5)
    add_sphere("Btn2", (0, -0.28, -0.04), 0.085, m_green, segs=6, rings=5)

    return export_glb("gingerbread_statue.glb")


def build_greenhouse_frame():
    """Victorian arched timber & iron greenhouse frame + ridge cresting (leaves glass & 24 farm plots open!)."""
    clear_scene()
    m_wood = make_mat("GhWood", (0.92, 0.94, 0.96, 1), roughness=0.45)
    m_iron = make_mat("GhIron", (0.14, 0.36, 0.26, 1), metallic=0.65, roughness=0.35)
    m_gold = make_mat("GhGold", (0.94, 0.78, 0.28, 1), metallic=0.88, roughness=0.22)

    # 14m x 10m Victorian greenhouse structural arches & ridge beam
    for gx in (-6.8, -3.4, 0.0, 3.4, 6.8):
        for gy in (-4.8, 4.8):
            add_cyl(f"Col_{gx}_{gy}", (gx, gy, 1.65), 0.11, 3.30, m_iron, verts=6)
        # Pitched roof rafters
        add_box(f"RafterN_{gx}", (gx, -2.4, 4.05), (0.14, 5.2, 0.16), m_wood, rot=(0.30, 0, 0))
        add_box(f"RafterS_{gx}", (gx, 2.4, 4.05), (0.14, 5.2, 0.16), m_wood, rot=(-0.30, 0, 0))
    # Ridge beam & decorative gold finials
    add_box("RidgeBeam", (0, 0, 4.82), (14.0, 0.22, 0.24), m_iron)
    for fx in (-6.8, 0, 6.8):
        add_sphere(f"Finial_{fx}", (fx, 0, 5.14), 0.18, m_gold, segs=7, rings=5)

    return export_glb("greenhouse_frame.glb")


if __name__ == "__main__":
    results = {
        # Wave 6
        "pirate_hull.glb": build_pirate_hull_with_seats(),
        "christmas_tree_hero.glb": build_christmas_tree_hero(),
        "pine_tree_decor.glb": build_pine_tree_decor(),
        "wooden_stool.glb": build_wooden_stool(),
        # Wave 7
        "noticeboard_frame.glb": build_noticeboard_frame(),
        "pool_table_frame.glb": build_pool_table_frame(),
        "candy_cane_hero.glb": build_candy_cane_hero(),
        "gingerbread_statue.glb": build_gingerbread_statue(),
        "greenhouse_frame.glb": build_greenhouse_frame(),
    }
    print("WAVE67_EXPORT_OK:", results, "TOTAL_KB:", round(sum(results.values()), 1))
