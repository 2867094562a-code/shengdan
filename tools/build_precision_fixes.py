"""
Precision Blender Model Overhaul:
1. pool_table_frame.glb  — Exact millimeter match to PT_W=4.20, PT_D=2.10, PT_H=1.24 (flush with felt, 0 Z-fighting, pearl aim diamonds, brass pockets, 4 fluted mahogany legs grounded on deck y=0.20)
2. pirate_hull.glb       — Exact match to pirateShipHull (3.50m outer beam reaching suspension arms at z=±1.80, open interior with 5 perfectly aligned stepped crimson bench rows + backrests + brass safety lap bars)
3. pavilion_gazebo.glb   — Exact match to 6-column gazebo layout (entrance bay 5->0 wide open facing plaza steps, 5 carved railing bays, snow-laden octagonal pagoda roof)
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


def build_precision_pool_table():
    """
    Luxury Tournament Mahogany Pool Table — EXACT match to Three.js constants:
      PT_W = 4.20 (X: -2.10 .. +2.10)
      PT_D = 2.10 (Three.js Z / Blender Y: -1.05 .. +1.05)
      PT_H = 1.24 (Three.js Y / Blender Z: felt top at 1.24, deck top at 0.24)
    """
    clear_scene()
    m_mahog = make_mat("PtMahogany", (0.32, 0.13, 0.06, 1), metallic=0.10, roughness=0.28)
    m_trim = make_mat("PtDarkTrim", (0.18, 0.07, 0.03, 1), metallic=0.12, roughness=0.35)
    m_felt = make_mat("PtCushionFelt", (0.05, 0.44, 0.25, 1), metallic=0.02, roughness=0.88)
    m_brass = make_mat("PtBrass", (0.94, 0.76, 0.26, 1), metallic=0.90, roughness=0.18)
    m_pearl = make_mat("PtPearl", (0.98, 0.96, 0.90, 1), metallic=0.15, roughness=0.18)
    m_leather = make_mat("PtLeather", (0.07, 0.06, 0.07, 1), roughness=0.72)

    PT_W, PT_D, PT_H = 4.20, 2.10, 1.24

    # 1. Under-bed slate cabinet box (strictly below felt: z = 0.88 .. 1.20 -> zero Z-fighting with ptFelt at 1.23!)
    add_box("UnderBed", (0, 0, 1.04), (PT_W + 0.44, PT_D + 0.44, 0.32), m_mahog)
    add_box("LowerMolding", (0, 0, 0.87), (PT_W + 0.50, PT_D + 0.50, 0.06), m_trim)
    # Recessed brass decorative side accent strips
    for sy in (-(PT_D / 2 + 0.23), PT_D / 2 + 0.23):
        add_box(f"BrassStripeY_{sy}", (0, sy, 1.04), (PT_W - 0.1, 0.025, 0.045), m_brass)
    for sx in (-(PT_W / 2 + 0.23), PT_W / 2 + 0.23):
        add_box(f"BrassStripeX_{sx}", (sx, 0, 1.04), (0.025, PT_D - 0.1, 0.045), m_brass)

    # 2. Top mahogany rails (z = 1.21 .. 1.34) with inner green cushion bevels
    rail_z = PT_H + 0.045
    rail_h = 0.125
    # North & South rails split around center pocket (x = 0)
    for sy in (-1, 1):
        ry = sy * (PT_D / 2 + 0.13)
        fy = sy * (PT_D / 2 + 0.022)
        for seg_x in (-1.04, 1.04):
            add_box(f"RailNS_{sy}_{seg_x}", (seg_x, ry, rail_z), (1.84, 0.24, rail_h), m_mahog)
            add_box(f"CushNS_{sy}_{seg_x}", (seg_x, fy, PT_H + 0.032), (1.80, 0.045, 0.075), m_felt)
        # 6 inlaid mother-of-pearl diamond aim sights along each long rail
        for dx in (-1.575, -1.05, -0.525, 0.525, 1.05, 1.575):
            add_box(f"SightNS_{sy}_{dx}", (dx, ry, PT_H + 0.11), (0.042, 0.028, 0.01), m_pearl, rot=(0, 0, math.pi / 4))
    # East & West short rails
    for sx in (-1, 1):
        rx = sx * (PT_W / 2 + 0.13)
        fx = sx * (PT_W / 2 + 0.022)
        add_box(f"RailEW_{sx}", (rx, 0, rail_z), (0.24, PT_D - 0.22, rail_h), m_mahog)
        add_box(f"CushEW_{sx}", (fx, 0, PT_H + 0.032), (0.045, PT_D - 0.26, 0.075), m_felt)
        for dy in (-0.525, 0.0, 0.525):
            add_box(f"SightEW_{sx}_{dy}", (rx, dy, PT_H + 0.11), (0.028, 0.042, 0.01), m_pearl, rot=(0, 0, math.pi / 4))

    # 3. 6 ornate brass corner & side pocket castings + dark leather drop cups
    for cx in (-1, 1):
        for cy in (-1, 1):
            add_cyl(f"CornerCap_{cx}_{cy}", (cx * (PT_W / 2 + 0.11), cy * (PT_D / 2 + 0.11), rail_z + 0.005), 0.19, rail_h + 0.015, m_brass, verts=10)
            add_cyl(f"CornerDrop_{cx}_{cy}", (cx * (PT_W / 2 - 0.02), cy * (PT_D / 2 - 0.02), 1.04), 0.145, 0.34, m_leather, verts=10)
    for cy in (-1, 1):
        add_box(f"MidCap_{cy}", (0, cy * (PT_D / 2 + 0.15), rail_z + 0.005), (0.30, 0.22, rail_h + 0.015), m_brass)
        add_cyl(f"MidDrop_{cy}", (0, cy * (PT_D / 2 + 0.02), 1.04), 0.14, 0.34, m_leather, verts=10)

    # 4. 4 sculpted tapered fluted mahogany legs grounded cleanly on poolDeck (z = 0.20 .. 0.88)
    for lx in (-1.85, 1.85):
        for ly in (-0.90, 0.90):
            add_cone(f"LegShaft_{lx}_{ly}", (lx, ly, 0.54), 0.11, 0.17, 0.68, m_mahog, verts=10)
            add_torus(f"LegCollarTop_{lx}_{ly}", (lx, ly, 0.82), 0.165, 0.032, m_brass, maj_seg=10, min_seg=4)
            add_cyl(f"LegFoot_{lx}_{ly}", (lx, ly, 0.24), 0.135, 0.09, m_brass, verts=10)

    return export_glb("pool_table_frame.glb")


def build_precision_pirate_hull():
    """
    Precision Pirate Ship Hull with 5 perfectly aligned stepped bench rows + brass lap bars!
    Matches Three.js piratePivot arms at z = ±1.80 and rider seat at (3.4, 1.38, 0).
    In Blender Z-up -> Three.js Y-up:
      Blender X -> Three.js X (length: -4.8 .. +4.8, prows to ±6.2)
      Blender Y -> Three.js -Z (width: ±1.72, outer rail reaches ±1.84 onto suspension arms!)
      Blender Z -> Three.js Y (floor at 0.85, gunwale at 2.15)
    """
    clear_scene()
    m_wood = make_mat("ShipWood", (0.48, 0.12, 0.10, 1), roughness=0.52)
    m_deck = make_mat("ShipDeck", (0.32, 0.17, 0.08, 1), roughness=0.72)
    m_gold = make_mat("ShipGold", (0.95, 0.78, 0.26, 1), metallic=0.88, roughness=0.20)
    m_seat = make_mat("ShipSeat", (0.78, 0.10, 0.16, 1), roughness=0.50)
    m_dark = make_mat("ShipDark", (0.14, 0.12, 0.16, 1), metallic=0.40, roughness=0.45)
    m_glow = make_mat("ShipGlow", (1.0, 0.92, 0.62, 1), emission=(1.0, 0.88, 0.45, 1), emission_strength=2.4)

    # 1. Wide sculpted keel & interior wooden deck (inner width Y = -1.52 .. +1.52!)
    add_box("HullKeel", (0, 0, 0.42), (8.6, 3.05, 0.76), m_wood)
    add_box("DeckFloor", (0, 0, 0.84), (8.8, 3.16, 0.12), m_deck)

    # 2. Left & Right side gunwales reaching Y = ±1.72 with gold mount rails at Y = ±1.80 (exact match to suspension arms!)
    for sy in (-1, 1):
        add_box(f"SideWall_{sy}", (0, sy * 1.66, 1.50), (9.2, 0.24, 1.32), m_wood)
        add_box(f"GoldRail_{sy}", (0, sy * 1.72, 2.20), (9.6, 0.34, 0.14), m_gold)
        # Suspension arm heavy brass mounting brackets at x = 0, y = ±1.80
        add_box(f"ArmBracket_{sy}", (0, sy * 1.80, 1.68), (0.65, 0.24, 1.25), m_gold)
        # 5 festive golden shields along each outer side
        for sx in (-3.2, -1.6, 0.0, 1.6, 3.2):
            add_cyl(f"Shield_{sy}_{sx}", (sx, sy * 1.81, 1.48), 0.30, 0.07, m_gold, verts=8, rot=(math.pi / 2, 0, 0))

    # 3. Sweeping symmetrical bow (+X) and stern (-X) prows (matching full 3.40m width cleanly!)
    for side in (-1, 1):
        add_box(f"ProwLower_{side}", (side * 4.85, 0, 1.56), (1.85, 3.32, 1.52), m_wood, rot=(0, -side * 0.46, 0))
        add_box(f"ProwUpper_{side}", (side * 5.75, 0, 2.66), (1.42, 2.80, 1.35), m_wood, rot=(0, -side * 0.72, 0))
        add_box(f"ProwTrim_{side}", (side * 6.25, 0, 3.36), (0.34, 2.86, 0.22), m_gold)
        add_sphere(f"Lantern_{side}", (side * 6.35, 0, 3.74), 0.24, m_glow, segs=8, rings=6)
    # Golden reindeer figurehead on +X bow
    add_sphere("FigHead", (6.55, 0, 3.05), 0.36, m_gold, segs=8, rings=6, scale=(1.3, 0.85, 0.9))
    add_cone("AntlerL", (6.62, -0.24, 3.58), 0.06, 0.01, 0.68, m_gold, verts=5, rot=(-0.35, 0.2, 0))
    add_cone("AntlerR", (6.62, 0.24, 3.58), 0.06, 0.01, 0.68, m_gold, verts=5, rot=(0.35, 0.2, 0))

    # 4. 5 PERFECTLY ALIGNED STEPPED BENCH SEAT ROWS (strictly inside Y = -1.48 .. +1.48, zero wall clipping!)
    seat_rows = [
        (-3.4, 1.16, 1),   # Row 1 (stern, facing +X inward)
        (-1.7, 1.04, 1),   # Row 2 (facing +X inward)
        (0.0,  0.98, 1),   # Row 3 (center)
        (1.7,  1.04, -1),  # Row 4 (facing -X inward)
        (3.4,  1.16, -1),  # Row 5 (bow, facing -X inward — player sits right here at x=+3.4!)
    ]
    for idx, (rx, rz, face_dir) in enumerate(seat_rows):
        # Stepped deck riser under outer rows
        if rz > 1.00:
            add_box(f"Riser_{idx}", (rx, 0, rz - 0.18), (1.36, 2.94, 0.22), m_deck)
        # Plush crimson seat cushion (width 2.86m -> sits cleanly inside 3.04m interior cavity!)
        add_box(f"BenchSeat_{idx}", (rx, 0, rz + 0.14), (0.68, 2.86, 0.18), m_seat)
        # Contoured tall backrest
        add_box(f"BenchBack_{idx}", (rx - face_dir * 0.34, 0, rz + 0.62), (0.16, 2.86, 0.88), m_dark)
        add_box(f"BackPad_{idx}", (rx - face_dir * 0.25, 0, rz + 0.62), (0.08, 2.74, 0.74), m_seat)
        # Brass safety lap bar + side stanchions
        bar_x = rx + face_dir * 0.38
        add_cyl(f"LapBar_{idx}", (bar_x, 0, rz + 0.54), 0.042, 2.82, m_gold, verts=8, rot=(math.pi / 2, 0, 0))
        for sy in (-1.36, 1.36):
            add_cyl(f"Stanchion_{idx}_{sy}", (bar_x, sy, rz + 0.28), 0.036, 0.56, m_gold, verts=6)

    return export_glb("pirate_hull.glb")


def build_precision_pavilion_gazebo():
    """
    Exact 6-column Snowy Octagonal Gazebo matching pavCols in index.html:
    Columns at a = (i / 6) * 2*pi, r = 3.55 -> entrance bay 5->0 (facing +X, -Z plaza steps!) stays 100% OPEN!
    """
    clear_scene()
    m_stone = make_mat("PavStone", (0.52, 0.55, 0.60, 1), roughness=0.88)
    m_wood = make_mat("PavWood", (0.42, 0.24, 0.12, 1), roughness=0.78)
    m_gold = make_mat("PavGold", (0.94, 0.76, 0.28, 1), metallic=0.85, roughness=0.24)
    m_snow = make_mat("PavSnow", (0.93, 0.96, 1.0, 1), roughness=0.80)
    m_glow = make_mat("PavGlow", (1.0, 0.92, 0.62, 1), emission=(1.0, 0.88, 0.45, 1), emission_strength=2.4)

    # Stone foundation + warm timber deck (y = 0.44 matches interior stools!)
    add_cyl("BaseStone", (0, 0, 0.12), 4.25, 0.48, m_stone, verts=8)
    add_cyl("DeckWood", (0, 0, 0.40), 4.02, 0.12, m_wood, verts=8)
    # Tiered snowy pagoda roof + ornate golden eave ring + finial
    add_torus("EaveGold", (0, 0, 3.55), 4.45, 0.13, m_gold, maj_seg=16, min_seg=5)
    add_cone("RoofLow", (0, 0, 4.45), 4.92, 1.45, 1.85, m_snow, verts=8)
    add_cone("RoofTop", (0, 0, 5.55), 1.62, 0.14, 0.85, m_wood, verts=8)
    add_sphere("Finial", (0, 0, 6.08), 0.22, m_gold, segs=8, rings=6)
    add_cyl("CenterLantern", (0, 0, 3.25), 0.26, 0.46, m_glow, verts=6)

    # 6 Columns matching exact Three.js coordinates: (cos(a)*3.55, -sin(a)*3.55) in Blender -> (cos(a)*3.55, sin(a)*3.55) in Three.js!
    cols = []
    for i in range(6):
        a = (i / 6.0) * math.pi * 2
        cx, cy = math.cos(a) * 3.55, -math.sin(a) * 3.55
        cols.append((cx, cy))
        add_cyl(f"Col_{i}", (cx, cy, 1.98), 0.145, 3.12, m_wood, verts=8)
        add_torus(f"ColCap_{i}", (cx, cy, 3.46), 0.18, 0.04, m_gold, maj_seg=8, min_seg=4)
        add_cyl(f"ColBase_{i}", (cx, cy, 0.52), 0.20, 0.16, m_stone, verts=8)

    # 5 Carved railings between columns 0->1, 1->2, 2->3, 3->4, 4->5 (leaving bay 5->0 WIDE OPEN for entry steps!)
    for i in range(5):
        x1, y1 = cols[i]
        x2, y2 = cols[i + 1]
        mx, my = (x1 + x2) * 0.5, (y1 + y2) * 0.5
        length = math.hypot(x2 - x1, y2 - y1)
        ang = math.atan2(y2 - y1, x2 - x1)
        add_box(f"TopRail_{i}", (mx, my, 1.18), (length, 0.12, 0.11), m_wood, rot=(0, 0, ang))
        add_box(f"MidRail_{i}", (mx, my, 0.78), (length, 0.09, 0.09), m_wood, rot=(0, 0, ang))

    return export_glb("pavilion_gazebo.glb")


if __name__ == "__main__":
    res = {
        "pool_table_frame.glb": build_precision_pool_table(),
        "pirate_hull.glb": build_precision_pirate_hull(),
        "pavilion_gazebo.glb": build_precision_pavilion_gazebo(),
    }
    print("PRECISION_EXPORT_OK:", res)
