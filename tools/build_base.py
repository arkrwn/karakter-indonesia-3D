import bpy, pathlib, math, json
from mathutils import Vector, Matrix, Quaternion
from math import sin,cos,pi,sqrt,exp
ROOT=pathlib.Path(__file__).resolve().parents[1]
DEST=ROOT
pilot=ROOT/'assets/authoring/lampung/build_lampung.py'
# Reuse validated V2 bind pose, base and skin weights without pilot garment masking.
source=pilot.read_text().split('# precise surface layers')[0]
exec(compile(source,str(pilot),'exec'),{'__file__':str(pilot)}) if False else None
globals()['__file__']=str(pilot)
exec(compile(source,str(pilot),'exec'))
OUT=DEST
body.name='V2_Body'
# Face masks are material groups, not geometry deletions. Preserve all source vertex colors.
attr=body.data.color_attributes.active_color
regions=['head','torso','upperarm','forearm','hand','hips','thigh','shin','foot']
for n in regions:
 m=bpy.data.materials.new('skin_region_'+n);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Roughness'].default_value=.72
 node=m.node_tree.nodes.new('ShaderNodeVertexColor');node.layer_name=attr.name;m.node_tree.links.new(node.outputs['Color'],p.inputs['Base Color'])
 body.data.materials.append(m)
offset=len(body.data.materials)-len(regions)
for p in body.data.polygons:
 x,y,z=p.center;ax=abs(x)
 if z>.922 and ax<.35:n='head'
 elif z>.43 and ax>.47:n='hand'
 elif z>.53 and ax>.345:n='forearm'
 elif z>.53 and ax>.235:n='upperarm'
 elif z>.535:n='torso'
 elif z>.43:n='hips'
 elif z>.275:n='thigh'
 elif z>.105:n='shin'
 else:n='foot'
 p.material_index=offset+regions.index(n)
# All facial targets derived from measured V2 parts, projected to visible head surface.
def morph(o,k,fn):
 if not o.data.shape_keys:o.shape_key_add(name='Basis',from_mix=False)
 s=o.shape_key_add(name=k,from_mix=False)
 vv=list(o.data.vertices);cx=sum(v.co.x for v in vv)/len(vv);cz=sum(v.co.z for v in vv)/len(vv)
 for old,new in zip(vv,s.data):
  x,y,z=old.co;xx,zz=fn(x-cx,z-cz);xx+=cx;zz+=cz
  hit,co,no,idx=body.ray_cast(Vector((xx,-1,zz)),Vector((0,1,0)))
  new.co=(xx,co.y-.0025 if hit else y,zz)
for o in [o for o in scene.objects if o.type=='MESH' and o!=body]:
 if o.name.startswith('Mouth'):
  for k,(sx,sz,dy,curve) in {'smile':(1.18,.73,.004,.019),'laugh':(1.12,2.1,.004,.013),'sad':(.88,.75,.005,-.028),'flat':(.93,.12,.009,0),'smirk':(1,.62,.004,.01),'viseme_A':(.65,2.5,0,0),'viseme_I':(1,.95,.003,0),'viseme_U':(.36,1.35,.005,0),'viseme_E':(.95,1.65,0,0),'viseme_O':(.45,2.4,0,0),'viseme_MBP':(.8,.10,.005,0),'viseme_FV':(.77,.36,.003,0),'viseme_LDT':(.62,1.1,.003,0),'viseme_SZCH':(.85,.6,.005,0)}.items():
   morph(o,k,lambda x,z,sx=sx,sz=sz,dy=dy,curve=curve:(x*sx,z*sz+dy+curve*(abs(x)/.085)**1.5))
 elif o.name.startswith('Eye'):
  for k,(sx,sz,dy,tilt) in {'blink':(1,.10,0,0),'squint':(1,.48,0,0),'wide':(1,1.35,.003,0),'angry':(1,.75,0,-.20),'sad':(1,.72,0,.20),'cry':(1,.10,0,0),'wink_L':(1,.10,0,0)}.items():
   if k=='wink_L' and not o.name.endswith('L'):continue
   side=1 if sum(v.co.x for v in o.data.vertices)>0 else -1
   morph(o,k,lambda x,z,sx=sx,sz=sz,dy=dy,tilt=tilt,side=side:(sx*x,sz*z+dy+tilt*x*side))
 elif o.name.startswith('Brow'):
  side=1 if sum(v.co.x for v in o.data.vertices)>0 else -1
  for k,(dy,tilt) in {'brow_raise':(.032,0),'brow_frown':(-.012,.4),'brow_sad':(.009,-.38)}.items():
   morph(o,k,lambda x,z,dy=dy,tilt=tilt,side=side:(x,z+dy+tilt*x*side))
# Rebuild the additional FK clips using the same 22 canonical bone names.
motion=(ROOT/'tools/lib/refine_motion.py').read_text()
motion=motion[motion.index(' def reset():'):motion.index(' # Set all face values neutral')]
motion='\n'.join(line[1:] if line.startswith(' ') else line for line in motion.splitlines())
motion=motion.replace("errs['Run_In_Place']=gait('Run_In_Place',20,.13,.085,.035,12)","errs['Run_In_Place']=gait('Run_In_Place',24,.12,.095,.035,9)")
rig.animation_data_create();pb=rig.pose.bones
def normalize(v):return v.normalized() if v.length>1e-8 else Vector((0,0,1))
def solve(start,target,length1,length2,pole):
 d=target-start;dist=d.length;axis=normalize(d);dist=max(abs(length1-length2)+.0001,min(length1+length2-.0001,dist));final=start+axis*dist
 plane=pole-start;plane=normalize(plane-axis*plane.dot(axis));a=(length1*length1-length2*length2+dist*dist)/(2*dist)
 return start+axis*a+plane*sqrt(max(0,length1*length1-a*a)),final
exec(compile(motion,'motion_v2','exec'))
# Preserve the exact calibrated pilot run and jump from its native source.
for name in ('Run_In_Place','Jump_Normal'):
 a=bpy.data.actions.get(name)
 if a:bpy.data.actions.remove(a)
with bpy.data.libraries.load(str(pilot.parent/'lampung-v2-rig.blend'),link=False) as (src,dst):
 dst.actions=[a for a in src.actions if a in ('Run_In_Place','Jump_Normal')]
for a in dst.actions:a.use_fake_user=True
scene.frame_set(1);reset();bpy.context.preferences.filepaths.save_version=0
active(rig)
for o in scene.objects:
 if o.type=='MESH':o.select_set(True)
bpy.ops.wm.save_as_mainfile(filepath=str(DEST/'assets/blender/base.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=str(DEST/'studio/models/base.glb'),use_selection=True,export_format='GLB',export_animations=True,export_animation_mode='ACTIONS',export_skins=True,export_morph=True,export_def_bones=True)
# Export native engine exchange with FBX as well.
bpy.ops.export_scene.fbx(filepath=str(DEST/'assets/fbx/base.fbx'),use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,use_armature_deform_only=True,bake_anim=True,bake_anim_use_all_actions=True,bake_anim_use_nla_strips=False)
(DEST/'tests/results/base.json').write_text(json.dumps({'base':'approved bodyfit V2 decimated dressed LOD','regions':regions,'actions':sorted(a.name for a in bpy.data.actions),'morphs':{o.name:[k.name for k in o.data.shape_keys.key_blocks][1:] for o in scene.objects if o.type=='MESH' and o.data.shape_keys}},indent=2))
