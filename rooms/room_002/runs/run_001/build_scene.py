"""Photo-estimated twin-bed hotel room. All coordinates metres; headboards at Y=0."""
import bpy, math, os, sys, random
from mathutils import Vector
RUN_DIR=os.path.dirname(os.path.abspath(__file__))
MODELS=os.path.join(RUN_DIR,'models'); RENDERS=os.path.join(RUN_DIR,'renders')
os.makedirs(MODELS,exist_ok=True); os.makedirs(RENDERS,exist_ok=True)
assert os.path.basename(os.path.dirname(os.path.dirname(RUN_DIR)))=='room_002'
random.seed(22)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
def mat(name,color,rough=.6,metal=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;return m
def texture(m,scale=10,amount=.12,weave=False):
 n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF');t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=3
 ramp=n.new('ShaderNodeValToRGB');c=m.diffuse_color[:3];ramp.color_ramp.elements[0].color=(*(v*(1-amount) for v in c),1);ramp.color_ramp.elements[1].color=(*(min(1,v*(1+amount)) for v in c),1);l.new(t.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs[0],p.inputs['Base Color'])
 bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.22;bump.inputs['Distance'].default_value=.008;l.new(t.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs[0],p.inputs['Normal'])
 if weave:
  a=n.new('ShaderNodeTexWave');b=n.new('ShaderNodeTexWave');a.bands_direction='X';b.bands_direction='Y'
  for w in (a,b):w.inputs['Scale'].default_value=190
  mix=n.new('ShaderNodeMath');mix.operation='MULTIPLY';l.new(a.outputs['Color'],mix.inputs[0]);l.new(b.outputs['Color'],mix.inputs[1]);l.new(mix.outputs[0],bump.inputs['Height']);bump.inputs['Distance'].default_value=.0015
wall=mat('Warm ivory plaster',(.57,.47,.32));texture(wall,24,.05)
wood=mat('Worn dark reddish walnut',(.115,.038,.018),.38);texture(wood,4,.45)
n=wood.node_tree.nodes;l=wood.node_tree.links;t=next(n for n in n if n.type=='TEX_NOISE');coord=n.new('ShaderNodeTexCoord');mapping=n.new('ShaderNodeVectorMath');mapping.operation='MULTIPLY';mapping.inputs[1].default_value=(5,5,.18);l.new(coord.outputs['Generated'],mapping.inputs[0]);l.new(mapping.outputs[0],t.inputs['Vector'])
white=mat('Ivory woven cotton',(.78,.73,.61),.88);texture(white,40,.055,True)
trim=mat('Sheet border embroidery',(.55,.51,.42),.95)
carpet=mat('Olive brown carpet',(.12,.10,.067),.98);texture(carpet,220,.28)
stone=mat('Cream cracked stone accent',(.70,.62,.49),.84)
n=stone.node_tree.nodes;l=stone.node_tree.links;p=n.get('Principled BSDF');v=n.new('ShaderNodeTexVoronoi');v.feature='DISTANCE_TO_EDGE';v.inputs['Scale'].default_value=7;r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.003;r.color_ramp.elements[0].color=(.18,.12,.07,1);r.color_ramp.elements[1].position=.018;r.color_ramp.elements[1].color=(.72,.64,.52,1);coord=n.new('ShaderNodeTexCoord');l.new(coord.outputs['Object'],v.inputs['Vector']);l.new(v.outputs['Distance'],r.inputs[0]);l.new(r.outputs[0],p.inputs['Base Color'])
black=mat('Black plastic',(.012,.014,.012),.37);metal=mat('Aged brass',(.30,.20,.07),.3,.8);curtain=mat('Burgundy woven curtain',(.115,.018,.025),.92);texture(curtain,40,.12,True)
glass=mat('CRT dark glass',(.022,.031,.029),.13,.25)
def root(name,cls):
 o=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(o);o['detection_class']=cls;o['instance_id']=name;return o
def cube(name,loc,size,m,parent=None,bevel=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m);o.parent=parent
 if bevel:mod=o.modifiers.new('Soft worn edges','BEVEL');mod.width=bevel;mod.segments=3;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 return o
def uv(name,loc,scale,m,parent=None):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,location=loc);o=bpy.context.object;o.name=name;o.scale=scale;o.data.materials.append(m);o.parent=parent
 for f in o.data.polygons:f.use_smooth=True
 return o
def mesh(name,verts,faces,m,parent=None):
 d=bpy.data.meshes.new(name);d.from_pydata(verts,[],faces);d.update();o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);d.materials.append(m);o.parent=parent;return o
# 4.8 m wide x 4.6 m deep, 2.85 m ceiling. Two beds against north wall.
cube('Carpet floor',(2.4,2.3,-.06),(4.95,4.75,.12),carpet)
cube('Headboard wall',(2.4,-.10,1.425),(5,.20,2.85),wall)
cube('Curtain side wall',(-.1,2.3,1.425),(.2,4.6,2.85),wall)
cube('Entry side wall',(4.9,2.3,1.425),(.2,4.6,2.85),wall)
cube('TV wall',(2.4,4.7,1.425),(5,.2,2.85),wall)
# Accent overlay with three actual arched recesses, mesh infill above each arch.
for cx,radius,spring in [(1.12,.90,1.52),(2.4,.31,1.81),(3.68,.90,1.52)]:

 verts=[];faces=[]
 for i in range(49):
  x=-radius+2*radius*i/48;z=spring+math.sqrt(max(0,radius*radius-x*x));verts.extend([(cx+x,-.002,z),(cx+x,-.002,2.85),(cx+x,.14,z),(cx+x,.14,2.85)])
 for i in range(48):
  a=i*4;b=a+4;faces.extend([(a,b,b+1,a+1),(a+2,a+3,b+3,b+2),(a,a+2,b+2,b)])
 mesh('Arched stone surround',verts,faces,stone)
for x,w in [(.11,.22),(2.055,.07),(2.745,.07),(4.69,.22)]:cube('Stone pier',(x,.069,1.425),(w,.138,2.85),stone)
# wall rails and cornices
for z,w,h in [(1.02,.05,.045),(2.72,.13,.10),(2.80,.20,.08)]:
 for x in [0,4.8]:cube('Side moulding',(x,2.3,z),(w,4.6,h),wood if z<2 else wall)
 cube('TV wall moulding',(2.4,4.59,z),(4.8,w,h),wood if z<2 else wall)
# Ceiling with circular recessed tray; annulus leaves genuine opening.
verts=[];faces=[];cx,cy=2.4,2.30
for i in range(97):
 a=2*math.pi*i/96;dx,dy=math.cos(a),math.sin(a);k=min(2.5/(abs(dx)+1e-9),2.4/(abs(dy)+1e-9));verts.extend([(cx+1.40*dx,cy+1.40*dy,2.85),(cx+k*dx,cy+k*dy,2.85),(cx+1.40*dx,cy+1.40*dy,3.02)])
for i in range(96):j=i*3;faces.extend([(j,j+1,j+4,j+3),(j,j+3,j+5,j+2)])
mesh('Circular tray ceiling',verts,faces,wall);cube('Recess ceiling',(2.4,2.3,3.10),(5,4.8,.16),wall)
for bx in [1.22,3.58]:
 bed=root('Bed left' if bx<2 else 'Bed right','bed');cube('Walnut bed base',(bx,1.22,.22),(1.72,2.25,.36),wood,bed,.025);cube('Mattress',(bx,1.22,.48),(1.73,2.22,.25),white,bed,.09)
 # Draped sheet with rippling hanging skirt, detailed editable grid.
 verts=[];faces=[];nx,ny=48,64
 for j in range(ny+1):
  y=-1.21+2.42*j/ny
  for i in range(nx+1):
   x=-1.02+2.04*i/nx;edge=max(0,(abs(x)-.83)/.19,(y-1.06)/.15);z=.63-.36*min(edge,1)+.004*math.sin(x*49+y*9)*(.15+edge)+.003*math.sin(y*41-x*12)+.008*math.sin(x*13+y*7)*math.sin(y*11);verts.append((bx+x,1.22+y,z))
 for j in range(ny):
  for i in range(nx):a=j*(nx+1)+i;faces.append((a,a+1,a+nx+2,a+nx+1))
 o=mesh('Rumpled draped cotton sheet',verts,faces,white,bed)
 for f in o.data.polygons:f.use_smooth=True
 for px in [-.43,.43]:
  o=cube('Pillow',(bx+px,.37,.91),(.78,.25,.69),white,bed,.12);o.rotation_euler=(math.radians(-16),math.radians(random.uniform(-8,8)),0)
  for side in [-1,1]:cube('Pillow piped seam',(bx+px+side*.365,.215,.90),(.018,.025,.52),trim,bed,.007)
 # folded band on foot
 cube('Sheet folded foot band',(bx,2.14,.647),(1.66,.10,.009),trim,bed,.005)
# Nightstand between beds with clock, phone.
r=root('Central nightstand','nightstand');cube('Bedside cabinet',(2.4,.55,.34),(.57,.62,.68),wood,r,.02);cube('Bedside top',(2.4,.55,.71),(.68,.70,.06),wood,r,.015);cube('Drawer',(2.4,.872,.54),(.48,.025,.20),wood,r,.009);cube('Drawer pull',(2.4,.897,.54),(.11,.02,.015),metal,r,.005)
r=root('Telephone','telephone');cube('Phone base',(2.23,.53,.77),(.24,.22,.07),wall,r,.025);uv('Handset',(2.23,.50,.82),(.14,.04,.035),wall,r)
r=root('Alarm clock','clock');cube('Clock',(2.56,.44,.79),(.21,.13,.12),black,r,.014)
green=mat('Green digital display',(.02,.7,.025));p=green.node_tree.nodes.get('Principled BSDF');p.inputs['Emission Color'].default_value=(.01,1,.01,1);p.inputs['Emission Strength'].default_value=2
for i in range(4):cube('Digital digit',(2.49+i*.041,.512,.8),(.022,.002,.033),green,r)
# Framed botanical prints in each arch, stylized stems/petals.
for x in [1.22,3.58]:
 r=root('Botanical print '+str(x),'picture');cube('Gold frame',(x,.052,1.91),(.44,.08,.73),metal,r,.012);cube('Ivory mat',(x,.098,1.91),(.38,.008,.66),white,r);cube('Black print field',(x,.106,1.91),(.25,.006,.51),black,r);cube('Flower stem',(x,.111,1.88),(.009,.003,.29),wall,r)
 uv('White flower',(x+.025,.116,2.055),(.065,.004,.05),white,r)
# Burgundy closed window curtain on left wall.
r=root('Curtained window','window');cube('Window recess',(.015,2.25,1.47),(.04,1.37,2.25),black,r)
for i in range(28):
 y=1.58+i*.05;cube('Curtain pleat',(.10+.065*math.sin(i*2.2),y,1.18),(.10,.058,2.27),curtain,r,.025)
cube('Curtain pelmet',(.16,2.25,2.43),(.25,1.60,.30),curtain,r,.015)
# Opposite wall: television armoire, desk and entrance arch appearance.
r=root('TV armoire','dresser');tx=1.65
for x in [tx-.62,tx+.62]:cube('Cabinet side',(x,4.23,1.29),(.09,.66,2.58),wood,r,.012)
cube('Cabinet back',(tx,4.545,1.29),(1.32,.055,2.58),wood,r)
for z in [.08,1.24,2.57,2.64]:cube('Cabinet horizontal',(tx,4.22,z),(1.40 if z>2.5 else 1.26,.72,.075),wood,r,.016)
for z in [.23,.51,.79,1.07]:
 cube('Drawer front',(tx,3.875,z),(1.15,.055,.245),wood,r,.01);uv('Drawer brass handle',(tx,3.829,z),(.13,.024,.012),metal,r)
r=root('CRT television','tv');cube('CRT body',(tx,4.17,1.63),(.76,.48,.62),black,r,.075);cube('Curved CRT screen',(tx,3.914,1.66),(.65,.065,.45),glass,r,.065)
r=root('Writing desk','table');cube('Desk surface',(3.13,4.25,.79),(1.32,.65,.07),wood,r,.015)
for x in [2.55,3.70]:
 for y in [4.0,4.50]:cube('Desk leg',(x,y,.39),(.07,.07,.78),wood,r,.009)
r=root('Desk chair','chair');cube('Chair seat',(3.17,3.80,.46),(.47,.46,.07),wood,r,.025)
for x in [2.97,3.37]:
 for y in [3.6,4.0]:cube('Chair leg',(x,y,.235),(.045,.045,.47),wood,r,.006)
 cube('Chair back post',(x,4.,.73),(.045,.045,.59),wood,r,.006)
cube('Chair back',(3.17,4,.90),(.44,.06,.18),wood,r,.01)
# Coffee maker, cups on desk.
r=root('Coffee maker','coffee_maker');cube('Coffee appliance',(3.47,4.23,.95),(.20,.22,.26),black,r,.025);uv('Coffee pot',(3.47,4.09,.88),(.075,.065,.07),glass,r)
# Entry at right rear: dark recessed door and arch surround (unseen corridor inferred).
r=root('Entry door','door');cube('Entry dark doorway',(4.30,4.57,1.05),(.73,.04,2.10),wood,r,.01);cube('Door inset',(4.30,4.54,1.05),(.62,.015,1.97),wall,r);uv('Door handle',(4.55,4.50,1.01),(.028,.035,.028),metal,r)
# AC unit on right wall visible over bed, frame below.
r=root('Air conditioner','air_conditioner');cube('AC housing',(4.68,1.32,2.41),(.23,.94,.30),white,r,.035)
for z in [2.30,2.325,2.35]:cube('AC vent',(4.551,1.32,z),(.009,.79,.012),black,r)
r=root('Small wall art','picture');cube('Wall art frame',(4.76,1.28,1.98),(.05,.40,.48),metal,r,.01);cube('Wall art inset',(4.727,1.28,1.98),(.014,.33,.40),trim,r)
# Fan suspended from illuminated tray.
r=root('Ceiling fan','ceiling_fan');cube('Fan downrod',(2.4,2.3,2.82),(.04,.04,.43),metal,r);uv('Motor',(2.4,2.3,2.61),(.17,.17,.11),metal,r)
for i in range(5):
 a=i*2*math.pi/5;o=cube('Walnut fan blade',(2.4+.48*math.cos(a),2.3+.48*math.sin(a),2.64),(.78,.16,.022),wood,r,.025);o.rotation_euler.z=a
em=mat('Warm lamp glass',(.9,.75,.46));p=em.node_tree.nodes.get('Principled BSDF');p.inputs['Emission Color'].default_value=(1,.78,.43,1);p.inputs['Emission Strength'].default_value=3
for i in range(3):
 a=i*2*math.pi/3;uv('Fan lamp shade',(2.4+.13*math.cos(a),2.3+.13*math.sin(a),2.45),(.075,.075,.10),em,r)
def light(name,loc,power,color,size,target=None):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.color=color;d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);o.location=loc
 if target:o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
 return o
light('Warm ceiling fixture',(2.4,2.3,2.40),150,(1,.77,.48),.45,(2.4,2.3,0))
for x,y in [(1.3,2.3),(3.5,2.3),(2.4,1.2),(2.4,3.4)]:light('Recess cove bounce',(x,y,2.94),45,(1,.79,.51),.55,(x,y,3.10))
light('Curtain filtered daylight',(.24,2.25,1.55),12,(.72,.81,1),1.1,(3,2.25,1))
def camera(name,loc,target,lens=24):
 d=bpy.data.cameras.new(name);d.lens=lens;o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
cams=[camera('01 Twin beds',(4.48,3.97,1.62),(2.27,.54,1.20),23),camera('02 Television and desk',(.44,1.58,1.64),(2.72,4.26,1.43),23),camera('03 Curtain and ceiling',(4.38,3.15,1.65),(.98,1.53,1.80),22),camera('04 Bed detail',(2.48,3.32,1.40),(1.23,.66,.92),30),camera('05 Reverse overview',(.36,3.85,1.66),(3.28,1.04,1.35),23)]
reflect=bpy.data.objects.new('Photo handedness reflection',None);bpy.context.collection.objects.link(reflect)
for o in list(bpy.context.scene.objects):
 if o!=reflect and o.parent is None and o.type!='CAMERA':o.parent=reflect
reflect.location.x=4.8;reflect.scale.x=-1
for c in cams:
 loc=c.location.copy();direction=c.rotation_euler.to_matrix()@Vector((0,0,-1));loc.x=4.8-loc.x;direction.x=-direction.x;c.location=loc;c.rotation_euler=direction.to_track_quat('-Z','Y').to_euler()
s=bpy.context.scene;s.render.engine='CYCLES';import _cycles
has_denoiser=getattr(bpy.app.build_options,'openimagedenoise',False) or bool(getattr(_cycles,'with_openimagedenoise',False));s.cycles.use_denoising=has_denoiser;s.cycles.samples=24 if has_denoiser else 64;s.cycles.max_bounces=10;s.cycles.diffuse_bounces=6
s.world.color=(.02,.02,.02);s.render.resolution_x=960;s.render.resolution_y=720;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX';s.view_settings.exposure=-.25;s.camera=cams[0]
if '--preview' in sys.argv:
 s.render.filepath=os.path.join(RUN_DIR,'evaluation','preview.png');bpy.ops.render.render(write_still=True)
else:
 bpy.ops.wm.save_as_mainfile(filepath=os.path.join(MODELS,'scene.blend'));bpy.ops.export_scene.gltf(filepath=os.path.join(MODELS,'scene.glb'),export_format='GLB',export_extras=True,export_cameras=True,export_lights=True)
 for i,c in enumerate(cams,1):s.camera=c;s.render.filepath=os.path.join(RENDERS,'view_%02d.png'%i);bpy.ops.render.render(write_still=True)
