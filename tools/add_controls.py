import bpy, pathlib, json, math
from mathutils import Vector
ROOT=pathlib.Path(__file__).resolve().parents[1]
def active(o):
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
def customshape(name,verts,edges):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,edges,[]);obj=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(obj);obj.hide_render=True;obj.hide_set(True);return obj
report=[]
for file in sorted((ROOT/'characters/base').glob('*.blend')):
 bpy.ops.wm.open_mainfile(filepath=str(file))
 rig=bpy.data.objects['IndoChar_Rig'];active(rig)
 if rig.data.bones.get('CTRL_Hand.L'):continue
 # Blender-only helper controls: identical source deform skeleton and rest pose.
 bpy.ops.object.mode_set(mode='EDIT');ebs=rig.data.edit_bones
 for side,s in [('L',1),('R',-1)]:
  for name,pos,tail in [
   ('CTRL_Hand.'+side,(s*.49,-.018,.63),(s*.49,-.08,.63)),
   ('CTRL_ElbowPole.'+side,(s*.38,.29,.76),(s*.38,.29,.83)),
   ('CTRL_Foot.'+side,(s*.145,0,.09),(s*.145,-.10,.09)),
   ('CTRL_KneePole.'+side,(s*.145,-.44,.29),(s*.145,-.44,.37)),
   ('CTRL_FootRoll.'+side,(s*.145,-.125,.058),(s*.145,-.185,.058))]:
    b=ebs.new(name);b.head=pos;b.tail=tail;b.use_deform=False;b.parent=ebs['root']
 bpy.ops.object.mode_set(mode='OBJECT')
 for prop in ['IK_Arm.L','IK_Arm.R','IK_Leg.L','IK_Leg.R']:
  rig[prop]=0.0;rig.id_properties_ui(prop).update(min=0,max=1,description='0 = FK, 1 = IK; align IK target before switching')
 circle=customshape('WGT_Circle',[(math.cos(2*math.pi*i/32),0,math.sin(2*math.pi*i/32)) for i in range(32)],[(i,(i+1)%32) for i in range(32)])
 cube=customshape('WGT_Box',[(-1,-1,-1),(-1,-1,1),(-1,1,-1),(-1,1,1),(1,-1,-1),(1,-1,1),(1,1,-1),(1,1,1)],[(i,j) for i in range(8) for j in range(i+1,8) if bin(i^j).count('1')==1])
 diamond=customshape('WGT_Diamond',[(0,0,1),(1,0,0),(0,0,-1),(-1,0,0),(0,1,0),(0,-1,0)],[(i,(i+1)%4) for i in range(4)]+[(i,k) for i in range(4) for k in (4,5)])
 def drv(constraint,prop):
  fc=constraint.driver_add('influence');d=fc.driver;d.type='SCRIPTED';v=d.variables.new();v.name='ik';v.type='SINGLE_PROP';v.targets[0].id=rig;v.targets[0].data_path='["'+prop+'"]';d.expression='ik'
 for side in ['L','R']:
  for prefix,source,target,pole in [('Arm','forearm.','CTRL_Hand.','CTRL_ElbowPole.'),('Leg','shin.','CTRL_Foot.','CTRL_KneePole.')]:
   pb=rig.pose.bones[source+side];c=pb.constraints.new('IK');c.name=prefix+'_IK';c.target=rig;c.subtarget=target+side;c.pole_target=rig;c.pole_subtarget=pole+side;c.chain_count=2;c.use_stretch=False;c.influence=0;drv(c,'IK_'+prefix+'.'+side)
  f=rig.pose.bones['foot.'+side];c=f.constraints.new('COPY_ROTATION');c.name='Foot Roll';c.target=rig;c.subtarget='CTRL_FootRoll.'+side;c.owner_space='LOCAL';c.target_space='LOCAL';c.mix_mode='ADD'
 for n in ['root','hips','spine_01','spine_02','neck','head']:
  pb=rig.pose.bones[n];pb.custom_shape=circle;pb.use_custom_shape_bone_size=False;sz=.32 if n=='root' else .19 if n=='hips' else .12;pb.custom_shape_scale_xyz=(sz,sz,sz)
 for pb in rig.pose.bones:
  if pb.name.startswith('CTRL_'):
   pb.custom_shape=diamond if 'Pole' in pb.name else cube;pb.use_custom_shape_bone_size=False
   s=.045 if 'Pole' in pb.name else .07;pb.custom_shape_scale_xyz=(s,s,s)
 # Test endpoint tracking at two offsets without applying IK to the saved neutral pose.
 tests=[]
 for side in ['L','R']:
  for typ,bn,cn in [('Arm','forearm.','CTRL_Hand.'),('Leg','shin.','CTRL_Foot.')]:
   prop='IK_'+typ+'.'+side;rig[prop]=1.0;rig.update_tag();ctrl=rig.pose.bones[cn+side]
   ctrl.location=rig.data.bones[cn+side].matrix_local.to_3x3().inverted()@Vector((0,-.04,.035))
   bpy.context.view_layer.update();err=(rig.pose.bones[bn+side].tail-ctrl.head).length
   tests.append(dict(side=side,limb=typ,endpoint_error_m=round(err,5),pass_threshold_m=.03,pass_test=err<.03))
   rig[prop]=0.0;ctrl.location=(0,0,0);rig.update_tag();bpy.context.view_layer.update()
 for pb in rig.pose.bones:pb.rotation_euler=(0,0,0);pb.location=(0,0,0);pb.scale=(1,1,1)
 rig['rig_type']='FK + optional IK authoring controls; GLB runtime deform skeleton'
 rig['control_note']='IK controls are Blender-specific. Bake to deform skeleton when exporting IK-authored motion.'
 bpy.context.scene.frame_set(1);bpy.context.view_layer.update()
 bpy.ops.wm.save_as_mainfile(filepath=str(file))
 # Unity FBX: use deform meshes only and include armature; Blender controls not a Unity rig.
 active(rig)
 for o in bpy.context.scene.objects:
  if o.type=='MESH' and any(m.type=='ARMATURE' for m in o.modifiers):o.select_set(True)
 fbx=file.with_suffix('.fbx')
 bpy.ops.export_scene.fbx(filepath=str(fbx),use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,use_armature_deform_only=True,apply_unit_scale=True,bake_anim=True,bake_anim_use_all_actions=True,bake_anim_use_nla_strips=False)
 report.append(dict(file=str(file.relative_to(ROOT)),bones=len(rig.data.bones),ik_tests=tests,fbx=str(fbx.relative_to(ROOT))))
 print('RIG',file.name,tests,flush=True)
(ROOT/'qa/rig-controls.json').write_text(json.dumps(report,indent=2))

