"""Reusable Roblox-style articulated blocky 3D character rig + painted PNG face generator for Blender 4.x/5.x."""
from __future__ import annotations

import math
from pathlib import Path

import bpy
from mathutils import Euler


def make_mat(name: str, color: tuple[float, float, float, float], roughness: float = 0.45, metallic: float = 0.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = color
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
    return mat


def make_face_material(name: str, face_png: Path, base_color=(0.95, 0.78, 0.64, 1.0)):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.35
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(face_png), check_existing=True)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def _bevel_box(name: str, size: tuple[float, float, float], loc: tuple[float, float, float], mat, bevel: float = 0.04, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size[0], size[1], size[2])
    bpy.ops.object.transform_apply(scale=True)
    if bevel > 0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 2
    if mat:
        obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def _part_with_pivot(name: str, size: tuple[float, float, float], pivot_loc: tuple[float, float, float], mesh_offset: tuple[float, float, float], mat, parent, bevel: float = 0.04):
    piv = bpy.data.objects.new(f"{name}_piv", None)
    bpy.context.collection.objects.link(piv)
    piv.location = pivot_loc
    piv.parent = parent
    mesh = _bevel_box(name, size, mesh_offset, mat, bevel=bevel, parent=piv)
    return piv, mesh


def create_roblox_char(
    name: str,
    location: tuple[float, float, float] = (0.0, 0.0, 0.0),
    rot_z: float = 0.0,
    scale: float = 1.0,
    *,
    skin=(0.96, 0.78, 0.64, 1.0),
    shirt=(0.28, 0.16, 0.10, 1.0),
    pants=(0.18, 0.28, 0.42, 1.0),
    hat: str | None = None,
    mustache: bool = False,
    gold_chain: bool = False,
    hair_color: tuple[float, float, float, float] | None = (0.14, 0.09, 0.06, 1.0),
    face_png: Path | None = None,
    prop: str | None = None,
) -> dict:
    """Create a Roblox-style articulated character rig facing -Y (toward camera at -Y looking +Y)."""
    root = bpy.data.objects.new(f"{name}_root", None)
    bpy.context.collection.objects.link(root)
    root.location = location
    root.rotation_euler = (0.0, 0.0, rot_z)
    root.scale = (scale, scale, scale)

    m_skin = make_mat(f"{name}_skin", skin, roughness=0.4)
    m_shirt = make_mat(f"{name}_shirt", shirt, roughness=0.55)
    m_pants = make_mat(f"{name}_pants", pants, roughness=0.6)
    m_shoe = make_mat(f"{name}_shoe", (0.12, 0.09, 0.08, 1.0), roughness=0.5)
    m_gold = make_mat("Gold_Metal", (0.95, 0.76, 0.22, 1.0), roughness=0.22, metallic=0.85)
    m_dark = make_mat("Dark_Trim", (0.08, 0.06, 0.05, 1.0), roughness=0.5)

    # Legs (pivots at hip z=0.85)
    leg_l, _ = _part_with_pivot(f"{name}_legL", (0.38, 0.38, 0.85), (-0.21, 0.0, 0.85), (0.0, 0.0, -0.425), m_pants, root, bevel=0.03)
    leg_r, _ = _part_with_pivot(f"{name}_legR", (0.38, 0.38, 0.85), (0.21, 0.0, 0.85), (0.0, 0.0, -0.425), m_pants, root, bevel=0.03)
    _bevel_box(f"{name}_shoeL", (0.40, 0.44, 0.16), (0.0, -0.02, -0.78), m_shoe, bevel=0.02, parent=leg_l)
    _bevel_box(f"{name}_shoeR", (0.40, 0.44, 0.16), (0.0, -0.02, -0.78), m_shoe, bevel=0.02, parent=leg_r)

    # Torso (z=0.85..1.75)
    torso_piv = bpy.data.objects.new(f"{name}_torso_piv", None)
    bpy.context.collection.objects.link(torso_piv)
    torso_piv.location = (0.0, 0.0, 0.85)
    torso_piv.parent = root
    _bevel_box(f"{name}_torso", (0.84, 0.44, 0.90), (0.0, 0.0, 0.45), m_shirt, bevel=0.04, parent=torso_piv)

    if gold_chain:
        # Crisp waistcoat lapel & gold medallion (Mayor look)
        m_vest = make_mat(f"{name}_vest", (0.55, 0.28, 0.16, 1.0), roughness=0.5)
        _bevel_box(f"{name}_vest", (0.44, 0.46, 0.62), (0.0, -0.01, 0.44), m_vest, bevel=0.02, parent=torso_piv)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.10, depth=0.05, location=(0.0, -0.25, 0.56), rotation=(math.pi / 2, 0.0, 0.0))
        med = bpy.context.active_object
        med.name = f"{name}_medallion"
        med.data.materials.append(m_gold)
        med.parent = torso_piv
        # Bow tie
        _bevel_box(f"{name}_bowtie", (0.22, 0.06, 0.09), (0.0, -0.24, 0.78), m_dark, bevel=0.01, parent=torso_piv)

    # Arms (pivots at shoulders z=0.82 relative to torso_piv)
    arm_l, _ = _part_with_pivot(f"{name}_armL", (0.34, 0.34, 0.84), (-0.60, 0.0, 0.82), (0.0, 0.0, -0.36), m_shirt, torso_piv, bevel=0.03)
    arm_r, _ = _part_with_pivot(f"{name}_armR", (0.34, 0.34, 0.84), (0.60, 0.0, 0.82), (0.0, 0.0, -0.36), m_shirt, torso_piv, bevel=0.03)
    _bevel_box(f"{name}_handL", (0.32, 0.32, 0.22), (0.0, 0.0, -0.74), m_skin, bevel=0.03, parent=arm_l)
    _bevel_box(f"{name}_handR", (0.32, 0.32, 0.22), (0.0, 0.0, -0.74), m_skin, bevel=0.03, parent=arm_r)

    # Head (pivot at neck z=0.92 relative to torso_piv)
    head_piv = bpy.data.objects.new(f"{name}_head_piv", None)
    bpy.context.collection.objects.link(head_piv)
    head_piv.location = (0.0, 0.0, 0.92)
    head_piv.parent = torso_piv
    head = _bevel_box(f"{name}_head", (0.58, 0.54, 0.58), (0.0, 0.0, 0.30), m_skin, bevel=0.11, parent=head_piv)

    # Front face decal plane (crisp painted eyes & mouth!)
    if face_png and face_png.exists():
        bpy.ops.mesh.primitive_plane_add(size=0.46, location=(0.0, -0.275, 0.29), rotation=(math.pi / 2, 0.0, 0.0))
        fp = bpy.context.active_object
        fp.name = f"{name}_face"
        fp.data.materials.append(make_face_material(f"{name}_facemat", face_png, skin))
        fp.parent = head_piv
    else:
        # Procedural crisp eyes + mouth fallback
        for sx in (-0.11, 0.11):
            bpy.ops.mesh.primitive_cylinder_add(radius=0.042, depth=0.04, location=(sx, -0.27, 0.34), rotation=(math.pi / 2, 0.0, 0.0))
            eye = bpy.context.active_object
            eye.data.materials.append(m_dark)
            eye.parent = head_piv
        _bevel_box(f"{name}_mouth", (0.18, 0.04, 0.05), (0.0, -0.27, 0.19), m_dark, bevel=0.01, parent=head_piv)

    if mustache:
        m_stache = make_mat(f"{name}_stache", (0.24, 0.13, 0.07, 1.0), roughness=0.65)
        _bevel_box(f"{name}_stache_c", (0.48, 0.09, 0.11), (0.0, -0.29, 0.22), m_stache, bevel=0.03, parent=head_piv)
        for sx in (-0.26, 0.26):
            _bevel_box(f"{name}_stache_{sx}", (0.14, 0.08, 0.12), (sx, -0.28, 0.27), m_stache, bevel=0.03, parent=head_piv)

    if hat == "tophat":
        m_hat = make_mat("TopHat_Brown", (0.30, 0.18, 0.11, 1.0), roughness=0.55)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.44, depth=0.07, location=(0.0, 0.0, 0.58))
        brim = bpy.context.active_object; brim.data.materials.append(m_hat); brim.parent = head_piv
        bpy.ops.mesh.primitive_cylinder_add(radius=0.31, depth=0.46, location=(0.0, 0.0, 0.83))
        crown = bpy.context.active_object; crown.data.materials.append(m_hat); crown.parent = head_piv
        bpy.ops.mesh.primitive_cylinder_add(radius=0.32, depth=0.09, location=(0.0, 0.0, 0.66))
        band = bpy.context.active_object; band.data.materials.append(m_dark); band.parent = head_piv
        _bevel_box(f"{name}_buckle", (0.14, 0.05, 0.11), (0.0, -0.32, 0.66), m_gold, bevel=0.01, parent=head_piv)
    elif hair_color is not None:
        m_hair = make_mat(f"{name}_hair", hair_color, roughness=0.7)
        _bevel_box(f"{name}_hair_top", (0.62, 0.58, 0.16), (0.0, 0.02, 0.58), m_hair, bevel=0.05, parent=head_piv)
        _bevel_box(f"{name}_hair_back", (0.62, 0.14, 0.44), (0.0, 0.24, 0.36), m_hair, bevel=0.04, parent=head_piv)

    # Optional handheld prop attached to right hand
    if prop == "phone":
        m_phone = make_mat("Phone_Body", (0.08, 0.09, 0.12, 1.0), roughness=0.2, metallic=0.6)
        m_screen = make_mat("Phone_Glow", (0.28, 0.78, 1.0, 1.0), roughness=0.1)
        bsdf = m_screen.node_tree.nodes.get("Principled BSDF")
        if bsdf and "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (0.35, 0.82, 1.0, 1.0)
            bsdf.inputs["Emission Strength"].default_value = 3.5
        _bevel_box(f"{name}_phone", (0.18, 0.04, 0.32), (0.0, -0.18, -0.78), m_phone, bevel=0.01, parent=arm_r)
        _bevel_box(f"{name}_screen", (0.15, 0.045, 0.27), (0.0, -0.185, -0.78), m_screen, bevel=0.005, parent=arm_r)
    elif prop == "rake":
        m_yel = make_mat("Rake_Yellow", (0.98, 0.82, 0.12, 1.0), roughness=0.35)
        m_steel = make_mat("Rake_Steel", (0.72, 0.75, 0.80, 1.0), roughness=0.25, metallic=0.85)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.045, depth=2.6, location=(0.0, -0.22, -0.15), rotation=(0.18, 0.22, 0.0))
        handle = bpy.context.active_object; handle.data.materials.append(m_yel); handle.parent = arm_r
        _bevel_box(f"{name}_rakebar", (0.78, 0.08, 0.09), (0.28, -0.42, 1.10), m_yel, bevel=0.02, parent=arm_r)
        for ti in range(-3, 4):
            _bevel_box(f"{name}_tine_{ti}", (0.03, 0.04, 0.20), (0.28 + ti * 0.11, -0.44, 1.22), m_steel, bevel=0.005, parent=arm_r)

    return {
        "root": root,
        "torso": torso_piv,
        "head": head_piv,
        "arm_l": arm_l,
        "arm_r": arm_r,
        "leg_l": leg_l,
        "leg_r": leg_r,
    }


def kf_rot(obj, frame: int, euler_xyz: tuple[float, float, float]):
    obj.rotation_euler = Euler(euler_xyz, "XYZ")
    obj.keyframe_insert(data_path="rotation_euler", frame=frame)


def kf_loc(obj, frame: int, loc: tuple[float, float, float]):
    obj.location = loc
    obj.keyframe_insert(data_path="location", frame=frame)


def anim_talk_gesture(rig: dict, f0: int, f1: int, wave_arm: str = "arm_l"):
    """Expressive talking bounce + head nods + waving/pointing arm."""
    step = 8
    for f in range(f0, f1 + 1, step):
        u = (f - f0) / max(1, f1 - f0)
        nod = 0.14 * math.sin(f * 0.38)
        turn = 0.22 * math.sin(f * 0.19)
        kf_rot(rig["head"], f, (nod, 0.0, turn))
        kf_rot(rig["torso"], f, (0.04 * math.sin(f * 0.35), 0.0, 0.08 * math.sin(f * 0.17)))
        arm = rig[wave_arm]
        other = rig["arm_r" if wave_arm == "arm_l" else "arm_l"]
        kf_rot(arm, f, (-2.15 + 0.35 * math.sin(f * 0.42), 0.0, 0.25 if wave_arm == "arm_l" else -0.25))
        kf_rot(other, f, (-0.35 + 0.25 * math.cos(f * 0.32), 0.0, 0.0))


def anim_walk(rig: dict, p0: tuple[float, float, float], p1: tuple[float, float, float], f0: int, f1: int):
    """Smooth walking cycle with swinging arms, legs, and step bob."""
    step = 6
    for f in range(f0, f1 + 1, step):
        u = (f - f0) / max(1, f1 - f0)
        x = p0[0] + (p1[0] - p0[0]) * u
        y = p0[1] + (p1[1] - p0[1]) * u
        z = p0[2] + (p1[2] - p0[2]) * u + 0.07 * abs(math.sin(f * 0.45))
        kf_loc(rig["root"], f, (x, y, z))
        swing = 0.65 * math.sin(f * 0.45)
        kf_rot(rig["leg_l"], f, (swing, 0.0, 0.0))
        kf_rot(rig["leg_r"], f, (-swing, 0.0, 0.0))
        kf_rot(rig["arm_l"], f, (-swing * 0.75, 0.0, 0.0))
        kf_rot(rig["arm_r"], f, (swing * 0.75, 0.0, 0.0))


def anim_check_phone(rig: dict, f0: int, f1: int):
    """Character raises right hand holding glowing phone and looks down in shock."""
    for f in range(f0, f1 + 1, 8):
        kf_rot(rig["arm_r"], f, (-1.25 + 0.08 * math.sin(f * 0.4), 0.0, -0.25))
        kf_rot(rig["head"], f, (0.35 + 0.06 * math.sin(f * 0.35), 0.0, 0.12))
        kf_rot(rig["arm_l"], f, (-0.5 + 0.15 * math.sin(f * 0.5), 0.0, 0.15))
