"""Render the classroom plates without anyone in the room: seat view, board view and the camera move between them.
Run:  python render_plates.py -- <clip> [...] [--spp 40]   (clips: seat, board, move)
Frames go to blender/out/frames/<clip>/NNNN.png; existing frames are skipped."""
import sys, os, time, math, bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SPP = int(args[args.index("--spp") + 1]) if "--spp" in args else 40
clips = [a for a in args if not a.startswith("--") and not a.isdigit()]
HERE = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.join(HERE, "out", "frames")

import set_classroom as room
import look_dev
from mathutils import Vector

scene = room.scene
r = scene.render
r.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.use_denoising = True
scene.cycles.samples = SPP
scene.cycles.max_bounces = 8
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"
r.image_settings.file_format = "PNG"
r.use_persistent_data = True
wx = room.wx
look_dev.apply(room)

STAND, STAND_L = room.STAND, room.STAND_LESSON
cd = bpy.data.cameras.new("rig"); cd.sensor_width = 36
cam_ob = room.link(bpy.data.objects.new("rig", cd))


def lerp(a, b, u):
    return tuple(x + (y - x) * u for x, y in zip(a, b))


def ease(u):
    return u * u * (3 - 2 * u)


def set_cam(loc, target, mm, focus):
    cam_ob.data.lens = mm
    l = Vector((wx(loc[0]), loc[1], loc[2])); t = Vector((wx(target[0]), target[1], target[2]))
    cam_ob.location = l
    cam_ob.rotation_euler = (t - l).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_ob
    look_dev.focus_on(cam_ob, (wx(focus[0]), focus[1], 1.5), fstop=2.0)   # same focus spot as the old plates (where the presenter stood)
    bpy.context.view_layer.update()


def render(name, n, setup, w):
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, w * 9 // 16, 100
    d = os.path.join(FRAMES, name); os.makedirs(d, exist_ok=True)
    t0 = time.time()
    for i in range(n):
        p = os.path.join(d, f"{i:04d}.png")
        if os.path.exists(p):
            continue
        setup(i)
        r.filepath = p
        bpy.ops.render.render(write_still=True)
        print(f"{name} {i + 1}/{n}  {time.time() - t0:.0f}s", flush=True)


S, B = room.CAMS["seat"], room.CAMS["board"]
for clip in clips:
    if clip == "seat":
        render("seat", 1, lambda i: set_cam(S["loc"], S["target"], S["mm"], STAND), 960)
    elif clip == "board":
        render("board", 1, lambda i: set_cam(B["loc"], B["target"], B["mm"], STAND_L), 1440)
    elif clip == "move":      # seat -> board over 24 frames (frame 24 is the board view); played backwards for the pull back
        def setup(i):
            u = ease(i / 24.0)
            set_cam(lerp(S["loc"], B["loc"], u), lerp(S["target"], B["target"], u), S["mm"] + (B["mm"] - S["mm"]) * u, lerp(STAND, STAND_L, u))
        render("move", 25, setup, 1440)
