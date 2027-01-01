import bpy, pathlib, math, json
from mathutils import Vector, Matrix, Quaternion
from math import pi,sin,cos,sqrt
root=pathlib.Path(__file__).resolve().parents[1]
NAMES=['Walk','Run','Run_In_Place','Sneak','Jump_Normal','Jump_Happy','Sit','Lie_Down','Wave_Right','Dance','Idle']
def normalize(v):
 return v.normalized() if v.length>1e-8 else Vector((0,0,1))
def solve(start,target,length1,length2,pole):
 d=target-start;dist=d.length;axis=normalize(d);dist=max(abs(length1-length2)+.0001,min(length1+length2-.0001,dist));final=start+axis*dist
 plane=pole-start;plane=normalize(plane-axis*plane.dot(axis))
 a=(length1*length1-length2*length2+dist*dist)/(2*dist);h=sqrt(max(0,length1*length1-a*a));joint=start+axis*a+plane*h
 return joint,final
report=[]
for p in sorted((root/'characters/base').glob('*.blend')):
 bpy.ops.wm.open_mainfile(filepath=str(p));rig=bpy.data.objects['IndoChar_Rig'];scene=bpy.context.scene
 for n in ['IK_Arm.L','IK_Arm.R','IK_Leg.L','IK_Leg.R']:rig[n]=0.0
 rig.animation_data_create();rig.animation_data.action=None
 for a in list(bpy.data.actions):
  if a.name in NAMES:bpy.data.actions.remove(a)
 pb=rig.pose.bones
 def reset():
  for b in pb:b.matrix_basis=Matrix.Identity(4);b.rotation_mode='QUATERNION'
  bpy.context.view_layer.update()
 def move_root(v,turn=0):
  b=pb['root'];b.location=rig.data.bones['root'].matrix_local.to_3x3().inverted()@Vector(v)
  if turn: b.rotation_quaternion=Quaternion((1,0,0),math.radians(turn))
  bpy.context.view_layer.update()
 def aim(name,target):
  b=pb[name];here=b.head.copy();direction=normalize(target-here);q=normalize(b.tail-b.head).rotation_difference(direction)
  rot=q@b.matrix.to_quaternion();b.matrix=Matrix.Translation(here)@rot.to_matrix().to_4x4();bpy.context.view_layer.update()
 def limb(side,kind,target,pole):
  n1=('upper_arm.' if kind=='arm' else 'thigh.')+side;n2=('forearm.' if kind=='arm' else 'shin.')+side
  target=Vector(target);start=pb[n1].head.copy();j,t=solve(start,target,pb[n1].length,pb[n2].length,Vector(pole));aim(n1,j);aim(n2,t)
  if kind=='leg':
   foot=pb['foot.'+side];here=foot.head.copy();aim('foot.'+side,here+Vector((0,-1,-.05)))
  return (pb[n2].tail-t).length
 def key(frame):
  for b in pb:
   if b.name.startswith('CTRL_'):continue
   b.keyframe_insert('rotation_quaternion',frame=frame,group=b.name);b.keyframe_insert('location',frame=frame,group=b.name);b.keyframe_insert('scale',frame=frame,group=b.name)
 def begin(name):
  reset();rig.animation_data.action=None
 def end(name):
  a=rig.animation_data.action;a.name=name;a.use_fake_user=True;rig.animation_data.action=None;reset()
 def gait(name,frames,amp,lift,bob,lean):
  begin(name);errs=[]
  for f in range(0,frames+1,2):
   t=f/frames;reset();z=-.036+bob*(1-cos(4*pi*t))*.5
   move_root((0,0,z));pb['spine_02'].rotation_quaternion=Quaternion((1,0,0),math.radians(lean));bpy.context.view_layer.update()
   for side,s,phase in [('L',1,t),('R',-1,t+.5)]:
    v=phase%1;stance=v<.5
    if stance:y=-amp+4*amp*v;up=0
    else:w=(v-.5)*2;y=amp*cos(pi*w);up=lift*sin(pi*w)
    errs.append(limb(side,'leg',(s*.145,y,.090+up),(s*.145,-.5,.28)))
    hand_y=-.14*cos(2*pi*v);errs.append(limb(side,'arm',(s*.41,hand_y,.60+z),(s*.53,.26,.74+z)))
   pb['head'].rotation_quaternion=Quaternion((0,1,0),math.radians(3*sin(2*pi*t)));key(1+f)
  end(name);return max(errs)
 errs={}
 errs['Walk']=gait('Walk',32,.105,.055,.018,4)
 errs['Run']=gait('Run',20,.13,.085,.035,12)
 errs['Run_In_Place']=gait('Run_In_Place',20,.13,.085,.035,12)
 errs['Sneak']=gait('Sneak',48,.075,.027,.008,16)
 for name,happy in [('Jump_Normal',False),('Jump_Happy',True)]:
  begin(name)
  for f in range(0,37,2):
   t=f/36;reset()
   if t<.25:z=-.09*sin(pi*t/.25)
   elif t<.75:z=.28*sin(pi*(t-.25)/.5)
   else:z=-.045*sin(pi*(t-.75)/.25)
   move_root((0,0,z))
   for side,s in [('L',1),('R',-1)]:
    flight=max(0,z);limb(side,'leg',(s*.145,-.015,.09+flight),(s*.145,-.5,.27+z))
    up=max(0,sin(pi*(t-.25)/.5)) if .25<=t<=.75 else 0
    armz=.60+z+( .44 if happy else .22)*up
    limb(side,'arm',(s*(.46+.03*up),-.07,armz),(s*.58,.1,.74+z))
   key(1+f)
  end(name)
 begin('Wave_Right')
 for f in range(0,43,2):
  t=f/42;reset();raiseamt=min(1,t*5,(1-t)*5)
  right=Vector((-.50,-.02,.60)).lerp(Vector((-.44,-.08+raiseamt*.045*sin(2*pi*3*t),1.085)),raiseamt)
  limb('R','arm',right,(-.62,-.05,.78))
  pb['head'].rotation_quaternion=Quaternion((0,1,0),math.radians(-5*raiseamt));key(1+f)
 end('Wave_Right')
 begin('Sit')
 for f in range(0,41,2):
  t=min(1,f/22);t=t*t*(3-2*t);reset();move_root((0,0,-.27*t))
  for side,s in [('L',1),('R',-1)]:limb(side,'leg',(s*.145,-.27*t,.09),(s*.145,-.50,.22));limb(side,'arm',(s*(.50-.16*t),-.10*t,.60-.22*t),(s*.50,.12,.48))
  key(1+f)
 end('Sit')
 begin('Lie_Down')
 for f in range(0,41,2):
  t=min(1,f/30);t=t*t*(3-2*t);reset();move_root((0,0,.32*t),-90*t);key(1+f)
 end('Lie_Down')
 begin('Dance')
 for f in range(0,49,2):
  t=f/48;reset();move_root((.03*sin(2*pi*t),0,-.012+.02*sin(4*pi*t)**2))
  for side,s in [('L',1),('R',-1)]:
   armz=.70+.26*(.5+.5*sin(4*pi*t+s*pi/2));limb(side,'arm',(s*.47,-.06,armz),(s*.62,.10,.76));limb(side,'leg',(s*(.16+.035*sin(2*pi*t+s*pi/2)),0,.09),(s*.145,-.5,.28))
  key(1+f)
 end('Dance')
 begin('Idle')
 for f in range(0,61,5):
  t=f/60;reset();pb['spine_02'].rotation_quaternion=Quaternion((1,0,0),math.radians(1.5*sin(2*pi*t)));pb['head'].rotation_quaternion=Quaternion((0,1,0),math.radians(2*sin(2*pi*t)));key(1+f)
 end('Idle')
 # Set all face values neutral, save authoring source; export identical shape-key/skin data.
 for o in bpy.context.scene.objects:
  if o.type=='MESH' and o.data.shape_keys and o.name!='Mouth_Interior':
   for k in list(o.data.shape_keys.key_blocks)[1:]:k.value=0
 scene.frame_set(1);reset();bpy.ops.wm.save_as_mainfile(filepath=str(p))
 bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);bpy.context.view_layer.objects.active=rig
 for o in scene.objects:
  if o.type=='MESH' and any(m.type=='ARMATURE' for m in o.modifiers):o.select_set(True)
 bpy.ops.export_scene.gltf(filepath=str(p.with_suffix('.glb')),use_selection=True,export_format='GLB',export_animations=True,export_animation_mode='ACTIONS',export_skins=True,export_morph=True,export_def_bones=True)
 bpy.ops.export_scene.fbx(filepath=str(p.with_suffix('.fbx')),use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,use_armature_deform_only=True,bake_anim=True,bake_anim_use_all_actions=True,bake_anim_use_nla_strips=False)
 report.append(dict(file=str(p.relative_to(root)),actions=NAMES,analytic_ik_endpoint_max_error_m=errs,note='In-place authored motion; world locomotion must supply root travel matching stance velocity. Cloth/collision and expressive polish require shot QA.'))
 print('MOTION',p.name,errs,flush=True)
(root/'qa/motion-validation.json').write_text(json.dumps(report,indent=2))

