"""Render a 360-degree pan from a fixed point inside the room.

The five hand-placed cameras in scene.blend each show one static view;
this instead demonstrates that the reconstruction can be looked at in
any direction, not just the angles the reference photos happened to
cover. Run against the already-built scene:

    blender -b rooms/room_001/runs/run_004/models/scene.blend \
        --python rooms/room_001/runs/run_004/orbit_render.py

Writes N_FRAMES PNGs into orbit/frames/, plus a per-frame detection-label
JSON (same bbox projection as label_views.py) into orbit/labels/ and a
combined orbit/labels.json. Assemble the plain frames into a GIF
afterwards, e.g. with ffmpeg:

    cd rooms/room_001/runs/run_004/orbit
    ffmpeg -framerate 12 -i frames/frame_%03d.png \
        -vf "fps=12,scale=640:-1:flags=lanczos,split[s0][s1];[s0]palettegen[p];[s1][p]paletteuse" \
        -loop 0 orbit.gif

To get a GIF with the detection boxes drawn on it, run
draw_orbit_labels.py afterwards (plain python3 + Pillow, not Blender)
to produce orbit/frames_labeled/, then assemble that directory the
same way into orbit_labeled.gif.
"""
import bpy, json, math, os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

RUN_DIR = os.path.dirname(os.path.abspath(__file__))
FRAMES_DIR = os.path.join(RUN_DIR, 'walkthrough', 'frames')
LABELS_DIR = os.path.join(RUN_DIR, 'walkthrough', 'labels')
os.makedirs(FRAMES_DIR, exist_ok=True)
os.makedirs(LABELS_DIR, exist_ok=True)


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

N_FRAMES = 36
# Estimated 4.8 x 4.6 m floor plan. Clear cross-aisle between bed feet
# at Y=2.5 and desk/chair fronts at Y=3.6.
LOCATION = Vector((2.40, 3.15, 1.6))
LOOK_DROP = 0.15
# Poster faces the headboard and window diagonally from the clear aisle.
START_YAW = math.radians(-90)

scene = bpy.context.scene
# Generic opt-in: retain an approved scene renderer, including Cycles/OIDN.
# Projection, geometry, camera path and file layout are unchanged.
import sys
if '--keep-scene-engine' in sys.argv:
    if scene.render.engine=='CYCLES':
        import _cycles
        has_denoiser=getattr(bpy.app.build_options,'openimagedenoise',False) or bool(getattr(_cycles,'with_openimagedenoise',False))
        scene.cycles.use_denoising=has_denoiser
        scene.cycles.samples=24 if has_denoiser else 64
        if not has_denoiser:raise RuntimeError('Approved Cycles pan requires OpenImageDenoise.')
else:
    # EEVEE is rasterized (no Monte Carlo noise), which matters a lot for a
    # GIF: Cycles without a denoiser (common on distro-packaged Blender)
    # produces heavy grain that both looks bad and bloats the GIF's palette.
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
cam_obj.location = LOCATION
scene.camera = cam_obj

width, height = scene.render.resolution_x, scene.render.resolution_y
tagged_roots = [o for o in scene.objects if 'detection_class' in o.keys()]
all_labels = []

for i in range(N_FRAMES):
    t=i/N_FRAMES
    # Smooth lateral dolly through the clear cross-aisle, looking toward beds.
    location=Vector((1.05+2.70*(.5-.5*math.cos(2*math.pi*t)),3.14,1.6))
    target=Vector((2.4+.45*math.sin(2*math.pi*t),.55,1.18))
    cam_obj.location=location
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

print('Wrote %d orbit frames and labels to %s' % (N_FRAMES, os.path.dirname(FRAMES_DIR)))
