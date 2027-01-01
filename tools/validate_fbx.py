import bpy,json,pathlib
root=pathlib.Path(__file__).resolve().parents[1];res=[]
for p in sorted((root/'characters/base').glob('*.fbx')):
 try:
  bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(p))
  rigs=[o for o in bpy.context.scene.objects if o.type=='ARMATURE'];meshes=[o for o in bpy.context.scene.objects if o.type=='MESH'];skinned=[o for o in meshes if any(m.type=='ARMATURE' for m in o.modifiers)];keys=sum(max(0,len(o.data.shape_keys.key_blocks)-1) for o in meshes if o.data.shape_keys)
  r=dict(file=str(p.relative_to(root)),armatures=len(rigs),skinned_meshes=len(skinned),bones=sum(len(a.data.bones) for a in rigs),shape_keys=keys,actions=len(bpy.data.actions),pass_test=bool(rigs and skinned and keys>0 and bpy.data.actions))
 except Exception as e:r=dict(file=str(p.relative_to(root)),pass_test=False,error=str(e))
 res.append(r);print('FBX',r,flush=True)
(root/'qa/fbx-validation.json').write_text(json.dumps(res,indent=2))
