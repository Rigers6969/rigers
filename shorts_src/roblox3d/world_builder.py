"""Sunlit 3D Roblox-style European/Surreal Village World Builder for Blender EEVEE."""
from __future__ import annotations

import math
import random

import bpy
from roblox_rig import make_mat


def setup_daylight_scene(fps: int = 30, frames: int = 750, res_x: int = 1080, res_y: int = 1920):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene

    # Pick available EEVEE engine across Blender 4.x and 5.x
    engines = [item.identifier for item in scene.render.bl_rna.properties["engine"].enum_items]
    if "BLENDER_EEVEE_NEXT" in engines:
        scene.render.engine = "BLENDER_EEVEE_NEXT"
    elif "BLENDER_EEVEE" in engines:
        scene.render.engine = "BLENDER_EEVEE"
    else:
        scene.render.engine = engines[0]

    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 75
    scene.render.fps = fps
    scene.frame_start = 1
    scene.frame_end = frames
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 95
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = -0.55

    if hasattr(scene, "eevee"):
        if hasattr(scene.eevee, "taa_render_samples"):
            scene.eevee.taa_render_samples = 6
        if hasattr(scene.eevee, "use_raytracing"):
            scene.eevee.use_raytracing = False
        if hasattr(scene.eevee, "use_gtao"):
            scene.eevee.use_gtao = True

    # Bright sunlit blue sky
    world = bpy.data.worlds.new("VillageSky")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.65
    grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = "LINEAR"
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.45, 0.74, 0.98, 1.0)
    ramp.color_ramp.elements[1].position = 0.65
    ramp.color_ramp.elements[1].color = (0.08, 0.34, 0.88, 1.0)
    texc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0.0, math.pi / 2, 0.0)
    nt.links.new(texc.outputs["Generated"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], grad.inputs["Vector"])
    nt.links.new(grad.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Warm crisp Sunlight + gentle sky fill (rich saturated shadows, zero washout)
    bpy.ops.object.light_add(type="SUN", location=(10.0, -12.0, 18.0), rotation=(0.68, 0.18, 0.55))
    sun = bpy.context.active_object
    sun.data.energy = 2.4
    sun.data.color = (1.0, 0.95, 0.84)
    sun.data.angle = math.radians(1.2)

    bpy.ops.object.light_add(type="AREA", location=(-8.0, -8.0, 10.0), rotation=(0.8, -0.4, -0.6))
    fill = bpy.context.active_object
    fill.data.energy = 40.0
    fill.data.size = 10.0
    fill.data.color = (0.72, 0.86, 1.0)
    return scene


def _box(name, size, loc, mat, rot=(0.0, 0.0, 0.0), bevel=0.02):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel > 0:
        m = o.modifiers.new("Bevel", "BEVEL")
        m.width = bevel
        m.segments = 1
    o.data.materials.append(mat)
    return o


def build_village_world():
    """Builds a sunlit European Roblox-style village square, red-tiled roofs, balcony, stone wall, clock tower & clouds."""
    m_cobble = make_mat("Cobble", (0.58, 0.56, 0.52, 1.0), roughness=0.85)
    m_grass = make_mat("Grass", (0.24, 0.56, 0.22, 1.0), roughness=0.9)
    m_stucco1 = make_mat("Stucco_Cream", (0.94, 0.90, 0.82, 1.0), roughness=0.8)
    m_stucco2 = make_mat("Stucco_Peach", (0.95, 0.84, 0.72, 1.0), roughness=0.8)
    m_roof = make_mat("Roof_Terracotta", (0.74, 0.22, 0.14, 1.0), roughness=0.65)
    m_wood = make_mat("Wood_Warm", (0.44, 0.28, 0.16, 1.0), roughness=0.75)
    m_shutter = make_mat("Shutter_Teal", (0.14, 0.36, 0.40, 1.0), roughness=0.65)
    m_stone = make_mat("Wall_Stone", (0.72, 0.73, 0.75, 1.0), roughness=0.85)
    m_glass = make_mat("Window_Dark", (0.09, 0.13, 0.19, 1.0), roughness=0.15)
    m_gold = make_mat("Clock_Gold", (0.95, 0.78, 0.20, 1.0), roughness=0.25, metallic=0.8)
    m_cloud = make_mat("Cloud_White", (0.98, 0.99, 1.0, 1.0), roughness=0.95)
    m_flower = make_mat("Flower_Yellow", (0.98, 0.82, 0.12, 1.0), roughness=0.6)

    # Plaza floor + rolling green hills
    _box("Plaza_Floor", (44.0, 44.0, 0.4), (0.0, 6.0, -0.2), m_cobble, bevel=0.0)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=18.0, location=(-16.0, 26.0, -6.0))
    hill = bpy.context.active_object; hill.scale = (1.3, 0.9, 0.85); hill.data.materials.append(m_grass)

    # Foreground stone balcony ledge on right (like Mayor shot!)
    _box("Balcony_Wall", (6.5, 0.45, 0.95), (2.2, -1.2, 0.48), m_stucco1, bevel=0.03)
    _box("Balcony_Top", (6.7, 0.58, 0.14), (2.2, -1.2, 1.02), m_stone, bevel=0.02)
    for fx in (0.4, 1.5, 2.6, 3.7):
        bpy.ops.mesh.primitive_ico_sphere_add(radius=0.22, location=(fx, -1.2, 1.18))
        fl = bpy.context.active_object; fl.data.materials.append(m_flower)

    # Village houses along plaza
    house_specs = [
        (-4.8, 3.0, 5.2, 4.4, 5.5, m_stucco1),
        (5.4, 5.5, 5.8, 4.6, 5.2, m_stucco2),
        (0.2, 8.8, 7.6, 4.2, 5.4, m_stucco1),
        (-6.2, 9.8, 5.4, 4.4, 6.0, m_stucco2),
    ]
    for idx, (hx, hy, hw, hd, hh, mat) in enumerate(house_specs):
        _box(f"House_{idx}", (hw, hd, hh), (hx, hy, hh / 2), mat, bevel=0.04)
        # Sloped terracotta roof
        _box(f"RoofF_{idx}", (hw + 0.5, hd * 0.65, 0.32), (hx, hy - hd * 0.22, hh + 0.65), m_roof, rot=(0.48, 0.0, 0.0), bevel=0.02)
        _box(f"RoofB_{idx}", (hw + 0.5, hd * 0.65, 0.32), (hx, hy + hd * 0.22, hh + 0.65), m_roof, rot=(-0.48, 0.0, 0.0), bevel=0.02)
        # Windows + shutters on front (-Y) face
        for wx in (-hw * 0.26, hw * 0.26):
            for wz in (hh * 0.42, hh * 0.74):
                _box(f"Win_{idx}_{wx}_{wz}", (0.85, 0.14, 1.1), (hx + wx, hy - hd / 2 - 0.03, wz), m_glass, bevel=0.01)
                _box(f"ShL_{idx}_{wx}_{wz}", (0.34, 0.10, 1.12), (hx + wx - 0.56, hy - hd / 2 - 0.05, wz), m_shutter, bevel=0.01)
                _box(f"ShR_{idx}_{wx}_{wz}", (0.34, 0.10, 1.12), (hx + wx + 0.56, hy - hd / 2 - 0.05, wz), m_shutter, bevel=0.01)
        # Wooden door
        _box(f"Door_{idx}", (1.05, 0.16, 2.0), (hx, hy - hd / 2 - 0.03, 1.0), m_wood, bevel=0.02)

    # Towering village stone wall behind the houses
    _box("Fortress_Wall", (34.0, 1.6, 11.5), (0.0, 16.0, 5.75), m_stone, bevel=0.06)

    # Giant glowing Town Clock Tower rising above the wall (theme prop!)
    _box("Clock_Tower", (4.8, 4.4, 16.5), (4.2, 13.5, 8.25), m_stucco1, bevel=0.06)
    _box("Clock_Roof", (5.4, 5.0, 1.2), (4.2, 13.5, 17.0), m_roof, bevel=0.05)
    bpy.ops.mesh.primitive_cylinder_add(radius=1.75, depth=0.35, location=(4.2, 11.2, 13.4), rotation=(math.pi / 2, 0.0, 0.0))
    face = bpy.context.active_object; face.name = "Clock_Face"; face.data.materials.append(m_cloud)
    bpy.ops.mesh.primitive_torus_add(major_radius=1.82, minor_radius=0.14, location=(4.2, 11.05, 13.4), rotation=(math.pi / 2, 0.0, 0.0))
    rim = bpy.context.active_object; rim.data.materials.append(m_gold)
    # Animated clock hands
    hand_piv = bpy.data.objects.new("Clock_Hand_Piv", None)
    bpy.context.collection.objects.link(hand_piv)
    hand_piv.location = (4.2, 10.95, 13.4)
    _box("Clock_Hand_Big", (0.16, 0.08, 1.35), (0.0, 0.0, 0.58), m_glass, bevel=0.01).parent = hand_piv

    # Wooden scaffolding platform (for elevated villager shot)
    _box("Scaff_Deck", (3.6, 2.4, 0.18), (-1.4, 3.2, 2.6), m_wood, bevel=0.02)
    for sx in (-3.0, 0.2):
        for sy in (2.1, 4.3):
            _box(f"Scaff_Post_{sx}_{sy}", (0.18, 0.18, 3.8), (sx, sy, 1.9), m_wood, bevel=0.02)

    # Fluffy stylized 3D clouds in the sky
    rnd = random.Random(7)
    for ci in range(7):
        cx = rnd.uniform(-14, 16)
        cy = rnd.uniform(18, 28)
        cz = rnd.uniform(15, 22)
        for bi in range(4):
            bpy.ops.mesh.primitive_ico_sphere_add(
                subdivisions=2,
                radius=rnd.uniform(1.4, 2.5),
                location=(cx + bi * 1.4, cy + rnd.uniform(-0.8, 0.8), cz + rnd.uniform(-0.4, 0.6)),
            )
            cl = bpy.context.active_object
            cl.data.materials.append(m_cloud)

    return {"clock_hand": hand_piv}
