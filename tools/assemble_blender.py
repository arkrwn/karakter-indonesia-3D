"""Assemble a browser configuration into a single editable Blender scene.
Usage: blender -b --python tools/assemble_blender.py -- --region lampung --role wanita --output /tmp/lampung.blend
Or --config config.json exported from Studio. Optional --glb /path and --fbx /path.
"""
import bpy,bmesh,pathlib,sys,json,argparse,math
from mathutils import Matrix,Vector,Quaternion
ROOT=pathlib.Path(__file__).resolve().parents[1];SITE=ROOT/'studio'
parser=argparse.ArgumentParser();parser.add_argument('--config');parser.add_argument('--region',default='lampung');parser.add_argument('--role',choices=['pria','wanita'],default='wanita');parser.add_argument('--output',required=True);parser.add_argument('--glb');parser.add_argument('--fbx');args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
catalog=json.loads((SITE/'catalog.json').read_text());lookup={(m['category'],m['id']):m for m in catalog['modules']}
slots=['hair','outfits','upper','lower','cape','headwear','necklace','belt','bracelet','sash','footwear','earrings','heritage-prop']
if args.config:st=json.loads(pathlib.Path(args.config).read_text())
else:
 role=args.role;key=args.region+'-'+role
 st={'region':args.region,'role':role,'skin':2,'slots':{s:(key if s=='outfits' else key+'-'+s) for s in slots},'extras':[]}
 if role=='wanita':st['slots']['hair']='56-sanggul-adat-low'
 else:st['slots']['hair']=''
 st['slots']['upper']=st['slots']['lower']=st['slots']['cape']=''
chosen=st['slots'];mods=[]
if any(chosen.get(s) for s in ['upper','lower','cape']):
 for s in ['upper','lower','cape']:
  m=lookup.get((s,chosen.get(s) or chosen.get('outfits')))
  if m:mods.append(m)
else:
 m=lookup.get(('outfits',chosen.get('outfits')))
 if m:mods.append(m)
for s in slots:
 if s in ['outfits','upper','lower','cape']:continue
 m=lookup.get((s,chosen.get(s)))
 if m:mods.append(m)
mods.extend(lookup[('accessories',x)] for x in st.get('extras',[]) if ('accessories',x) in lookup)
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'assets/blender/base.blend'));rig=bpy.data.objects['IndoChar_Rig'];body=bpy.data.objects['V2_Body'];hidden=set()
def active(o):bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
def source_path(m):
 cat=m['category'];key=m['id']
 if key.startswith('lampung-pilot-'):return ROOT/'assets/authoring/lampung/lampung-v2-rig.blend'
 if cat in ('upper','lower','cape'):cat='outfits'
 return ROOT/'assets/blender/modules'/cat/(key+'.blend')
for m in mods:
 p=source_path(m);names=set(m['parts'])
 with bpy.data.libraries.load(str(p),link=False) as (src,dst):
  wanted=[n for n in src.objects if n in names]
  dst.objects=wanted
 if len(wanted)!=len(names):raise RuntimeError('Source parts missing for '+m['id']+': '+str(names-set(wanted)))
 for o in dst.objects:
  if o.type!='MESH':continue
  srcRig=o.parent if o.parent and o.parent.type=='ARMATURE' else next((md.object for md in o.modifiers if md.type=='ARMATURE'),None)
  if srcRig:
   missing=[b for b in srcRig.data.bones if b.name not in rig.data.bones]
   if missing:
    active(rig);bpy.ops.object.mode_set(mode='EDIT')
    for b in missing:
     nb=rig.data.edit_bones.new(b.name);nb.head=b.head_local;nb.tail=b.tail_local;nb.matrix=b.matrix_local;nb.length=b.length;nb.use_deform=b.use_deform
     if b.parent:nb.parent=rig.data.edit_bones.get(b.parent.name)
    bpy.ops.object.mode_set(mode='OBJECT')
  local=o.matrix_basis.copy();parentinv=o.matrix_parent_inverse.copy();bpy.context.scene.collection.objects.link(o);o.parent=rig;o.matrix_parent_inverse=parentinv;o.matrix_basis=local
  for md in o.modifiers:
   if md.type=='ARMATURE':md.object=rig
  o.name=m['category']+'_'+o.name
 hidden.update(m.get('coverage',[]))
# Keep the connected skin shell. Apply the same smooth bind-space fitting as Studio.
import importlib.util
spec=importlib.util.spec_from_file_location('skin_fit', pathlib.Path(__file__).with_name('skin_fit.py'))
fit=importlib.util.module_from_spec(spec);spec.loader.exec_module(fit)
for v in body.data.vertices:
 x,y,z=v.co; xx,zz,ny=fit.fit_skin_point(x,z,-y,hidden);v.co=(xx,-ny,zz)
body.data.update()
# Recolor skin vertex colors while retaining underwear color.
palette=['e2b99c','cda17b','ae6a47','835136','503329']
def lin(v):v/=255;return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
def rgb(s):return tuple(lin(int(s[i:i+2],16)) for i in (0,2,4))
c=rgb(palette[int(st.get('skin',2))]);orig=rgb(palette[2]);attr=body.data.color_attributes.active_color
for v in attr.data:
 r,g,b,a=v.color
 if r>g*1.5 and g>b*1.4:v.color=(r*c[0]/orig[0],g*c[1]/orig[1],b*c[2]/orig[2],a)
# Cleanup unlinked imported armature objects (only new transient data).
for obj in list(bpy.data.objects):
 if obj!=rig and obj.type=='ARMATURE' and obj.name not in bpy.context.scene.objects:bpy.data.objects.remove(obj,do_unlink=True)
# Apply expression controls when configuration was copied from web.
expr=st.get('expression','neutral');maps={'happy':{'Mouth':{'smile':1},'Brow':{'brow_raise':.65}},'smile':{'Mouth':{'smile':1}},'surprise':{'Eye':{'wide':1},'Brow':{'brow_raise':1},'Mouth':{'viseme_O':1}},'angry':{'Eye':{'angry':1},'Brow':{'brow_frown':1},'Mouth':{'flat':1}},'sad':{'Eye':{'sad':1},'Brow':{'brow_sad':1},'Mouth':{'sad':1}}}
for o in bpy.context.scene.objects:
 if o.type!='MESH' or not o.data.shape_keys:continue
 group=next((g for g in ['Mouth','Eye','Brow'] if o.name.startswith(g)),None)
 for k in list(o.data.shape_keys.key_blocks)[1:]:
  k.value=(1 if k.name=='viseme_'+st['viseme'] else 0) if group=='Mouth' and st.get('viseme') else maps.get(expr,{}).get(group,{}).get(k.name,0)
# Begin in rest pose with all actions retained in Action Editor.
if rig.animation_data:rig.animation_data.action=None
bpy.context.scene.frame_set(1)
for screen in bpy.data.screens:
 for a in screen.areas:
  if a.type=='VIEW_3D':
   a.spaces.active.shading.type='MATERIAL';a.spaces.active.region_3d.view_distance=3.7;a.spaces.active.region_3d.view_location=(0,0,.92);a.spaces.active.region_3d.view_rotation=Quaternion((1,0,0),math.pi/2)
bpy.context.preferences.filepaths.save_version=0;active(rig)
for o in bpy.context.scene.objects:
 if o.type=='MESH':o.select_set(True)
bpy.ops.wm.save_as_mainfile(filepath=str(pathlib.Path(args.output).resolve()),compress=True)
if args.glb:bpy.ops.export_scene.gltf(filepath=str(pathlib.Path(args.glb).resolve()),use_selection=True,export_format='GLB',export_animations=True,export_animation_mode='ACTIONS',export_skins=True,export_morph=True,export_def_bones=True)
if args.fbx:bpy.ops.export_scene.fbx(filepath=str(pathlib.Path(args.fbx).resolve()),use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,use_armature_deform_only=True,bake_anim=True,bake_anim_use_all_actions=True,bake_anim_use_nla_strips=False,path_mode='COPY',embed_textures=True)
print('ASSEMBLED',len(mods),'modules',len(rig.data.bones),'bones',len(bpy.data.actions),'actions')
