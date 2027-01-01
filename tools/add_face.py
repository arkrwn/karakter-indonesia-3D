import bpy,pathlib,json,math
from mathutils import Vector
from math import pi,cos,sin
root=pathlib.Path(__file__).resolve().parents[1]
# Filled oral silhouette under line-mesh outline; morph targets stay editable and exportable.
# This stylized mesh is not a photoreal anatomical mouth cavity.
defs={'smile':(.096,.014,1.081),'sad':(.072,.010,1.088),'flat':(.067,.004,1.091),'viseme_A':(.049,.043,1.095),'viseme_I':(.079,.018,1.095),'viseme_U':(.027,.021,1.095),'viseme_E':(.063,.029,1.095),'viseme_O':(.031,.047,1.095),'viseme_MBP':(.050,.003,1.09),'viseme_FV':(.056,.007,1.09),'viseme_LDT':(.045,.018,1.095),'viseme_SZCH':(.054,.012,1.092),'laugh':(.079,.047,1.095),'smirk':(.072,.005,1.095)}
for p in sorted((root/'characters/base').glob('*.blend')):
 bpy.ops.wm.open_mainfile(filepath=str(p));rig=bpy.data.objects['IndoChar_Rig'];head=bpy.data.objects['Head']
 if bpy.data.objects.get('Mouth_Interior'):continue
 m=bpy.data.materials.new('Oral_Cavity');m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.035,.006,.008,1);bs.inputs['Roughness'].default_value=.62
 def coords(w,h,z):
  points=[(0,z)]+[(w*cos(2*pi*i/48),z+h*sin(2*pi*i/48)) for i in range(48)]
  vs=[]
  for x,zp in points:
   hit,v,n,_=head.ray_cast(Vector((x,-1,zp)),Vector((0,1,0)));vs.append((x,v.y-.0025 if hit else -.25,zp))
  return vs
 vs=coords(.0008,.0008,1.092);fs=[(0,i+1,1+(i+1)%48) for i in range(48)]
 me=bpy.data.meshes.new('Mouth_Interior_mesh');me.from_pydata(vs,[],fs);me.materials.append(m);me.update();o=bpy.data.objects.new('Mouth_Interior',me);bpy.context.scene.collection.objects.link(o)
 o.parent=rig;mod=o.modifiers.new('Skin','ARMATURE');mod.object=rig;vg=o.vertex_groups.new(name='head');vg.add(list(range(len(vs))),1,'REPLACE')
 o.shape_key_add(name='Basis',from_mix=False)
 for n,(w,h,z) in defs.items():
  key=o.shape_key_add(name=n,from_mix=False);key.value=0
  for a,b in zip(key.data,coords(w,h,z)):a.co=b
 # Name-matched drivers in Blender from Mouth outline, default neutral. GLB morph controls are independent.
 for k in list(o.data.shape_keys.key_blocks)[1:]:
  f=k.driver_add('value');dr=f.driver;dr.type='SCRIPTED';v=dr.variables.new();v.name='shape';v.type='SINGLE_PROP';v.targets[0].id_type='KEY';v.targets[0].id=bpy.data.objects['Mouth'].data.shape_keys;v.targets[0].data_path='key_blocks["'+k.name+'"].value';dr.expression='shape'
 bpy.ops.wm.save_as_mainfile(filepath=str(p))
 # Export portable deform-only result: hide helper widgets, select skin and rig, bake FK actions.
 bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);bpy.context.view_layer.objects.active=rig
 for ob in bpy.context.scene.objects:
  if ob.type=='MESH' and any(m.type=='ARMATURE' for m in ob.modifiers):ob.select_set(True)
 for ob in bpy.context.scene.objects:
  if ob.type=='MESH' and ob.data.shape_keys and ob.name!='Mouth_Interior':
   for k in list(ob.data.shape_keys.key_blocks)[1:]:k.value=0
 bpy.context.view_layer.update()
 bpy.ops.export_scene.gltf(filepath=str(p.with_suffix('.glb')),use_selection=True,export_format='GLB',export_animations=True,export_animation_mode='ACTIONS',export_skins=True,export_morph=True,export_def_bones=True)
 bpy.ops.export_scene.fbx(filepath=str(p.with_suffix('.fbx')),use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,use_armature_deform_only=True,bake_anim=True,bake_anim_use_all_actions=True,bake_anim_use_nla_strips=False)
 print('FACE',p.name,flush=True)

