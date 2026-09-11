"""Render a walkthrough demo that dollies down the room's clear aisle while
looking around, instead of only panning in place like orbit_render.py.

The aisle runs along Y at X=1.0, between the dresser front (X~0.675) and
bed foot (X~1.30) -- see room.yaml's dimensions.notes. The camera moves
from near the window (Y~0.4) to near the rear wall (Y~3.1) and back
(ping-pong loop), while its look-at target sweeps side to side so the
bed and dresser walls both come into view during the walk, not just
whatever is straight ahead.

Run against the already-built scene:

    blender -b rooms/room_001/runs/run_001/models/scene.blend \
        --python rooms/room_001/runs/run_001/walkthrough_render.py

Writes N_FRAMES PNGs into walkthrough/frames/, plus per-frame detection
labels (same approach as orbit_render.py) into walkthrough/labels/ and a
combined walkthrough/labels.json. Assemble into a GIF the same way as
orbit_render.py's frames, e.g.:

    cd rooms/room_001/runs/run_001/walkthrough
    ffmpeg -framerate 12 -i frames/frame_%03d.png \
        -vf "fps=12,scale=640:-1:flags=lanczos,split[s0][s1];[s0]palettegen=max_colors=128[p];[s1][p]paletteuse=dither=bayer" \
        -loop 0 walkthrough.gif
"""
import bpy, json, math, os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

RUN_DIR = os.path.dirname(os.path.abspath(__file__))
FRAMES_DIR = os.path.join(RUN_DIR, 'walkthrough', 'frames')
LABELS_DIR = os.path.join(RUN_DIR, 'walkthrough', 'labels')
os.makedirs(FRAMES_DIR, exist_ok=True)
os.makedirs(LABELS_DIR, exist_ok=True)

N_FRAMES = 60
AISLE_X = 1.0
Y_MIN, Y_MAX = 0.45, 3.15   # clear of the window wall and rear wall
EYE_Z = 1.6
LOOK_Z = 1.05
LATERAL_MIN, LATERAL_MAX = 0.7, 2.9   # sweep toward dresser side / bed side
LATERAL_CYCLES = 2.5   # how many side-to-side sweeps per full there-and-back loop
LOOK_AHEAD = 2.2   # how far ahead (in Y) the look target sits -- far enough


def mesh_descendants(obj):
    found = []
    for child in obj.children:
        if child.type == 'MESH':
            found.append(child)
        found.extend(mesh_descendants(child))
    return found


def world_corners(mesh_obj):
    return [mesh_obj.matrix_world @ Vector(c) for c in mesh_obj.bound_box]


def project_bbox(scene, cam_obj, points, width, height):
    us, vs = [], []
    for p in points:
        co = world_to_camera_view(scene, cam_obj, p)
        if co.z <= 0:
            continue
        us.append(co.x)
        vs.append(co.y)
    if not us:
        return None
    u_min, u_max = min(us), max(us)
    v_min, v_max = min(vs), max(vs)
    if u_max <= 0 or u_min >= 1 or v_max <= 0 or v_min >= 1:
        return None
    u_min, u_max = max(u_min, 0.0), min(u_max, 1.0)
    v_min, v_max = max(v_min, 0.0), min(v_max, 1.0)
    x_min, x_max = u_min * width, u_max * width
    y_min, y_max = (1 - v_max) * height, (1 - v_min) * height
    return {'bbox_px': [round(x_min, 1), round(y_min, 1), round(x_max, 1), round(y_max, 1)]}


scene = bpy.context.scene
engine_ids = {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items}
if 'BLENDER_EEVEE_NEXT' in engine_ids:
    scene.render.engine = 'BLENDER_EEVEE_NEXT'
elif 'BLENDER_EEVEE' in engine_ids:
    scene.render.engine = 'BLENDER_EEVEE'
else:
    scene.render.engine = 'CYCLES'
    has_denoiser = getattr(bpy.app.build_options, 'openimagedenoise', False)
    scene.cycles.samples = 24 if has_denoiser else 64
    scene.cycles.use_denoising = has_denoiser
scene.render.resolution_x = 640
scene.render.resolution_y = 480
scene.render.resolution_percentage = 100

cam_data = bpy.data.cameras.new('Walkthrough camera')
cam_data.lens = 24
cam_data.clip_start = 0.04
cam_obj = bpy.data.objects.new('Walkthrough camera', cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

width, height = scene.render.resolution_x, scene.render.resolution_y
tagged_roots = [o for o in scene.objects if 'detection_class' in o.keys()]
all_labels = []

for i in range(N_FRAMES):
    t = i / N_FRAMES
    # There-and-back ping-pong along the aisle: 0 -> 1 -> 0 over one loop.
    ping = 0.5 - 0.5 * math.cos(2 * math.pi * t)
    y = Y_MIN + (Y_MAX - Y_MIN) * ping
    location = Vector((AISLE_X, y, EYE_Z))

    lateral = 0.5 + 0.5 * math.sin(2 * math.pi * LATERAL_CYCLES * t)
    look_x = LATERAL_MIN + (LATERAL_MAX - LATERAL_MIN) * lateral
    moving_forward = t < 0.5   # first half of the loop walks Y_MIN->Y_MAX, second half returns
    look_y = max(Y_MIN, min(Y_MAX, y + LOOK_AHEAD if moving_forward else y - LOOK_AHEAD))
    target = Vector((look_x, look_y, LOOK_Z))

    cam_obj.location = location
    direction = target - location
    cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()

    scene.render.filepath = os.path.join(FRAMES_DIR, 'frame_%03d.png' % i)
    bpy.ops.render.render(write_still=True)

    bpy.context.view_layer.update()
    detections = []
    for root in tagged_roots:
        meshes = mesh_descendants(root)
        if not meshes:
            continue
        points = [p for m in meshes for p in world_corners(m)]
        result = project_bbox(scene, cam_obj, points, width, height)
        if result is None:
            continue
        detections.append({'class': root['detection_class'], 'instance_id': root['instance_id'], **result})
    frame_label = {'image': 'frames/frame_%03d.png' % i, 'resolution': [width, height], 'detections': detections}
    all_labels.append(frame_label)
    with open(os.path.join(LABELS_DIR, 'frame_%03d.json' % i), 'w') as f:
        json.dump(frame_label, f, indent=2, ensure_ascii=False)

with open(os.path.join(RUN_DIR, 'walkthrough', 'labels.json'), 'w') as f:
    json.dump(all_labels, f, indent=2, ensure_ascii=False)

print('Wrote %d walkthrough frames and labels to %s' % (N_FRAMES, os.path.dirname(FRAMES_DIR)))
