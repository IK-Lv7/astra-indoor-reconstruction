import bpy,json,os
from pathlib import Path
r=Path(__file__).resolve().parent.parent
s=bpy.context.scene
roots=[o for o in s.objects if 'detection_class' in o]
assert len({o['instance_id'] for o in roots})==len(roots)
assert len([o for o in s.objects if o.type=='CAMERA'])==5
assert s.render.engine=='CYCLES' and s.cycles.use_denoising
assert all(o.type=='EMPTY' for o in roots)
report={'objects':len(s.objects),'meshes':sum(o.type=='MESH' for o in s.objects),'instances':len(roots),'classes':sorted(set(o['detection_class'] for o in roots)),'cycles_denoising':s.cycles.use_denoising}
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(r/'models/scene.glb'))
report['glb_import_meshes']=sum(o.type=='MESH' for o in bpy.context.scene.objects)
assert report['glb_import_meshes']==report['meshes']
(r/'evaluation/scene_validation.json').write_text(json.dumps(report,indent=2))
print('SCENE VALIDATION PASS')
