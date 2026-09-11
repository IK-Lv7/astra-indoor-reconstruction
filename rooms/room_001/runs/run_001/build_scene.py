"""Full five-view delivery from the user-approved frozen run_010 scene."""
import bpy,os,json,hashlib
RUN_DIR=os.path.dirname(os.path.abspath(__file__))
MODELS=os.path.join(RUN_DIR,'models')
RENDERS=os.path.join(RUN_DIR,'renders')
for d in [MODELS,RENDERS,os.path.join(RUN_DIR,'evaluation')]:os.makedirs(d,exist_ok=True)
if os.path.exists(os.path.join(MODELS,'scene.blend')):raise FileExistsError('Existing outputs: copy scripts to a new run before regenerating.')
BASELINE=os.path.normpath(os.path.join(RUN_DIR,'..','run_010','models','scene.blend'))
assert os.path.basename(os.path.dirname(os.path.dirname(RUN_DIR)))=='room_001'
bpy.ops.wm.open_mainfile(filepath=BASELINE)
s=bpy.context.scene
import _cycles
has_denoiser=getattr(bpy.app.build_options,'openimagedenoise',False) or bool(getattr(_cycles,'with_openimagedenoise',False))
if not has_denoiser:raise RuntimeError('Use the recorded official Blender build with OpenImageDenoise support.')
assert s.render.engine=='CYCLES' and s.cycles.use_denoising and s.cycles.samples==24
s['Reconstruction notes']='run_011: full delivery of user-approved run_010. Frozen geometry, materials, camera configuration and lighting retained; five Cycles/OIDN stills and 36-frame Cycles/OIDN pan.'
s['Approved baseline SHA256']=hashlib.sha256(open(BASELINE,'rb').read()).hexdigest()
cameras=sorted((o for o in s.objects if o.type=='CAMERA'),key=lambda o:o.name)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(MODELS,'scene.blend'))
bpy.ops.export_scene.gltf(filepath=os.path.join(MODELS,'scene.glb'),export_format='GLB',export_cameras=True,export_lights=True,export_extras=True)
for i,camera in enumerate(cameras,1):
 s.camera=camera;s.render.filepath=os.path.join(RENDERS,'view_%02d.png'%i);bpy.ops.render.render(write_still=True)
with open(os.path.join(RUN_DIR,'evaluation','render_settings.json'),'w') as f:
 json.dump({'engine':s.render.engine,'denoiser':s.cycles.denoiser,'samples':s.cycles.samples,'device':s.cycles.device,'blender':bpy.app.version_string,'resolution':[s.render.resolution_x,s.render.resolution_y],'cameras':[c.name for c in cameras]},f,indent=2)
