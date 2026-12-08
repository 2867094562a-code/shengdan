import bpy, bmesh, math, os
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


def make_mat(name, color, roughness=0.55, metallic=0.0, emission=None, emission_strength=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
        if emission is not None and emission_strength > 0:
            if "Emission Color" in bsdf.inputs:
                bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
            elif "Emission" in bsdf.inputs:
                bsdf.inputs["Emission"].default_value = (*emission, 1.0)
            if "Emission Strength" in bsdf.inputs:
                bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def set_smooth(obj):
    if obj.type == "MESH" and obj.data:
        for p in obj.data.polygons:
            p.use_smooth = True


def add_uv_sphere(name, loc, radius=0.2, scale=(1, 1, 1), segs=18, rings=12, mat=None, parent=None, rot=(0, 0, 0)):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=radius)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = loc
    obj.scale = scale
    obj.rotation_euler = rot
    if mat:
        obj.data.materials.append(mat)
    set_smooth(obj)
    if parent:
        obj.parent = parent
    return obj


def add_cyl(name, loc, r1=0.1, r2=0.1, depth=0.4, segs=14, mat=None, parent=None, rot=(0, 0, 0)):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=depth)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = rot
    if mat:
        obj.data.materials.append(mat)
    set_smooth(obj)
    if parent:
        obj.parent = parent
    return obj


def add_torus(name, loc, major_r=0.22, minor_r=0.055, segs=20, minor_segs=10, mat=None, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(
        major_radius=major_r,
        minor_radius=minor_r,
        major_segments=segs,
        minor_segments=minor_segs,
        location=loc,
        rotation=rot,
    )
    obj = bpy.context.active_object
    obj.name = name
    if mat:
        obj.data.materials.append(mat)
    set_smooth(obj)
    if parent:
        obj.parent = parent
    return obj


def add_box(name, loc, size=(0.1, 0.1, 0.1), bevel=0.015, mat=None, parent=None, rot=(0, 0, 0)):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, affect='EDGES', clamp_overlap=True)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = rot
    if mat:
        obj.data.materials.append(mat)
    set_smooth(obj)
    if parent:
        obj.parent = parent
    return obj


def add_empty(name, loc=(0, 0, 0), parent=None):
    emp = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(emp)
    emp.location = loc
    if parent:
        emp.parent = parent
    return emp


def add_cute_face(parent, eye_z, face_y, eye_x=0.088, mat_eye=None, mat_shine=None, mat_cheek=None):
    # Note: In Blender Z-up, +Y is Three.js -Z, and -Y is Three.js +Z!
    # Wait: glTF exporter converts Blender (X, Y, Z) -> Three.js (X, Z, -Y)!
    # So to face +Z in Three.js, the character's FRONT must face -Y in Blender!
    for sx in (-1, 1):
        add_uv_sphere(f"Eye_{sx}", (sx * eye_x, -face_y, eye_z), radius=0.036, segs=12, rings=8, mat=mat_eye, parent=parent)
        add_uv_sphere(f"EyeShine_{sx}", (sx * eye_x + 0.012, -(face_y + 0.028), eye_z + 0.013), radius=0.013, segs=8, rings=6, mat=mat_shine, parent=parent)
        add_uv_sphere(f"Cheek_{sx}", (sx * eye_x * 1.58, -(face_y - 0.015), eye_z - 0.062), radius=0.036, scale=(1.35, 0.48, 0.65), segs=10, rings=6, mat=mat_cheek, parent=parent)


def add_snow_boots(parent, mat_boot, mat_cuff, mat_sole, x_off=0.145, boot_h=0.24):
    for sx in (-1, 1):
        # Shaft
        add_cyl(f"BootShaft_{sx}", (sx * x_off, 0.0, boot_h * 0.55), r1=0.088, r2=0.076, depth=boot_h, segs=12, mat=mat_boot, parent=parent)
        # Toe cap facing -Y (Three.js +Z)
        add_uv_sphere(f"BootToe_{sx}", (sx * x_off, -0.055, 0.075), radius=0.086, scale=(1.0, 1.32, 0.72), segs=12, rings=8, mat=mat_boot, parent=parent)
        # Thick treaded sole at z=0.022
        add_cyl(f"BootSole_{sx}", (sx * x_off, -0.025, 0.022), r1=0.098, r2=0.095, depth=0.044, segs=12, mat=mat_sole, parent=parent)
        # Fluffy fur cuff
        add_torus(f"BootCuff_{sx}", (sx * x_off, 0.0, boot_h + 0.01), major_r=0.082, minor_r=0.028, segs=14, minor_segs=8, mat=mat_cuff, parent=parent)


def add_scarf(parent, z_pos, r_major, mat_scarf, mat_stripe):
    add_torus("ScarfRing", (0, 0, z_pos), major_r=r_major, minor_r=0.068, segs=22, minor_segs=10, mat=mat_scarf, parent=parent)
    # Draped front scarf tail with stripe & fringe
    add_box("ScarfTail1", (0.11, -(r_major + 0.035), z_pos - 0.16), size=(0.11, 0.045, 0.28), bevel=0.014, mat=mat_scarf, parent=parent, rot=(0.12, 0.16, 0.0))
    add_box("ScarfTailStripe", (0.125, -(r_major + 0.055), z_pos - 0.24), size=(0.114, 0.048, 0.045), bevel=0.008, mat=mat_stripe, parent=parent, rot=(0.12, 0.16, 0.0))
    add_box("ScarfTail2", (-0.06, -(r_major + 0.03), z_pos - 0.12), size=(0.095, 0.042, 0.20), bevel=0.012, mat=mat_scarf, parent=parent, rot=(0.10, -0.18, 0.0))


def export_glb(filename):
    path = os.path.join(OUT_DIR, filename)
    bpy.ops.export_scene.gltf(
        filepath=path,
        export_format='GLB',
        export_yup=True,
        export_apply=False,
        export_materials='EXPORT',
    )
    sz = os.path.getsize(path)
    print(f"Exported {filename}: {sz/1024:.1f} KB")
    return sz


def build_common_mats():
    return {
        "snow": make_mat("Snow", (0.95, 0.97, 1.0), roughness=0.62),
        "fur": make_mat("FurWhite", (0.98, 0.96, 0.94), roughness=0.88),
        "red": make_mat("VelvetRed", (0.78, 0.09, 0.14), roughness=0.62),
        "red_dark": make_mat("CrimsonDark", (0.52, 0.05, 0.09), roughness=0.68),
        "green": make_mat("ElfGreen", (0.07, 0.44, 0.21), roughness=0.65),
        "pine_dark": make_mat("PineDark", (0.05, 0.26, 0.15), roughness=0.78),
        "pine_mid": make_mat("PineMid", (0.09, 0.36, 0.21), roughness=0.75),
        "gold": make_mat("Gold", (0.96, 0.76, 0.24), roughness=0.22, metallic=0.88, emission=(0.95, 0.72, 0.18), emission_strength=0.22),
        "gold_bright": make_mat("GoldBright", (1.0, 0.86, 0.35), roughness=0.18, metallic=0.85, emission=(1.0, 0.82, 0.25), emission_strength=0.75),
        "skin": make_mat("Skin", (0.98, 0.84, 0.72), roughness=0.58),
        "boot": make_mat("BootBrown", (0.28, 0.15, 0.08), roughness=0.52),
        "boot_black": make_mat("BootBlack", (0.08, 0.08, 0.10), roughness=0.32, metallic=0.12),
        "sole": make_mat("BootSole", (0.14, 0.11, 0.09), roughness=0.82),
        "eye": make_mat("EyeDark", (0.04, 0.04, 0.06), roughness=0.12),
        "shine": make_mat("EyeShine", (1.0, 1.0, 1.0), roughness=0.05, emission=(1.0, 1.0, 1.0), emission_strength=0.6),
        "cheek": make_mat("RosyCheek", (0.96, 0.48, 0.56), roughness=0.55),
        "carrot": make_mat("Carrot", (0.96, 0.42, 0.06), roughness=0.45),
        "wood": make_mat("WoodTwig", (0.34, 0.20, 0.10), roughness=0.85),
        "antler": make_mat("Antler", (0.58, 0.38, 0.20), roughness=0.55),
        "navy": make_mat("PenguinNavy", (0.10, 0.15, 0.25), roughness=0.48),
        "bear": make_mat("BearCream", (0.93, 0.95, 0.98), roughness=0.78),
        "sky_blue": make_mat("ScarfBlue", (0.05, 0.48, 0.78), roughness=0.68),
        "deer_coat": make_mat("DeerCoat", (0.56, 0.32, 0.14), roughness=0.72),
        "ginger": make_mat("GingerCookie", (0.68, 0.37, 0.15), roughness=0.68),
        "icing": make_mat("Icing", (0.99, 0.97, 0.94), roughness=0.35),
        "belt": make_mat("LeatherBelt", (0.10, 0.07, 0.06), roughness=0.38),
        "glow_red": make_mat("GlowRed", (0.95, 0.12, 0.18), roughness=0.25, emission=(0.95, 0.15, 0.2), emission_strength=0.85),
    }


# 1. SNOWMAN
def build_snowman():
    clear_scene()
    m = build_common_mats()
    root = add_empty("AvatarRoot")
    add_snow_boots(root, m["boot"], m["fur"], m["sole"], x_off=0.14, boot_h=0.22)
    # 3 sculpted snowballs with subtle organic squash
    add_uv_sphere("LowerBody", (0, 0, 0.50), radius=0.41, scale=(1.04, 0.98, 0.92), segs=20, rings=14, mat=m["snow"], parent=root)
    add_uv_sphere("MidBody", (0, 0, 1.00), radius=0.31, scale=(1.02, 0.96, 0.95), segs=20, rings=14, mat=m["snow"], parent=root)
    add_uv_sphere("Head", (0, 0, 1.44), radius=0.245, scale=(1.02, 0.98, 0.98), segs=20, rings=14, mat=m["snow"], parent=root)
    # Coal buttons
    for bz in (0.86, 1.01, 1.14):
        add_uv_sphere(f"Btn_{bz}", (0, -0.30, bz), radius=0.036, segs=10, rings=8, mat=m["eye"], parent=root)
    # Scarf + Carrot nose + Cute face
    add_scarf(root, 1.24, 0.22, m["red"], m["gold"])
    add_cyl("CarrotNose", (0, -0.32, 1.43), r1=0.044, r2=0.008, depth=0.22, segs=10, mat=m["carrot"], parent=root, rot=(math.pi / 2, 0, 0))
    add_cute_face(root, 1.48, 0.22, 0.088, m["eye"], m["shine"], m["cheek"])
    # Tilted plush Santa hat
    add_torus("HatBrim", (0, 0, 1.63), major_r=0.22, minor_r=0.058, segs=18, minor_segs=10, mat=m["fur"], parent=root)
    add_cyl("HatCone", (0.03, 0.01, 1.83), r1=0.22, r2=0.02, depth=0.42, segs=16, mat=m["red"], parent=root, rot=(0.06, 0.16, 0))
    add_uv_sphere("HatPom", (0.09, 0.03, 2.04), radius=0.068, segs=12, rings=8, mat=m["fur"], parent=root)
    # Articulated Twig Arms with mittens (pivot at shoulder!)
    for sx, name in ((-1, "ArmL"), (1, "ArmR")):
        arm = add_empty(name, (sx * 0.29, 0, 1.06), parent=root)
        add_cyl(f"{name}_Stick", (sx * 0.16, 0, -0.10), r1=0.026, r2=0.020, depth=0.42, segs=8, mat=m["wood"], parent=arm, rot=(0, sx * 0.78, 0))
        add_uv_sphere(f"{name}_Mitten", (sx * 0.30, 0, -0.22), radius=0.058, scale=(1.1, 0.9, 0.85), segs=10, rings=8, mat=m["red"], parent=arm)
    return export_glb("avatar_snowman.glb")


# 2. ELF
def build_elf():
    clear_scene()
    m = build_common_mats()
    root = add_empty("AvatarRoot")
    add_snow_boots(root, m["green"], m["fur"], m["sole"], x_off=0.135, boot_h=0.24)
    # Tailored velvet elf coat + fur hem + belt with gold buckle
    add_cyl("Coat", (0, 0, 0.68), r1=0.39, r2=0.21, depth=0.92, segs=18, mat=m["green"], parent=root)
    add_torus("CoatHem", (0, 0, 0.24), major_r=0.38, minor_r=0.052, segs=20, minor_segs=8, mat=m["fur"], parent=root)
    add_torus("Collar", (0, 0, 1.11), major_r=0.22, minor_r=0.055, segs=18, minor_segs=8, mat=m["red"], parent=root)
    add_cyl("Belt", (0, 0, 0.68), r1=0.305, r2=0.295, depth=0.10, segs=18, mat=m["belt"], parent=root)
    add_box("BeltBuckle", (0, -0.305, 0.68), size=(0.12, 0.04, 0.11), bevel=0.01, mat=m["gold"], parent=root)
    for bz in (0.84, 0.96):
        add_uv_sphere(f"CoatBtn_{bz}", (0, -0.255, bz), radius=0.028, segs=8, rings=6, mat=m["gold"], parent=root)
    # Head + pointed elf ears + antler headband
    add_uv_sphere("Head", (0, 0, 1.34), radius=0.245, segs=20, rings=14, mat=m["skin"], parent=root)
    add_cute_face(root, 1.36, 0.225, 0.088, m["eye"], m["shine"], m["cheek"])
    for sx in (-1, 1):
        add_cyl(f"ElfEar_{sx}", (sx * 0.27, 0.01, 1.36), r1=0.048, r2=0.008, depth=0.16, segs=8, mat=m["skin"], parent=root, rot=(0, sx * 1.15, 0))
    add_torus("Headband", (0, 0, 1.54), major_r=0.20, minor_r=0.028, segs=18, minor_segs=8, mat=m["red"], parent=root, rot=(0.25, 0, 0))
    for sx in (-1, 1):
        add_cyl(f"AntMain_{sx}", (sx * 0.16, 0, 1.72), r1=0.028, r2=0.018, depth=0.38, segs=8, mat=m["antler"], parent=root, rot=(0, sx * 0.36, 0))
        add_cyl(f"AntTine_{sx}", (sx * 0.24, -0.04, 1.79), r1=0.020, r2=0.012, depth=0.18, segs=8, mat=m["antler"], parent=root, rot=(0.4, sx * 0.85, 0))
    # Sleeves + Gloves
    for sx, name in ((-1, "ArmL"), (1, "ArmR")):
        arm = add_empty(name, (sx * 0.29, 0, 1.04), parent=root)
        add_cyl(f"{name}_Sleeve", (sx * 0.03, 0, -0.17), r1=0.068, r2=0.056, depth=0.38, segs=10, mat=m["green"], parent=arm, rot=(0, sx * 0.16, 0))
        add_torus(f"{name}_Cuff", (sx * 0.06, 0, -0.35), major_r=0.065, minor_r=0.024, segs=12, minor_segs=8, mat=m["fur"], parent=arm)
        add_uv_sphere(f"{name}_Hand", (sx * 0.06, 0, -0.40), radius=0.055, segs=10, rings=8, mat=m["red"], parent=arm)
    return export_glb("avatar_elf.glb")


# 3. GINGERBREAD
def build_gingerbread():
    clear_scene()
    m = build_common_mats()
    root = add_empty("AvatarRoot")
    add_snow_boots(root, m["ginger"], m["icing"], m["sole"], x_off=0.145, boot_h=0.24)
    # Plump baked cookie torso + head
    add_uv_sphere("Torso", (0, 0, 0.72), radius=0.39, scale=(1.02, 0.62, 1.18), segs=20, rings=14, mat=m["ginger"], parent=root)
    add_uv_sphere("Head", (0, 0, 1.36), radius=0.32, scale=(1.06, 0.62, 0.96), segs=20, rings=14, mat=m["ginger"], parent=root)
    # Gumdrop buttons + red bow tie + icing wave collar
    add_uv_sphere("GumBtn1", (0, -0.235, 0.84), radius=0.058, scale=(1, 0.65, 1), segs=12, rings=8, mat=m["red"], parent=root)
    add_uv_sphere("GumBtn2", (0, -0.240, 0.64), radius=0.058, scale=(1, 0.65, 1), segs=12, rings=8, mat=m["green"], parent=root)
    add_uv_sphere("BowL", (-0.10, -0.22, 1.04), radius=0.075, scale=(1.3, 0.55, 0.8), segs=10, rings=8, mat=m["red"], parent=root)
    add_uv_sphere("BowR", (0.10, -0.22, 1.04), radius=0.075, scale=(1.3, 0.55, 0.8), segs=10, rings=8, mat=m["red"], parent=root)
    add_uv_sphere("BowKnot", (0, -0.235, 1.04), radius=0.045, segs=8, rings=8, mat=m["gold"], parent=root)
    # Cute face + icing smile + icing eyebrows
    add_cute_face(root, 1.40, 0.195, 0.10, m["eye"], m["shine"], m["cheek"])
    add_torus("Smile", (0, -0.195, 1.29), major_r=0.085, minor_r=0.018, segs=14, minor_segs=6, mat=m["icing"], parent=root, rot=(math.pi / 2, 0, 0))
    # Icing crown frost swirl
    add_torus("HeadIcing", (0, 0, 1.60), major_r=0.18, minor_r=0.032, segs=16, minor_segs=8, mat=m["icing"], parent=root)
    # Cookie Arms with icing cuffs
    for sx, name in ((-1, "ArmL"), (1, "ArmR")):
        arm = add_empty(name, (sx * 0.36, 0, 0.98), parent=root)
        add_cyl(f"{name}_Cookie", (sx * 0.08, 0, -0.16), r1=0.085, r2=0.075, depth=0.38, segs=12, mat=m["ginger"], parent=arm, rot=(0, sx * 0.32, 0))
        add_torus(f"{name}_Icing", (sx * 0.13, 0, -0.30), major_r=0.078, minor_r=0.022, segs=12, minor_segs=6, mat=m["icing"], parent=arm)
        add_uv_sphere(f"{name}_Hand", (sx * 0.15, 0, -0.36), radius=0.078, segs=10, rings=8, mat=m["ginger"], parent=arm)
    return export_glb("avatar_gingerbread.glb")


# 4. PENGUIN
def build_penguin():
    clear_scene()
    m = build_common_mats()
    root = add_empty("AvatarRoot")
    # Orange webbed penguin feet
    for sx in (-1, 1):
        add_uv_sphere(f"Foot_{sx}", (sx * 0.15, -0.08, 0.055), radius=0.10, scale=(1.1, 1.45, 0.45), segs=12, rings=8, mat=m["carrot"], parent=root)
    # Plump navy body + snowy belly + cute tail
    add_uv_sphere("Body", (0, 0, 0.66), radius=0.38, scale=(1.04, 0.96, 1.36), segs=22, rings=14, mat=m["navy"], parent=root)
    add_uv_sphere("Belly", (0, -0.17, 0.64), radius=0.30, scale=(0.94, 0.64, 1.24), segs=18, rings=12, mat=m["snow"], parent=root)
    add_cyl("Tail", (0, 0.34, 0.30), r1=0.10, r2=0.02, depth=0.22, segs=10, mat=m["navy"], parent=root, rot=(-0.85, 0, 0))
    # Head + white face patches + sculpted beak + knit beanie + scarf
    add_uv_sphere("Head", (0, 0, 1.29), radius=0.265, segs=20, rings=14, mat=m["navy"], parent=root)
    for sx in (-1, 1):
        add_uv_sphere(f"FaceMask_{sx}", (sx * 0.095, -0.18, 1.27), radius=0.125, scale=(1.0, 0.65, 1.15), segs=12, rings=10, mat=m["snow"], parent=root)
    add_cyl("Beak", (0, -0.29, 1.24), r1=0.068, r2=0.015, depth=0.18, segs=10, mat=m["carrot"], parent=root, rot=(math.pi / 2 + 0.12, 0, 0))
    add_cute_face(root, 1.32, 0.24, 0.092, m["eye"], m["shine"], m["cheek"])
    add_scarf(root, 1.08, 0.245, m["red"], m["fur"])
    add_uv_sphere("Beanie", (0, 0.01, 1.43), radius=0.255, scale=(1.03, 1.03, 0.72), segs=18, rings=10, mat=m["red"], parent=root)
    add_torus("BeanieCuff", (0, 0, 1.42), major_r=0.245, minor_r=0.048, segs=18, minor_segs=8, mat=m["fur"], parent=root)
    add_uv_sphere("BeaniePom", (0, 0.02, 1.65), radius=0.072, segs=12, rings=8, mat=m["fur"], parent=root)
    # Flippers
    for sx, name in ((-1, "ArmL"), (1, "ArmR")):
        arm = add_empty(name, (sx * 0.37, 0, 0.94), parent=root)
        add_uv_sphere(f"{name}_Flipper", (sx * 0.05, 0, -0.20), radius=0.12, scale=(0.45, 0.75, 1.95), segs=12, rings=10, mat=m["navy"], parent=arm, rot=(0, sx * 0.22, 0))
    return export_glb("avatar_penguin.glb")


# 5. SANTA
def build_santa():
    clear_scene()
    m = build_common_mats()
    root = add_empty("AvatarRoot")
    add_snow_boots(root, m["boot_black"], m["fur"], m["sole"], x_off=0.15, boot_h=0.24)
    # Jolly velvet Santa coat + fur hem + center fur strip + belt + gold buckle
    add_uv_sphere("Belly", (0, 0, 0.70), radius=0.43, scale=(1.02, 0.96, 1.18), segs=22, rings=14, mat=m["red"], parent=root)
    add_torus("CoatHem", (0, 0, 0.26), major_r=0.37, minor_r=0.068, segs=22, minor_segs=10, mat=m["fur"], parent=root)
    add_box("CenterFur", (0, -0.39, 0.70), size=(0.11, 0.06, 0.80), bevel=0.025, mat=m["fur"], parent=root)
    add_cyl("Belt", (0, 0, 0.66), r1=0.435, r2=0.435, depth=0.11, segs=22, mat=m["belt"], parent=root)
    add_box("Buckle", (0, -0.435, 0.66), size=(0.15, 0.05, 0.14), bevel=0.015, mat=m["gold"], parent=root)
    # Head + fluffy beard + mustache + red nose + Santa hat
    add_uv_sphere("Head", (0, 0, 1.33), radius=0.25, segs=20, rings=14, mat=m["skin"], parent=root)
    add_uv_sphere("BeardMain", (0, -0.17, 1.16), radius=0.22, scale=(1.05, 0.75, 1.12), segs=16, rings=12, mat=m["fur"], parent=root)
    for sx in (-1, 1):
        add_uv_sphere(f"Mustache_{sx}", (sx * 0.07, -0.25, 1.24), radius=0.062, scale=(1.35, 0.65, 0.75), segs=10, rings=8, mat=m["fur"], parent=root)
    add_uv_sphere("Nose", (0, -0.26, 1.30), radius=0.042, segs=10, rings=8, mat=m["cheek"], parent=root)
    add_cute_face(root, 1.36, 0.225, 0.088, m["eye"], m["shine"], m["cheek"])
    add_torus("HatBrim", (0, 0, 1.52), major_r=0.235, minor_r=0.062, segs=20, minor_segs=10, mat=m["fur"], parent=root)
    add_cyl("HatCone", (0.04, 0.02, 1.74), r1=0.23, r2=0.02, depth=0.46, segs=16, mat=m["red"], parent=root, rot=(0.08, 0.22, 0))
    add_uv_sphere("HatPom", (0.12, 0.05, 1.97), radius=0.075, segs=12, rings=8, mat=m["fur"], parent=root)
    # Sleeves + fur cuffs + black gloves
    for sx, name in ((-1, "ArmL"), (1, "ArmR")):
        arm = add_empty(name, (sx * 0.41, 0, 1.02), parent=root)
        add_cyl(f"{name}_Sleeve", (sx * 0.03, 0, -0.17), r1=0.086, r2=0.076, depth=0.38, segs=12, mat=m["red"], parent=arm, rot=(0, sx * 0.14, 0))
        add_torus(f"{name}_Cuff", (sx * 0.05, 0, -0.35), major_r=0.082, minor_r=0.028, segs=12, minor_segs=8, mat=m["fur"], parent=arm)
        add_uv_sphere(f"{name}_Glove", (sx * 0.05, 0, -0.41), radius=0.068, segs=10, rings=8, mat=m["boot_black"], parent=arm)
    return export_glb("avatar_santa.glb")


# 6. POLAR BEAR
def build_polarbear():
    clear_scene()
    m = build_common_mats()
    root = add_empty("AvatarRoot")
    add_snow_boots(root, m["sky_blue"], m["fur"], m["sole"], x_off=0.155, boot_h=0.22)
    # Plump polar bear body + round tail + cozy knit sweater stripe
    add_uv_sphere("Body", (0, 0, 0.68), radius=0.42, scale=(1.04, 0.96, 1.24), segs=22, rings=14, mat=m["bear"], parent=root)
    add_uv_sphere("Tail", (0, 0.39, 0.36), radius=0.09, segs=10, rings=8, mat=m["bear"], parent=root)
    # Head + snout + round ears + blue winter scarf
    add_uv_sphere("Head", (0, 0, 1.33), radius=0.285, scale=(1.04, 0.98, 0.96), segs=20, rings=14, mat=m["bear"], parent=root)
    add_uv_sphere("Snout", (0, -0.25, 1.27), radius=0.115, scale=(1.1, 0.92, 0.82), segs=14, rings=10, mat=m["snow"], parent=root)
    add_uv_sphere("Nose", (0, -0.34, 1.30), radius=0.044, scale=(1.2, 0.85, 0.85), segs=10, rings=8, mat=m["eye"], parent=root)
    for sx in (-1, 1):
        add_uv_sphere(f"Ear_{sx}", (sx * 0.21, 0.0, 1.56), radius=0.088, scale=(1.0, 0.65, 1.0), segs=12, rings=8, mat=m["bear"], parent=root)
        add_uv_sphere(f"EarIn_{sx}", (sx * 0.21, -0.042, 1.56), radius=0.050, scale=(1.0, 0.45, 1.0), segs=10, rings=6, mat=m["cheek"], parent=root)
    add_cute_face(root, 1.37, 0.255, 0.10, m["eye"], m["shine"], m["cheek"])
    add_scarf(root, 1.09, 0.26, m["sky_blue"], m["fur"])
    # Bear paw arms
    for sx, name in ((-1, "ArmL"), (1, "ArmR")):
        arm = add_empty(name, (sx * 0.40, 0, 1.00), parent=root)
        add_cyl(f"{name}_Arm", (sx * 0.04, 0, -0.17), r1=0.088, r2=0.078, depth=0.38, segs=12, mat=m["bear"], parent=arm, rot=(0, sx * 0.16, 0))
        add_uv_sphere(f"{name}_Paw", (sx * 0.06, 0, -0.38), radius=0.082, segs=10, rings=8, mat=m["bear"], parent=arm)
    return export_glb("avatar_polarbear.glb")


# 7. DEERBOY
def build_deerboy():
    clear_scene()
    m = build_common_mats()
    root = add_empty("AvatarRoot")
    add_snow_boots(root, m["boot"], m["fur"], m["sole"], x_off=0.14, boot_h=0.24)
    # Cozy suede reindeer parka + fur hem + gold buttons + red scarf
    add_cyl("Coat", (0, 0, 0.66), r1=0.37, r2=0.25, depth=0.88, segs=18, mat=m["deer_coat"], parent=root)
    add_torus("CoatHem", (0, 0, 0.24), major_r=0.365, minor_r=0.052, segs=18, minor_segs=8, mat=m["fur"], parent=root)
    add_box("ParkaPlacket", (0, -0.30, 0.66), size=(0.09, 0.05, 0.78), bevel=0.015, mat=m["fur"], parent=root)
    add_scarf(root, 1.08, 0.235, m["red"], m["gold"])
    # Head + deer hood + glowing red Rudolph nose + branched antlers
    add_uv_sphere("Head", (0, 0, 1.32), radius=0.25, segs=20, rings=14, mat=m["skin"], parent=root)
    add_uv_sphere("HoodCap", (0, 0.03, 1.36), radius=0.268, scale=(1.02, 0.96, 1.02), segs=18, rings=12, mat=m["deer_coat"], parent=root)
    add_uv_sphere("RudolphNose", (0, -0.265, 1.29), radius=0.052, segs=12, rings=8, mat=m["glow_red"], parent=root)
    add_cute_face(root, 1.34, 0.225, 0.088, m["eye"], m["shine"], m["cheek"])
    for sx in (-1, 1):
        add_uv_sphere(f"DeerEar_{sx}", (sx * 0.26, 0.02, 1.50), radius=0.075, scale=(1.35, 0.55, 0.65), segs=10, rings=8, mat=m["deer_coat"], parent=root, rot=(0, sx * 0.35, 0))
        add_cyl(f"Ant1_{sx}", (sx * 0.16, 0, 1.72), r1=0.032, r2=0.020, depth=0.44, segs=8, mat=m["antler"], parent=root, rot=(0, sx * 0.34, 0))
        add_cyl(f"Ant2_{sx}", (sx * 0.25, -0.05, 1.78), r1=0.022, r2=0.014, depth=0.22, segs=8, mat=m["antler"], parent=root, rot=(0.45, sx * 0.78, 0))
        add_cyl(f"Ant3_{sx}", (sx * 0.12, -0.04, 1.84), r1=0.018, r2=0.010, depth=0.16, segs=8, mat=m["antler"], parent=root, rot=(0.35, -sx * 0.25, 0))
    # Suede sleeves + hoof mittens
    for sx, name in ((-1, "ArmL"), (1, "ArmR")):
        arm = add_empty(name, (sx * 0.34, 0, 0.99), parent=root)
        add_cyl(f"{name}_Sleeve", (sx * 0.03, 0, -0.17), r1=0.074, r2=0.064, depth=0.38, segs=10, mat=m["deer_coat"], parent=arm, rot=(0, sx * 0.16, 0))
        add_torus(f"{name}_Cuff", (sx * 0.05, 0, -0.35), major_r=0.070, minor_r=0.024, segs=12, minor_segs=8, mat=m["fur"], parent=arm)
        add_uv_sphere(f"{name}_Mitten", (sx * 0.05, 0, -0.40), radius=0.062, segs=10, rings=8, mat=m["boot"], parent=arm)
    return export_glb("avatar_deerboy.glb")


# 8. TREESPRITE
def build_treesprite():
    clear_scene()
    m = build_common_mats()
    root = add_empty("AvatarRoot")
    add_snow_boots(root, m["red"], m["fur"], m["sole"], x_off=0.135, boot_h=0.22)
    # 4-tier sculpted Christmas tree dress with snow frosting + baubles + top star
    tiers = [
        (0.50, 0.18, 0.52, 0.48, m["pine_dark"]),
        (0.41, 0.14, 0.50, 0.88, m["pine_mid"]),
        (0.32, 0.10, 0.46, 1.24, m["pine_dark"]),
        (0.22, 0.02, 0.40, 1.56, m["pine_mid"]),
    ]
    for idx, (r1, r2, h, cz, mat) in enumerate(tiers):
        add_cyl(f"Tier_{idx}", (0, 0, cz), r1=r1, r2=r2, depth=h, segs=14, mat=mat, parent=root)
        add_torus(f"Frost_{idx}", (0, 0, cz - h * 0.44), major_r=r1 * 0.94, minor_r=0.032, segs=18, minor_segs=6, mat=m["snow"], parent=root)
    # Glowing mini ornaments around the tiers
    orn_mats = [m["glow_red"], m["gold_bright"], m["sky_blue"]]
    for i in range(10):
        ang = (i / 10.0) * math.pi * 2.0 + 0.35
        r_orn = 0.42 if i % 2 == 0 else 0.31
        z_orn = 0.44 if i % 2 == 0 else 0.86
        add_uv_sphere(f"Orn_{i}", (math.cos(ang) * r_orn, math.sin(ang) * r_orn, z_orn), radius=0.044, segs=10, rings=8, mat=orn_mats[i % 3], parent=root)
    # Cute peeking glowing eyes + rosy cheeks on tier 2
    add_cute_face(root, 1.15, 0.255, 0.082, m["gold_bright"], m["shine"], m["cheek"])
    # Crown golden star
    add_uv_sphere("StarCore", (0, 0, 1.84), radius=0.11, scale=(1.0, 0.45, 1.0), segs=10, rings=8, mat=m["gold_bright"], parent=root)
    for k in range(5):
        a = k * (math.pi * 2 / 5)
        add_cyl(f"StarRay_{k}", (math.sin(a) * 0.11, 0, 1.84 + math.cos(a) * 0.11), r1=0.045, r2=0.005, depth=0.14, segs=6, mat=m["gold_bright"], parent=root, rot=(0, a, 0))
    # Cute pine-twig arms with gold mittens
    for sx, name in ((-1, "ArmL"), (1, "ArmR")):
        arm = add_empty(name, (sx * 0.32, 0, 0.96), parent=root)
        add_cyl(f"{name}_Branch", (sx * 0.06, 0, -0.15), r1=0.045, r2=0.035, depth=0.34, segs=8, mat=m["pine_mid"], parent=arm, rot=(0, sx * 0.35, 0))
        add_uv_sphere(f"{name}_Mitten", (sx * 0.12, 0, -0.32), radius=0.058, segs=10, rings=8, mat=m["gold"], parent=arm)
    return export_glb("avatar_treesprite.glb")


def main():
    total = 0
    total += build_snowman()
    total += build_elf()
    total += build_gingerbread()
    total += build_penguin()
    total += build_santa()
    total += build_polarbear()
    total += build_deerboy()
    total += build_treesprite()
    print(f"ALL 8 AVATAR GLBS EXPORTED! Total = {total/1024:.1f} KB")


if __name__ == "__main__":
    main()
