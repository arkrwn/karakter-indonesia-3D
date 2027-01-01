import bpy,pathlib,json,re
ROOT=pathlib.Path(__file__).resolve().parents[2];DEST=ROOT/'catalog-v2';MODELS=DEST/'site/models'
def export(path,rig,parts):
 bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);bpy.context.view_layer.objects.active=rig
 for o in parts:o.select_set(True)
 bpy.ops.export_scene.gltf(filepath=str(path),use_selection=True,export_format='GLB',export_animations=False,export_skins=True,export_def_bones=True)
def slot(name):
 if name.startswith(('Kain','Trouser','Woven_Skirt','Fiber_Tassel','Tapis','White_Trousers')):return 'lower'
 if name.startswith('Cape_Cloth'):return 'cape'
 return 'upper'
def split(source,id,meta):
 bpy.ops.wm.open_mainfile(filepath=str(source));r=bpy.data.objects['IndoChar_Rig'];r.animation_data_clear()
 objects=[o for o in bpy.context.scene.objects if o.type=='MESH']
 if id=='lampung-pilot-outfits':
  objects=[o for o in objects if o.name.startswith(('Kurung','Collar','Gold_Button','Shoulder','White_Trousers','Trouser_Gold','Tapis','Cuff_gold'))]
 groups={}
 for o in objects:groups.setdefault(slot(o.name),[]).append(o)
 for name,obs in groups.items():
  path=MODELS/name/(id+'.glb');path.parent.mkdir(exist_ok=True)
  export(path,r,obs)
  coverage=[v for v in meta.get('coverage',[]) if v in (['torso','upperarm','forearm'] if name=='upper' else ['hips','thigh','shin'] if name=='lower' else [])]
  (path.with_suffix('.json')).write_text(json.dumps({**meta,'id':id,'category':name,'url':str(path.relative_to(DEST/'site')),'coverage':coverage,'parts':[o.name for o in obs],'status':'independently selectable garment segment'},indent=2))
 print('SPLIT',id,','.join(groups),flush=True)
for p in sorted((DEST/'source/modules/outfits').glob('*.blend')):
 meta=json.loads((MODELS/'outfits'/(p.stem+'.json')).read_text());split(p,p.stem,meta)
id='lampung-pilot-outfits';split(ROOT/'experiments/base-v2/lampung-v2/lampung-v2-rig.blend',id,json.loads((MODELS/'outfits'/(id+'.json')).read_text()))
print('CLOTHING SPLIT FINISHED')
