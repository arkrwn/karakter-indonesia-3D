import bpy,pathlib,math,json
from mathutils import Vector
from math import sin,cos,pi
root=pathlib.Path(__file__).resolve().parents[1]
defs={'smile':(.096,.014,1.081),'sad':(.072,.010,1.088),'flat':(.067,.004,1.091),'viseme_A':(.049,.043,1.095),'viseme_I':(.079,.018,1.095),'viseme_U':(.027,.021,1.095),'viseme_E':(.063,.029,1.095),'viseme_O':(.031,.047,1.095),'viseme_MBP':(.050,.003,1.09),'viseme_FV':(.056,.007,1.09),'viseme_LDT':(.045,.018,1.095),'viseme_SZCH':(.054,.012,1.092),'laugh':(.079,.047,1.095),'smirk':(.072,.005,1.095)}
for p in sorted((root/'characters/base').glob('*.blend')):
 bpy.ops.wm.open_mainfile(filepath=str(p));rig=bpy.data.objects['IndoChar_Rig'];head=bpy.data.objects['Head']
 old=bpy.data.objects.get('Mouth_Interior')
 if old:bpy.data.objects.remove(old,do_unlink=True)
 def mat(n,c,rough):
  m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rough;return m
 def patch(n,m,center,shapes,offset=.008,driver=None):
  S=48;R=7
  def coords(cx,z,w,h):
   pts=[(cx,z)]
   for i in range(1,R+1):
    for j in range(S):
     a=2*pi*j/S;pts.append((cx+w*i/R*cos(a),z+h*i/R*sin(a)))
   vs=[]
   for x,zz in pts:
    hit,loc,n,_=head.ray_cast(Vector((x,-1,zz)),Vector((0,1,0)));vs.append((x,loc.y-offset if hit else -.25,zz))
   return vs
  fs=[(0,1+j,1+(j+1)%S) for j in range(S)]
  for i in range(R-1):
   for j in range(S):a=1+i*S+j;b=1+i*S+(j+1)%S;fs.append((a,b,b+S,a+S))
  me=bpy.data.meshes.new(n);me.from_pydata(coords(*center,.0005,.0005),[],fs);me.materials.append(m);me.update();o=bpy.data.objects.new(n,me);bpy.context.scene.collection.objects.link(o);o.parent=rig
  md=o.modifiers.new('Skin','ARMATURE');md.object=rig;vg=o.vertex_groups.new(name='head');vg.add(list(range(len(me.vertices))),1,'REPLACE');o.shape_key_add(name='Basis',from_mix=False)
  for key,(cx,z,w,h) in shapes.items():
   k=o.shape_key_add(name=key,from_mix=False);k.value=0
   for a,b in zip(k.data,coords(cx,z,w,h)):a.co=b
   if driver:
    f=k.driver_add('value');dr=f.driver;dr.type='SCRIPTED';v=dr.variables.new();v.name='shape';v.type='SINGLE_PROP';v.targets[0].id_type='KEY';v.targets[0].id=driver;v.targets[0].data_path='key_blocks["'+key+'"].value';dr.expression='shape'
  return o
 mouthdriver=bpy.data.objects['Mouth'].data.shape_keys
 cavity=mat('Oral_Cavity_Dark',(.025,.004,.007),.74);teeth=mat('Tooth_Cream',(.78,.70,.57),.55);tongue=mat('Tongue_Rose',(.33,.06,.07),.54)
 patch('Mouth_Interior',cavity,(0,1.092),{n:(0,z,w,h) for n,(w,h,z) in defs.items()},.009,mouthdriver)
 t={n:(0,z+h*.50,w*.75,max(.0005,h*.22)) if n in ['laugh','viseme_A','viseme_I','viseme_E','viseme_FV','viseme_LDT'] else (0,z,.0005,.0005) for n,(w,h,z) in defs.items()}
 patch('Mouth_Teeth',teeth,(0,1.092),t,.013,mouthdriver)
 t={n:(0,z-h*.55,w*.48,max(.0005,h*.24)) if n in ['laugh','viseme_A','viseme_LDT'] else (0,z,.0005,.0005) for n,(w,h,z) in defs.items()}
 patch('Mouth_Tongue',tongue,(0,1.092),t,.013,mouthdriver)
 ink=mat('Pupil',(.014,.007,.003),.38);tear=mat('Tear',(.14,.49,.71),.3);blush=mat('Blush',(.56,.14,.12),.64)
 for side,s in [('L',1),('R',-1)]:
  cx=s*.139
  patch('Eye_Pupil.'+side,ink,(cx,1.215),{'wide':(cx,1.215,.013,.022)},.012,bpy.data.objects['Eye.'+side].data.shape_keys)
  patch('Eye_Tear.'+side,tear,(cx+s*.025,1.176),{'cry':(cx+s*.035,1.146,.022,.055)},.012)
  patch('Cheek.'+side,blush,(s*.189,1.139),{'blush':(s*.189,1.139,.045,.020)},.009)
 # refine body weights to avoid torso collapse from upper-arm influence.
 body=bpy.data.objects['Body'];names=[g.name for g in body.vertex_groups];groups={g.name:g for g in body.vertex_groups}
 def dist(v,b):
  a,c=b.head_local,b.tail_local;e=c-a;t=max(0,min(1,(v-a).dot(e)/max(1e-8,e.length_squared)));return (v-a-t*e).length
 for v in body.data.vertices:
  x,y,z=body.matrix_local@v.co;pnt=Vector((x,y,z));side='L' if x>0 else 'R'
  if z>.62 and abs(x)<.205:
   cand=['spine_01','spine_02','neck','hips'];f=max(0,min(1,(abs(x)-.155)/.05))*max(0,min(1,(z-.77)/.08))
   if f>.01:cand+=['clavicle.'+side]
   ds=sorted((dist(pnt,rig.data.bones[n]),n) for n in cand);w=[(math.exp(-((d-ds[0][0])/.063)**2),n) for d,n in ds[:4]];total=sum(a for a,_ in w)
   for g in groups.values():g.remove([v.index])
   for a,n in w:groups[n].add([v.index],a/total,'REPLACE')
 bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(p))
 bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);bpy.context.view_layer.objects.active=rig
 for o in bpy.context.scene.objects:
  if o.type=='MESH' and any(m.type=='ARMATURE' for m in o.modifiers):o.select_set(True)
 bpy.ops.export_scene.gltf(filepath=str(p.with_suffix('.glb')),use_selection=True,export_format='GLB',export_animations=True,export_animation_mode='ACTIONS',export_skins=True,export_morph=True,export_def_bones=True)
 bpy.ops.export_scene.fbx(filepath=str(p.with_suffix('.fbx')),use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,use_armature_deform_only=True,bake_anim=True,bake_anim_use_all_actions=True,bake_anim_use_nla_strips=False)
 print('REFINED',p.name,flush=True)

