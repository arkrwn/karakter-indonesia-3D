import bpy,pathlib,json,re
ROOT=pathlib.Path(__file__).resolve().parents[2];DEST=ROOT/'catalog-v2';MODELS=DEST/'site/models'
# Preserve exact corrected Lampung pilot as an additional integrated preview preset.
pilot=ROOT/'experiments/base-v2/lampung-v2/lampung-v2-rig.blend'
def select(r,obs):
 bpy.ops.object.select_all(action='DESELECT');r.select_set(True);bpy.context.view_layer.objects.active=r
 for o in obs:o.select_set(True)
def join_by_material(objects):
 groups={}
 for o in objects:
  key=tuple(m.name for m in o.data.materials if m);groups.setdefault(key,[]).append(o)
 out=[]
 for k,obs in groups.items():
  bpy.ops.object.select_all(action='DESELECT')
  for o in obs:o.select_set(True)
  bpy.context.view_layer.objects.active=obs[0]
  if len(obs)>1:bpy.ops.object.join()
  o=bpy.context.object;o.name='Batch_'+re.sub('[^a-zA-Z0-9_]','_',k[0] if k else 'default');out.append(o)
 return out
def export(path,r,parts):
 select(r,parts);bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,export_animations=False,export_morph=True,export_skins=True,export_yup=True,export_def_bones=True)
# Extract independently interchangeable, calibrated pilot pieces in exact rest pose.
bpy.ops.wm.open_mainfile(filepath=str(pilot));r=bpy.data.objects['IndoChar_Rig'];r.animation_data_clear()
parts=[o for o in bpy.context.scene.objects if o.type=='MESH']
classify={'outfits':('Kurung','Collar','Gold_Button','Shoulder','White_Trousers','Trouser_Gold','Tapis','Cuff_gold'), 'headwear':('Kopeah_',),'necklace':('Necklace','Crescent'), 'footwear':('Selop',),'bracelet':('Armlet',),'belt':('Gold_Belt','Belt_Emblem')}
for cat,prefix in classify.items():
 subset=[o for o in parts if o.name.startswith(prefix)]
 if not subset:raise ValueError(cat)
 # Native source is existing full pilot; public modular export selects this slot only.
 path=MODELS/cat/('lampung-pilot-'+cat+'.glb');path.parent.mkdir(exist_ok=True)
 export(path,r,subset)
 (path.with_suffix('.json')).write_text(json.dumps({'id':path.stem,'category':cat,'references':[6,56],'url':str(path.relative_to(DEST/'site')),'region':'lampung','role':'pria','style':'pilot-verified','parts':[o.name for o in subset],'coverage':['torso','hips','thigh','shin','upperarm','forearm'] if cat=='outfits' else ['foot'] if cat=='footwear' else [],'status':'calibrated pilot pieces; original integrated test separately'},indent=2))
# Draw-call reduction, preserve source scenes untouched. Keep rig weights and materials.
for p in sorted((DEST/'source/modules').glob('*/*.blend')):
 path=MODELS/p.parent.name/(p.stem+'.glb')
 bpy.ops.wm.open_mainfile(filepath=str(p));r=bpy.data.objects['IndoChar_Rig']
 obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
 before=len(obs)
 if not obs:raise ValueError(str(p))
 obs=join_by_material(obs)
 export(path,r,obs)
 print('OPTIMIZED',p.parent.name,p.stem,before,len(obs),flush=True)
print('OPTIMIZATION FINISHED',flush=True)
