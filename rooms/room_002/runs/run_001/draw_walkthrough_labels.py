"""Draw detection bounding boxes onto the walkthrough frames.

Run with plain python3 (NOT Blender) after walkthrough_render.py has produced
walkthrough/frames/*.png and walkthrough/labels/frame_*.json:

    pip install pillow   # if not already available
    python3 rooms/room_001/runs/run_001/draw_walkthrough_labels.py

Writes annotated copies into walkthrough/frames_labeled/. Assemble those into
a GIF the same way as the plain frames, e.g.:

    cd rooms/room_001/runs/run_001/walkthrough
    ffmpeg -framerate 12 -i frames_labeled/frame_%03d.png \
        -vf "fps=12,scale=480:-1:flags=lanczos,split[s0][s1];[s0]palettegen=max_colors=128[p];[s1][p]paletteuse=dither=bayer" \
        -loop 0 walkthrough_labeled.gif
"""
import json, os
from PIL import Image, ImageDraw, ImageFont

RUN_DIR = os.path.dirname(os.path.abspath(__file__))
WALK_DIR = os.path.join(RUN_DIR, 'walkthrough')
FRAMES_DIR = os.path.join(WALK_DIR, 'frames')
LABELS_DIR = os.path.join(WALK_DIR, 'labels')
OUT_DIR = os.path.join(WALK_DIR, 'frames_labeled')
os.makedirs(OUT_DIR, exist_ok=True)

CLASS_COLORS = {}
PALETTE = [
    (230, 25, 75), (60, 180, 75), (255, 225, 25), (0, 130, 200), (245, 130, 48),
    (145, 30, 180), (70, 240, 240), (240, 50, 230), (210, 245, 60), (0, 128, 128),
]

def color_for(cls):
    if cls not in CLASS_COLORS:
        CLASS_COLORS[cls] = PALETTE[len(CLASS_COLORS) % len(PALETTE)]
    return CLASS_COLORS[cls]

try:
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 14)
except Exception:
    font = ImageFont.load_default()

label_files = sorted(f for f in os.listdir(LABELS_DIR) if f.endswith('.json'))
for label_file in label_files:
    with open(os.path.join(LABELS_DIR, label_file)) as f:
        label = json.load(f)
    frame_name = os.path.basename(label['image'])
    img = Image.open(os.path.join(FRAMES_DIR, frame_name)).convert('RGB')
    draw = ImageDraw.Draw(img)
    for det in label['detections']:
        x0, y0, x1, y1 = det['bbox_px']
        c = color_for(det['class'])
        draw.rectangle([x0, y0, x1, y1], outline=c, width=2)
        text = det['class']
        tw = draw.textlength(text, font=font)
        draw.rectangle([x0, y0 - 16, x0 + tw + 6, y0], fill=c)
        draw.text((x0 + 3, y0 - 15), text, fill='white', font=font)
    img.save(os.path.join(OUT_DIR, frame_name))

print('Wrote %d labeled frames to %s' % (len(label_files), OUT_DIR))
