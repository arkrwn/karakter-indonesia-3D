import bpy, math, json, sys, os, pathlib
from mathutils import Vector
from math import sin,cos,pi,sqrt
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'characters'/'base'; OUT.mkdir(parents=True,exist_ok=True)
PRE=ROOT/'previews'; PRE.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.render.fps=30
def mat(n,c,rough=.46):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough
 return m
def lin(c):
 return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)
skin=mat('Skin_03_Sawo_Matang',lin((.66,.41,.27)),.52)
skin.node_tree.nodes.get('Principled BSDF').inputs['Subsurface Weight'].default_value=.055
cloth=mat('Undershorts_Cotton',lin((.82,.78,.68)),.72)
dark=mat('Face_Ink',lin((.20,.10,.066)),.48)
earmat=mat('Ear_Inner',lin((.49,.255,.17)),.53)
def active(o):
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
def ell(n,c,s,m=None):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,location=c)
 o=bpy.context.object;o.name=n;o.scale=s
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if m:o.data.materials.append(m)
 for p in o.data.polygons:p.use_smooth=True
 return o
def tube_segment(n,a,b,r1,r2,m=None):
 a,b=Vector(a),Vector(b);axis=(b-a).normalized();u=axis.cross(Vector((0,1,0)))
 if u.length<.01:u=axis.cross(Vector((1,0,0)))
 u.normalize();v=axis.cross(u);verts=[];faces=[];rings=12;side=24
 for i in range(rings):
  t=i/(rings-1);rad=r1*(1-t)+r2*t
  for j in range(side):
   th=2*pi*j/side;verts.append(tuple(a.lerp(b,t)+rad*(u*cos(th)+v*sin(th))))
 for i in range(rings-1):
  for j in range(side):
   k=i*side+j;k2=i*side+(j+1)%side;faces.append((k,k2,k2+side,k+side))
 faces += [tuple(reversed(range(side))),tuple((rings-1)*side+j for j in range(side))]
 me=bpy.data.meshes.new(n);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(n,me);sc.collection.objects.link(o)
 if m:o.data.materials.append(m)
 for p in me.polygons:p.use_smooth=True
 return o
def fuse(n,objs,m,vox=.013):
 for ob in objs:ob.select_set(False)
 bpy.ops.object.select_all(action='DESELECT')
 for ob in objs:ob.select_set(True)
 bpy.context.view_layer.objects.active=objs[0];bpy.ops.object.join();o=bpy.context.object;o.name=n
 bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
 o.data.remesh_voxel_size=vox;bpy.ops.object.voxel_remesh()
 mod=o.modifiers.new('Surface smoothing','SMOOTH');mod.factor=.75;mod.iterations=13;bpy.ops.object.modifier_apply(modifier=mod.name)
 o.data.materials.clear();o.data.materials.append(m)
 for p in o.data.polygons:p.use_smooth=True
 return o
# reference proportions (height 1.58m, head ~41%): face looks toward -Y.
bone_defs={}
def bd(n,h,t,parent=None,deform=True):bone_defs[n]=(Vector(h),Vector(t),parent,deform)
bd('root',(0,0,0),(0,0,.18),None,False);bd('hips',(0,0,.49),(0,0,.60),'root')
bd('spine_01',(0,0,.60),(0,0,.74),'hips');bd('spine_02',(0,0,.74),(0,0,.91),'spine_01')
bd('neck',(0,0,.91),(0,0,1.01),'spine_02');bd('head',(0,0,1.01),(0,0,1.48),'neck')
bodyparts=[ell('torso',(0,0,.715),(.244,.174,.265)),ell('pelvis',(0,0,.50),(.247,.173,.138)),ell('neck',(0,0,.955),(.111,.115,.11))]
for side,s in [('L',1),('R',-1)]:
 sh=(s*.215,0,.88);el=(s*.365,-.008,.76);wr=(s*.49,-.018,.63);hand=(s*.545,-.017,.59)
 hip=(s*.135,0,.49);knee=(s*.145,-.018,.285);ank=(s*.145,0,.09);toe=(s*.145,-.125,.058)
 bd('clavicle.'+side,(0,0,.88),sh,'spine_02');bd('upper_arm.'+side,sh,el,'clavicle.'+side);bd('forearm.'+side,el,wr,'upper_arm.'+side);bd('hand.'+side,wr,hand,'forearm.'+side)
 bd('thigh.'+side,hip,knee,'hips');bd('shin.'+side,knee,ank,'thigh.'+side);bd('foot.'+side,ank,toe,'shin.'+side);bd('toe.'+side,toe,(s*.145,-.185,.058),'foot.'+side)
 bodyparts.extend([ell('shoulder',sh,(.097,.101,.105)),tube_segment('arm',sh,el,.094,.074),ell('elbow',el,(.076,)*3),tube_segment('forearm',el,wr,.074,.065),ell('mitten',hand,(.09,.076,.09)),ell('thumb',(s*.507,-.073,.615),(.039,.04,.048)),tube_segment('thigh',hip,knee,.117,.099),ell('knee',knee,(.10,.10,.10)),tube_segment('shin',knee,ank,.099,.082),ell('bootfoot',(s*.145,-.055,.060),(.10,.147,.062))])
body=fuse('Body',bodyparts,skin,.0105)
head=fuse('Head',[ell('cranium',(0,.006,1.27),(.305,.255,.317)),ell('cheeks',(0,-.044,1.155),(.27,.232,.195)),ell('nose',(0,-.271,1.169),(.037,.048,.032)),ell('ear.L',(.305,.008,1.16),(.063,.052,.086)),ell('ear.R',(-.305,.008,1.16),(.063,.052,.086))],skin,.0065)
shorts=fuse('Base_Shorts',[ell('short_waist',(0,0,.488),(.259,.184,.134)),tube_segment('shortleg.L',(.135,0,.478),(.145,0,.345),.129,.122),tube_segment('shortleg.R',(-.135,0,.478),(-.145,0,.345),.129,.122)],cloth,.009)
waist=ell('Waistband',(0,0,.53),(.26,.185,.046),cloth)
rigdata=bpy.data.armatures.new('IndoChar_Skeleton');rig=bpy.data.objects.new('IndoChar_Rig',rigdata);sc.collection.objects.link(rig);active(rig);bpy.ops.object.mode_set(mode='EDIT')
for name,(a,b,p,d) in bone_defs.items():
 eb=rigdata.edit_bones.new(name);eb.head=a;eb.tail=b;eb.use_deform=d
 if p:eb.parent=rigdata.edit_bones[p];eb.use_connect=(eb.head-eb.parent.tail).length<.00001
bpy.ops.object.mode_set(mode='OBJECT');rig.show_in_front=True
rig['reference']='Sheet 25–29, 31, 41';rig['rig_type']='Deform skeleton with FK actions; IK controls staged separately'
def segmentdist(p,a,b):
 v=b-a;t=max(0,min(1,(p-a).dot(v)/v.length_squared));return (p-a-t*v).length
def bind(o, fixed=None, shorts=False):
 o.parent=rig;mod=o.modifiers.new('Skin','ARMATURE');mod.object=rig;mod.use_deform_preserve_volume=True
 groups={}
 for n,(_,_,_,deform) in bone_defs.items():
  if deform and (not fixed or n==fixed):groups[n]=o.vertex_groups.new(name=n)
 for v in o.data.vertices:
  p=o.matrix_local@v.co
  if fixed:groups[fixed].add([v.index],1,'REPLACE');continue
  x,y,z=p;side='L' if x>=0 else 'R'
  if z<.40:names=['thigh.'+side,'shin.'+side,'foot.'+side,'toe.'+side,'hips']
  elif shorts:names=['hips','thigh.'+side,'spine_01']
  elif z>.94:names=['neck','spine_02']
  elif abs(x)>.28 and z>.46:names=['clavicle.'+side,'upper_arm.'+side,'forearm.'+side,'hand.'+side,'spine_02']
  elif z<.57:names=['hips','spine_01','thigh.'+side]
  else:names=['hips','spine_01','spine_02','neck','clavicle.'+side,'upper_arm.'+side]
  ds=sorted((segmentdist(p,*bone_defs[n][:2]),n) for n in names)
  # normalized compact weights concentrated around joints; max 4 for Unity/glTF.
  cand=[(d,n) for d,n in ds[:4] if d<=ds[0][0]+.13];ws=[(math.exp(-((d-ds[0][0])/.061)**2),n) for d,n in cand];total=sum(w for w,_ in ws)
  for w,n in ws:groups[n].add([v.index],w/total,'REPLACE')
bind(body);bind(head,'head');bind(shorts,shorts=True);bind(waist,'hips')
for s in [-1,1]:
 e=ell('EarCup.'+('L' if s>0 else 'R'),(s*.337,-.031,1.16),(.022,.024,.045),earmat);bind(e,'head')
# Face details are true meshes. Their identical topology makes shape key export possible.
def surf(x,z,offset=.006):
 # front approximation of ellipsoid union; ray cast against actual mesh for exact placement.
 bvh_origin=Vector((x,-1,z));hit,loc,n,idx=head.ray_cast(bvh_origin,Vector((0,1,0)))
 return loc.y-offset if hit else -.24
def line_mesh(n,fn,variants,r=.0075,N=25,S=8):
 def coords(f):
  pts=[Vector((x,surf(x,z),z)) for x,z in [f(t/(N-1)) for t in range(N)]];vs=[]
  for i,p in enumerate(pts):
   tangent=pts[min(N-1,i+1)]-pts[max(0,i-1)];tangent.normalize();u=Vector((0,-1,0));v=tangent.cross(u).normalized()
   for j in range(S): ang=2*pi*j/S;vs.append(tuple(p+r*(cos(ang)*u+sin(ang)*v)))
  return vs
 vs=coords(fn);faces=[]
 for i in range(N-1):
  for j in range(S):a=i*S+j;b=i*S+(j+1)%S;faces.append((a,b,b+S,a+S))
 faces.extend([tuple(reversed(range(S))),tuple((N-1)*S+j for j in range(S))])
 me=bpy.data.meshes.new(n);me.from_pydata(vs,[],faces);me.materials.append(dark);me.update()
 o=bpy.data.objects.new(n,me);sc.collection.objects.link(o);o.shape_key_add(name='Basis',from_mix=False)
 for k,f in variants.items():
  sk=o.shape_key_add(name=k,from_mix=False);sk.value=0.0
  for v,c in zip(sk.data,coords(f)):v.co=c
 for p in me.polygons:p.use_smooth=True
 bind(o,'head');return o
def arc(cx,z,w,h):return lambda t:(cx+w*(2*t-1),z+h*sin(pi*t))
def oval(cx,z,w,h):return lambda t:(cx+w*cos(2*pi*t),z+h*sin(2*pi*t))
for side,s in [('L',1),('R',-1)]:
 cx=s*.139
 eye=arc(cx,1.206,.043,.037)
 ev={'blink':arc(cx,1.213,.043,0),'wide':oval(cx,1.215,.037,.047),'sad':arc(cx,1.218,.045,-.020),'angry':lambda t,cx=cx,s=s:(cx+.047*(2*t-1),1.216+s*.018*(2*t-1)),'squint':arc(cx,1.213,.041,.008),'wink_'+side:arc(cx,1.213,.041,0)}
 line_mesh('Eye.'+side,eye,ev,.009)
 brow=arc(cx,1.337,.045,.012)
 line_mesh('Brow.'+side,brow,{'brow_raise':arc(cx,1.37,.045,.013),'brow_frown':lambda t,cx=cx,s=s:(cx+.046*(2*t-1),1.32+s*.027*(2*t-1)),'brow_sad':lambda t,cx=cx,s=s:(cx+.046*(2*t-1),1.335-s*.025*(2*t-1))},.008)
mouth=arc(0,1.102,.078,-.025)
mv={'smile':arc(0,1.103,.096,-.035),'sad':arc(0,1.079,.072,.029),'flat':arc(0,1.091,.067,0),'viseme_A':oval(0,1.095,.052,.047),'viseme_I':oval(0,1.095,.083,.021),'viseme_U':oval(0,1.095,.030,.025),'viseme_E':oval(0,1.095,.067,.033),'viseme_O':oval(0,1.095,.035,.050),'viseme_MBP':arc(0,1.09,.052,0),'viseme_FV':arc(0,1.095,.06,-.009),'viseme_LDT':oval(0,1.095,.048,.022),'viseme_SZCH':oval(0,1.092,.058,.015),'laugh':oval(0,1.095,.083,.052),'smirk':lambda t:(.082*(2*t-1),1.095+.028*(2*t-1)-.018*sin(pi*t))}
line_mesh('Mouth',mouth,mv,.009)
# Expressions and visemes are named shape-key controls, not generated images.
# Ten motion references; actions are editable FK animation prototypes.
for pb in rig.pose.bones:pb.rotation_mode='XYZ'
def reset():
 for pb in rig.pose.bones:pb.rotation_euler=(0,0,0);pb.location=(0,0,0);pb.scale=(1,1,1)
def key(frame,rot={},root=(0,0,0)):
 reset()
 for n,val in rot.items():rig.pose.bones[n].rotation_euler=tuple(math.radians(x) for x in val)
 rig.pose.bones['root'].location=rig.data.bones['root'].matrix_local.to_3x3().inverted() @ Vector(root)
 for pb in rig.pose.bones:
  pb.keyframe_insert('rotation_euler',frame=frame,group=pb.name);pb.keyframe_insert('location',frame=frame,group=pb.name)
def action(name,frames):
 rig.animation_data_create();rig.animation_data.action=None
 for f,rot,loc in frames:key(f,rot,loc)
 a=rig.animation_data.action;a.name=name;a.use_fake_user=True;rig.animation_data.action=None;reset()
def gait(name,duration,amp,run=False):
 frames=[]
 for i in range(9):
  t=i/8;v=sin(2*pi*t);c=cos(2*pi*t)
  rot={'thigh.L':(amp*v,0,0),'thigh.R':(-amp*v,0,0),'shin.L':(max(0,-v)*(-amp*1.1),0,0),'shin.R':(max(0,v)*(-amp*1.1),0,0),'upper_arm.L':(-amp*.65*v,0,0),'upper_arm.R':(amp*.65*v,0,0),'spine_02':(0,0,4*v),'head':(0,0,-2*v)}
  frames.append((1+round(t*duration),rot,(0,0,(.025 if run else .012)*abs(c))))
 action(name,frames)
gait('Walk',30,24);gait('Run',20,43,True);gait('Run_In_Place',20,43,True);gait('Sneak',46,14)
action('Jump_Normal',[(1,{},(0,0,0)),(8,{'thigh.L':(35,0,0),'thigh.R':(35,0,0),'shin.L':(-58,0,0),'shin.R':(-58,0,0)},(0,0,-.08)),(16,{'upper_arm.L':(0,0,-40),'upper_arm.R':(0,0,40)},(0,0,.32)),(24,{},(0,0,0)),(32,{},(0,0,0))])
action('Jump_Happy',[(1,{},(0,0,0)),(8,{},(0,0,-.05)),(18,{'upper_arm.L':(0,0,85),'upper_arm.R':(0,0,-85),'forearm.L':(15,0,0),'forearm.R':(15,0,0)},(0,0,.36)),(30,{},(0,0,0))])
action('Sit',[(1,{},(0,0,0)),(20,{'thigh.L':(84,0,0),'thigh.R':(84,0,0),'shin.L':(-80,0,0),'shin.R':(-80,0,0)},(0,0,-.21)),(40,{'thigh.L':(84,0,0),'thigh.R':(84,0,0),'shin.L':(-80,0,0),'shin.R':(-80,0,0)},(0,0,-.21))])
action('Lie_Down',[(1,{},(0,0,0)),(40,{'root':(85,0,0)},(0,0,.31))])
action('Wave_Right',[(1,{},(0,0,0)),(10,{'upper_arm.R':(0,0,-90),'forearm.R':(35,0,10)},(0,0,0)),(17,{'upper_arm.R':(0,0,-90),'forearm.R':(35,0,-25)},(0,0,0)),(24,{'upper_arm.R':(0,0,-90),'forearm.R':(35,0,10)},(0,0,0)),(35,{},(0,0,0))])
action('Dance',[(1,{},(0,0,0)),(9,{'hips':(0,0,15),'upper_arm.L':(0,0,74),'upper_arm.R':(0,0,-60)},(0,0,.02)),(18,{'hips':(0,0,-15),'upper_arm.R':(0,0,-74),'upper_arm.L':(0,0,60)},(0,0,.02)),(27,{},(0,0,0))])
action('Idle',[(1,{},(0,0,0)),(16,{'spine_02':(2,0,1),'head':(-2,0,-1)},(0,0,.008)),(31,{},(0,0,0))])
# Asset markers to bind props without runtime-dependent constraints.
rig['socket_names']='head,hand.L,hand.R,spine_02,hips,foot.L,foot.R'
sc.frame_set(1);reset()
skinned=[o for o in sc.objects if o.type=='MESH' and any(m.type=='ARMATURE' for m in o.modifiers)]
# Simple studio for true rendered material and silhouette, not sheet image overlay.
floor=mat('Studio_Floor',lin((.78,.77,.74)),.76)
bpy.ops.mesh.primitive_plane_add(size=200);plane=bpy.context.object;plane.name='Preview_Ground';plane.data.materials.append(floor)
def camera(pos,name):
 bpy.ops.object.camera_add(location=pos);o=bpy.context.object;o.name=name;o.rotation_euler=(Vector((0,0,.8))-o.location).to_track_quat('-Z','Y').to_euler();o.data.type='ORTHO';o.data.ortho_scale=1.95;return o
cam=camera((2.8,-5,2.15),'Preview_Camera');sc.camera=cam
for name,loc,power,size in [('Key',(-3,-4,5),430,4),('Fill',(4,-2,3),190,3),('Rim',(0,3,4),340,3)]:
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.name=name;o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.rotation_euler=(Vector((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler()
sc.world=bpy.data.worlds.new('StudioWorld');sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.22,.22,.22,1);sc.world.node_tree.nodes['Background'].inputs[1].default_value=.7
sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=True
sc.render.resolution_x=720;sc.render.resolution_y=720;sc.render.resolution_percentage=100
sc.view_settings.view_transform='AgX'
def export(name,c):
 for o in skinned:
  if o.data.shape_keys:
   for sk in list(o.data.shape_keys.key_blocks)[1:]:sk.value=0.0
 bpy.context.view_layer.update()
 skin.diffuse_color=(*lin(c),1);skin.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*lin(c),1)
 active(rig)
 for o in skinned:o.select_set(True)
 bpy.ops.export_scene.gltf(filepath=str(OUT/(name+'.glb')),export_format='GLB',use_selection=True,export_animations=True,export_animation_mode='ACTIONS',export_skins=True,export_morph=True,export_yup=True)
 for o in skinned:
  if o.data.shape_keys:
   for sk in list(o.data.shape_keys.key_blocks)[1:]:sk.value=0.0
 bpy.context.view_layer.update()
 bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(name+'.blend')))
 if name=='03-sawo-matang':
  for label,loc in [('front',(0,-5,1.2)),('three-quarter',(2.8,-5,2.15)),('side',(5,0,1.2)),('back',(0,5,1.2))]:
   cam.location=loc;cam.rotation_euler=(Vector((0,0,.8))-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(PRE/(name+'-'+label+'.png'));bpy.ops.render.render(write_still=True)
 print('EXPORTED',name,flush=True)
for n,c in [('01-pale',(.89,.70,.54)),('02-kuning-langsat',(.76,.55,.37)),('03-sawo-matang',(.66,.41,.27)),('04-cokelat-gelap',(.43,.245,.15)),('05-sangat-gelap',(.27,.145,.095))]:export(n,c)
print('COMPLETE',len(skinned),'meshes',len(bone_defs),'bones',flush=True)

