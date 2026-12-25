"""Blender 3D scene: 'In This Town, Every Time You Check Your Phone, You Age 1 Year' (1080x1920, 30 fps)."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from roblox_rig import anim_check_phone, anim_talk_gesture, anim_walk, create_roblox_char, kf_loc, kf_rot  # noqa: E402
from world_builder import build_village_world, setup_daylight_scene  # noqa: E402


def point_camera_at(cam, target: tuple[float, float, float]):
    direction = Vector(target) - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def set_cam_shot(cam, f0: int, f1: int, loc0, loc1, tgt0, tgt1, lens: float = 38.0):
    """Smooth handheld camera move between two frames; snaps cleanly at f0 via CONSTANT/LINEAR interpolation."""
    cam.data.lens = lens
    cam.data.keyframe_insert(data_path="lens", frame=f0)
    for idx, (f, loc, tgt) in enumerate(((f0, loc0, tgt0), (f1, loc1, tgt1))):
        cam.location = loc
        point_camera_at(cam, tgt)
        cam.keyframe_insert(data_path="location", frame=f)
        cam.keyframe_insert(data_path="rotation_euler", frame=f)


def main():
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    cfg = json.loads(Path(argv[0]).read_text(encoding="utf-8"))
    frames_out = Path(cfg["frames_out"])
    frames_out.mkdir(parents=True, exist_ok=True)
    frames_total = int(cfg["frames"])
    fps = int(cfg.get("fps", 30))
    faces_dir = Path(cfg["faces_dir"])

    scene = setup_daylight_scene(fps=fps, frames=frames_total, res_x=1080, res_y=1920)
    scene.render.filepath = str(frames_out / "f_")
    props = build_village_world()

    # Spin giant clock tower hand dramatically throughout the video
    ch = props["clock_hand"]
    for f in range(1, frames_total + 1, 10):
        kf_rot(ch, f, (0.0, -f * 0.14, 0.0))

    # 1. Mayor on foreground terrace (brown suit, top hat, gold chain, handlebar mustache!)
    mayor = create_roblox_char(
        "Mayor",
        location=(0.6, -2.1, 0.0),
        rot_z=-0.22,
        scale=1.08,
        shirt=(0.30, 0.16, 0.09, 1.0),
        pants=(0.18, 0.11, 0.07, 1.0),
        hat="tophat",
        mustache=True,
        gold_chain=True,
        face_png=faces_dir / "face_mayor.png",
    )
    anim_talk_gesture(mayor, 1, frames_total, wave_arm="arm_l")

    # 2. Hero Villager with glowing smartphone walking & checking phone
    hero = create_roblox_char(
        "Hero",
        location=(-2.4, 1.2, 0.0),
        rot_z=0.35,
        scale=1.0,
        shirt=(0.94, 0.90, 0.78, 1.0),
        pants=(0.20, 0.36, 0.56, 1.0),
        hair_color=(0.14, 0.09, 0.06, 1.0),
        face_png=faces_dir / "face_shock.png",
        prop="phone",
    )
    f_mid = frames_total // 3
    anim_walk(hero, (-2.8, 2.2, 0.0), (-0.6, 0.4, 0.0), 1, f_mid)
    anim_check_phone(hero, f_mid, frames_total)

    # 3. Worker on wooden scaffold with yellow rake (nod to screenshot!)
    worker = create_roblox_char(
        "Worker",
        location=(-1.4, 3.0, 2.7),
        rot_z=0.1,
        scale=1.0,
        shirt=(0.95, 0.92, 0.80, 1.0),
        pants=(0.24, 0.38, 0.54, 1.0),
        hair_color=(0.18, 0.10, 0.06, 1.0),
        face_png=faces_dir / "face_happy.png",
        prop="rake",
    )
    anim_talk_gesture(worker, 1, frames_total, wave_arm="arm_r")

    # 4. Towering Giant peeking over the fortress wall in the background!
    giant = create_roblox_char(
        "Giant",
        location=(-1.8, 17.5, 4.5),
        rot_z=0.15,
        scale=5.2,
        shirt=(0.16, 0.30, 0.62, 1.0),
        pants=(0.18, 0.15, 0.12, 1.0),
        hair_color=(0.12, 0.08, 0.05, 1.0),
        face_png=faces_dir / "face_shock.png",
    )
    anim_talk_gesture(giant, 1, frames_total, wave_arm="arm_r")

    # 5. Crowd of villagers in the town square
    crowd_spots = [
        (2.4, 2.4, -0.4, (0.72, 0.24, 0.20, 1.0)),
        (3.4, 3.6, -0.6, (0.22, 0.48, 0.32, 1.0)),
        (1.6, 4.4, -0.2, (0.24, 0.36, 0.62, 1.0)),
        (-3.6, 4.8, 0.5, (0.78, 0.58, 0.18, 1.0)),
    ]
    for ci, (cx, cy, rz, sh) in enumerate(crowd_spots):
        v = create_roblox_char(
            f"Villager_{ci}",
            location=(cx, cy, 0.0),
            rot_z=rz,
            scale=0.95,
            shirt=sh,
            pants=(0.16, 0.18, 0.24, 1.0),
            face_png=faces_dir / "face_happy.png",
        )
        anim_talk_gesture(v, 1, frames_total, wave_arm="arm_l" if ci % 2 == 0 else "arm_r")

    # Camera with 6 dynamic story cuts!
    bpy.ops.object.camera_add(location=(0.2, -5.6, 2.0))
    cam = bpy.context.active_object
    scene.camera = cam

    cuts = [
        # Shot 1: Mayor gesturing on terrace with village + Giant + Clock Tower behind!
        (1, int(frames_total * 0.20), (0.3, -5.8, 1.95), (0.5, -5.2, 2.05), (0.4, 2.0, 2.2), (0.3, 2.0, 2.3), 34.0),
        # Shot 2: Hero walking & checking glowing phone close-up
        (int(frames_total * 0.20) + 1, int(frames_total * 0.40), (-2.6, -2.2, 1.85), (-1.4, -1.7, 1.75), (-1.4, 0.8, 1.35), (-0.7, 0.4, 1.30), 42.0),
        # Shot 3: Dramatic upward angle at Giant Clock Tower & Giant over the wall!
        (int(frames_total * 0.40) + 1, int(frames_total * 0.58), (0.4, 1.0, 2.2), (0.8, 2.4, 2.6), (1.2, 14.0, 12.2), (1.0, 14.0, 13.0), 28.0),
        # Shot 4: Hero staring in shock at phone (tight punch-in)
        (int(frames_total * 0.58) + 1, int(frames_total * 0.74), (-0.9, -1.6, 1.65), (-0.75, -1.25, 1.62), (-0.6, 0.4, 1.48), (-0.6, 0.4, 1.50), 50.0),
        # Shot 5: Worker on wooden scaffold with yellow rake & Giant looming behind!
        (int(frames_total * 0.74) + 1, int(frames_total * 0.88), (-1.6, -1.4, 4.1), (-1.3, -0.9, 4.2), (-1.4, 4.0, 4.6), (-1.5, 4.0, 4.8), 36.0),
        # Shot 6: Heroic pull-back across Mayor, plaza, and Giant
        (int(frames_total * 0.88) + 1, frames_total, (0.4, -5.4, 2.0), (1.2, -7.0, 2.8), (0.2, 3.0, 2.4), (0.0, 4.0, 3.2), 32.0),
    ]
    for f0, f1, l0, l1, t0, t1, lens in cuts:
        if f0 <= f1:
            set_cam_shot(cam, f0, f1, l0, l1, t0, t1, lens=lens)

    # Make camera cuts crisp (compatible with Blender 4.x and 5.x slotted actions)
    if cam.animation_data and cam.animation_data.action:
        act = cam.animation_data.action
        fcurves = getattr(act, "fcurves", None)
        if fcurves is None and hasattr(act, "layers"):
            fcurves = [fc for ly in act.layers for st in ly.strips for cb in st.channelbags for fc in cb.fcurves]
        if fcurves:
            cut_ends = {c[1] for c in cuts[:-1]}
            for fcurve in fcurves:
                for kp in fcurve.keyframe_points:
                    kp.interpolation = "LINEAR"
                    if int(round(kp.co.x)) in cut_ends:
                        kp.interpolation = "CONSTANT"

    bpy.ops.render.render(animation=True)
    print("BLENDER RENDER COMPLETE:", frames_out, flush=True)


if __name__ == "__main__":
    main()
