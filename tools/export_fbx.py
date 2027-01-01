import bpy,pathlib,json
ROOT=pathlib.Path(__file__).resolve().parents[1];dest=ROOT/'assets/fbx'
report=[]
for p in sorted((ROOT/'assets/blender/modules').glob('*/*.blend')):
 out=dest/p.parent.name/(p.stem+'.fbx')
 if out.exists() and out.stat().st_size>1000:continue
 out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.wm.open_mainfile(filepath=str(p));rig=bpy.data.objects['IndoChar_Rig'];rig.animation_data_clear()
 bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);bpy.context.view_layer.objects.active=rig
 for o in bpy.context.scene.objects:
  if o.type=='MESH':o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out),use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,use_armature_deform_only=True,bake_anim=False,path_mode='COPY',embed_textures=True)
 print('FBX',p.parent.name,p.stem,out.stat().st_size,flush=True)
# Roundtrip selected engine-exchange files in Blender (not a substitute for Unity or Unreal import).
for p in [ROOT/'assets/fbx/base.fbx',dest/'outfits/lampung-wanita.fbx',dest/'headwear/lampung-wanita-headwear.fbx',dest/'hair/56-sanggul-adat-low.fbx']:
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(p));meshes=[o for o in bpy.context.scene.objects if o.type=='MESH'];rigs=[o for o in bpy.context.scene.objects if o.type=='ARMATURE']
 assert meshes and rigs,p
 report.append({'file':str(p.relative_to(ROOT)),'meshes':len(meshes),'rigs':len(rigs),'bones':len(rigs[0].data.bones),'actions':len(bpy.data.actions)})
(ROOT/'tests/results/fbx-roundtrip.json').write_text(json.dumps(report,indent=2));print('FBX EXPORT AND ROUNDTRIP COMPLETE',flush=True)
