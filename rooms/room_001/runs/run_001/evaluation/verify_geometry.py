import bpy,json,hashlib,struct
from pathlib import Path
RUN_DIR=Path(__file__).resolve().parent.parent
base=RUN_DIR.parent
def snapshot(path):
 bpy.ops.wm.open_mainfile(filepath=str(path));bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get();result={}
 for o in bpy.context.scene.objects:
  d={'type':o.type,'parent':o.parent.name if o.parent else None,'matrix':[round(v,7) for row in o.matrix_world for v in row]}
  if o.type=='MESH':
   d['materials']=[slot.material.name if slot.material else None for slot in o.material_slots]
   m=o.data;h=hashlib.sha256()
   for v in m.vertices:h.update(struct.pack('<3f',*v.co))
   for p in m.polygons:h.update(struct.pack('<I',len(p.vertices)));h.update(struct.pack('<%dI'%len(p.vertices),*p.vertices))
   d['mesh_sha256']=h.hexdigest();d['vertices']=len(m.vertices)
  if o.type=='CAMERA':d['camera']=[o.data.lens,o.data.sensor_width,o.data.clip_start,o.data.clip_end]
  if o.type=='LIGHT':d['light']=[o.data.type,o.data.energy,list(o.data.color),o.data.shadow_soft_size,o.data.specular_factor,o.visible_glossy]
  if 'instance_id' in o:d['instance']=[o['detection_class'],o['instance_id']]
  result[o.name]=d
 return result
old=snapshot(base/'run_010/models/scene.blend');new=snapshot(RUN_DIR/'models/scene.blend')
assert old==new, [k for k in set(old)|set(new) if old.get(k)!=new.get(k)]
report={'baseline':'run_010','result':'PASS','objects':len(new),'mesh_objects':sum(v['type']=='MESH' for v in new.values()),'instances':sum('instance' in v for v in new.values()),'checks':['Object names/types and parent relationships identical','World matrices identical to seven decimal places','Stored mesh vertex coordinates and topology hash identical','Camera intrinsics and light settings identical'],'baseline_snapshot_sha256':hashlib.sha256(json.dumps(old,sort_keys=True).encode()).hexdigest(),'new_snapshot_sha256':hashlib.sha256(json.dumps(new,sort_keys=True).encode()).hexdigest()}
(RUN_DIR/'evaluation/geometry_verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
