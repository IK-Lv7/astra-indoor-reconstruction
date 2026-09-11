from pathlib import Path
from PIL import Image
import json,re,struct
r=Path(__file__).resolve().parent.parent
counts={}
for folder,n in [('renders',5),('orbit/frames',36),('orbit/frames_labeled',36),('walkthrough/frames',36),('walkthrough/frames_labeled',36)]:
 files=list((r/folder).glob('*.png'));assert len(files)==n,(folder,len(files))
 for p in files:
  with Image.open(p) as im:im.load();assert im.size==((960,720) if folder=='renders' else (640,480))
 counts[folder]=len(files)
for f,n in [('labels/labels.json',5),('orbit/labels.json',36),('walkthrough/labels.json',36)]:
 labels=json.loads((r/f).read_text());assert len(labels)==n
 for v in labels:
  w,h=v['resolution']
  for d in v['detections']:
   x0,y0,x1,y1=d['bbox_px'];assert 0<=x0<=x1<=w and 0<=y0<=y1<=h
for folder in ['orbit','walkthrough']:
 for suffix in ['', '_labeled']:
  with Image.open(r/folder/(folder+suffix+'.gif')) as im:assert im.n_frames==36;counts[folder+suffix+'.gif']=im.n_frames
for link in re.findall(r'(?:href|src)="([^"]+)"',(r/'index.html').read_text()):assert (r/link).is_file(),link
raw=(r/'models/scene.glb').read_bytes();assert struct.unpack('<4sII',raw[:12])==(b'glTF',2,len(raw))
(r/'evaluation/output_validation.json').write_text(json.dumps({'status':'pass','counts':counts},indent=2))
print('ALL OUTPUTS PASS')
