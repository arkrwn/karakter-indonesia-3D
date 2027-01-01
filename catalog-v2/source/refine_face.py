import bpy,pathlib,math,json
from mathutils import Vector
from math import pi,cos,sin
ROOT=pathlib.Path(__file__).resolve().parents[2];DEST=ROOT/'catalog-v2'
bpy.ops.wm.open_mainfile(filepath=str(DEST/'source/base-v2.blend'))
body=bpy.data.objects['V2_Body'];rig=bpy.data.objects['IndoChar_Rig']
# Keep approved neutral line-art face exactly; additional filled facial shapes only appear when selected.
def material(name,rgb):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*rgb,1);m.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.68;return m
ink=material('Expression_Ink',(.032,.012,.008));white=material('Eye_Ivory',(.80,.74,.64));iris=material('Eye_Iris',(.035,.017,.010));mouth=material('Mouth_Cavity',(.065,.008,.012));teeth=material('Teeth_Ivory',(.88,.79,.67))
def project(x,z,depth):
 hit,p,n,_=body.ray_cast(Vector((x,-1,z)),Vector((0,1,0)))
 return (x,p.y-depth if hit else -.30-depth,z)
def ellipse(cx,cz,rx,rz,depth,tilt=0):
 out=[project(cx,cz,depth)]
 for i in range(48):
  t=2*pi*i/48;x=rx*cos(t);z=rz*sin(t);out.append(project(cx+x,cz+z+tilt*x,depth))
 return out
def face_obj(name,mat,cx,cz,depth,targets):
 vs=ellipse(cx,cz,.0006,.0006,depth);fs=[(0,1+i,1+(i+1)%48) for i in range(48)]
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.materials.append(mat);me.update();o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);o.parent=rig;vg=o.vertex_groups.new(name='head');vg.add(list(range(len(vs))),1,'REPLACE');md=o.modifiers.new('Skin','ARMATURE');md.object=rig
 o.shape_key_add(name='Basis',from_mix=False)
 for key,(rx,rz,dy,dx,tilt) in targets.items():
  k=o.shape_key_add(name=key,from_mix=False)
  for a,b in zip(k.data,ellipse(cx+dx,cz+dy,rx,rz,depth,tilt)):a.co=b
 return o
for side,sign,cx,cz in [('L',-1,-.143,1.225),('R',1,.137,1.225)]:
 # The neutral arched eyes remain; open expressive eyes have matching layer geometry.
 face_obj('Eye_White_'+side,white,cx,cz,.004,{'wide':(.055,.051,0,0,0),'angry':(.050,.024,-.004,0,sign*.16),'sad':(.048,.027,-.004,0,-sign*.18),'squint':(.043,.006,0,0,0)})
 face_obj('Eye_Iris_'+side,iris,cx,cz,.007,{'wide':(.022,.032,0,0,0),'angry':(.020,.019,-.004,0,0),'sad':(.019,.021,-.004,0,0),'squint':(.018,.004,0,0,0)})
 face_obj('Eye_Highlight_'+side,white,cx-.009,cz+.012,.009,{'wide':(.006,.007,0,0,0),'angry':(.004,.004,-.01,0,0),'sad':(.004,.004,-.01,0,0)})
 # Collapse old arc in open eyes; other targets preserve line-shape expressions.
 o=bpy.data.objects['Eye_'+side]
 for key in ['wide','angry','sad']:
  k=o.data.shape_keys.key_blocks.get(key)
  if k:
   for v in k.data:v.co=project(cx,cz+.052,.001)
defs={'laugh':(.061,.040,0,0,0),'viseme_A':(.043,.042,0,0,0),'viseme_I':(.061,.012,0,0,0),'viseme_U':(.023,.024,0,0,0),'viseme_E':(.054,.025,0,0,0),'viseme_O':(.028,.042,0,0,0),'viseme_FV':(.047,.010,0,0,0),'viseme_LDT':(.044,.018,0,0,0),'viseme_SZCH':(.058,.012,0,0,0)}
face_obj('Mouth_Interior_V2',mouth,-.003,1.075,.005,defs)
face_obj('Mouth_Teeth_V2',teeth,-.003,1.075,.007,{'laugh':(.047,.009,.021,0,0),'viseme_I':(.047,.006,.003,0,0),'viseme_E':(.040,.006,.011,0,0),'viseme_FV':(.043,.006,.004,0,0),'viseme_SZCH':(.046,.004,.004,0,0)})
# Old line meshes no longer obscure cavity when mouth opens; hold closed neutral smile and other non-open expressions.
o=bpy.data.objects['Mouth_Neutral']
for name in defs:
 k=o.data.shape_keys.key_blocks.get(name)
 if k:
  for v in k.data:v.co=project(-.003,1.075,.002)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);bpy.context.view_layer.objects.active=rig
for o in bpy.context.scene.objects:
 if o.type=='MESH':o.select_set(True)
bpy.ops.wm.save_as_mainfile(filepath=str(DEST/'source/base-v2.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=str(DEST/'site/models/base-v2.glb'),use_selection=True,export_format='GLB',export_animations=True,export_animation_mode='ACTIONS',export_skins=True,export_morph=True,export_def_bones=True)
bpy.ops.export_scene.fbx(filepath=str(DEST/'source/base-v2.fbx'),use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,use_armature_deform_only=True,bake_anim=True,bake_anim_use_all_actions=True,bake_anim_use_nla_strips=False)
print('FACE V2 REFINED')
