"""Label the five rendered camera views with per-object 2D bounding boxes.

Run with Blender after build_scene.py has produced models/scene.blend
(the tagging below relies on the detection_class/instance_id custom
properties that build_scene.py sets on chair, table and TV root objects):

    blender -b rooms/room_001/runs/run_004/models/scene.blend \
        --python rooms/room_001/runs/run_004/label_views.py

Writes one JSON file per view plus a combined labels.json into
rooms/room_001/runs/run_004/labels/.
"""
import bpy, json, os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

RUN_DIR = os.path.dirname(os.path.abspath(__file__))
LABELS_DIR = os.path.join(RUN_DIR, 'labels')
os.makedirs(LABELS_DIR, exist_ok=True)

scene = bpy.context.scene
width = scene.render.resolution_x
height = scene.render.resolution_y


def mesh_descendants(obj):
    found = []
    for child in obj.children:
        if child.type == 'MESH':
            found.append(child)
        found.extend(mesh_descendants(child))
    return found


def world_corners(mesh_obj):
    return [mesh_obj.matrix_world @ Vector(c) for c in mesh_obj.bound_box]


def project_bbox(cam_obj, points):
    us, vs = [], []
    for p in points:
        co = world_to_camera_view(scene, cam_obj, p)
        if co.z <= 0:
            continue  # behind the camera
        us.append(co.x)
        vs.append(co.y)
    if not us:
        return None
    u_min, u_max = min(us), max(us)
    v_min, v_max = min(vs), max(vs)
    if u_max <= 0 or u_min >= 1 or v_max <= 0 or v_min >= 1:
        return None  # entirely outside the frame
    u_min, u_max = max(u_min, 0.0), min(u_max, 1.0)
    v_min, v_max = max(v_min, 0.0), min(v_max, 1.0)
    x_min, x_max = u_min * width, u_max * width
    # Blender's v=0 is the bottom of the frame; image rows count from the top.
    y_min, y_max = (1 - v_max) * height, (1 - v_min) * height
    return {
        'bbox_px': [round(x_min, 1), round(y_min, 1), round(x_max, 1), round(y_max, 1)],
        'bbox_normalized': [round(u_min, 4), round(1 - v_max, 4), round(u_max, 4), round(1 - v_min, 4)],
    }


tagged_roots = [o for o in scene.objects if 'detection_class' in o.keys()]
cameras = sorted((o for o in scene.objects if o.type == 'CAMERA'), key=lambda o: o.name)

all_labels = []
for cam_obj in cameras:
    view_num = cam_obj.name.split(' ')[0]  # e.g. '01' from '01 Dining toward kitchen'
    image_name = 'view_%s.png' % view_num

    detections = []
    for root in tagged_roots:
        meshes = mesh_descendants(root)
        if not meshes:
            continue
        points = [p for m in meshes for p in world_corners(m)]
        result = project_bbox(cam_obj, points)
        if result is None:
            continue
        detections.append({
            'class': root['detection_class'],
            'instance_id': root['instance_id'],
            **result,
        })

    label = {
        'image': 'renders/%s' % image_name,
        'camera': {
            'name': cam_obj.name,
            'location': [round(v, 4) for v in cam_obj.location],
            'rotation_euler': [round(v, 4) for v in cam_obj.rotation_euler],
            'lens_mm': cam_obj.data.lens,
            'sensor_width_mm': cam_obj.data.sensor_width,
            'clip_start': cam_obj.data.clip_start,
        },
        'resolution': [width, height],
        'detections': detections,
    }
    all_labels.append(label)

    with open(os.path.join(LABELS_DIR, 'view_%s.json' % view_num), 'w') as f:
        json.dump(label, f, indent=2, ensure_ascii=False)

with open(os.path.join(LABELS_DIR, 'labels.json'), 'w') as f:
    json.dump(all_labels, f, indent=2, ensure_ascii=False)

print('Wrote labels for %d views to %s' % (len(all_labels), LABELS_DIR))
