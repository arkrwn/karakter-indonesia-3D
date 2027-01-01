import bpy,pathlib,json,math
root=pathlib.Path(__file__).resolve().parents[1];results=[]
for name in ['17-jubah-pahlawan','06-lampung','03-jawa']:
 p=root/'assets/outfits'/(name+'.blend');bpy.ops.wm.open_mainfile(filepath=str(p));sc=bpy.context.scene
 cloth=[o for o in sc.objects if o.type=='MESH' and any(m.type=='CLOTH' for m in o.modifiers)]
 def sample():
  dep=bpy.context.evaluated_depsgraph_get();out={}
  for o in cloth:
   e=o.evaluated_get(dep);mesh=e.to_mesh();verts=[tuple(e.matrix_world@v.co) for v in mesh.vertices];e.to_mesh_clear();out[o.name]=verts
  return out
 sc.frame_set(1);start=sample()
 for i in range(2,13):sc.frame_set(i);bpy.context.view_layer.update()
 end=sample();checks=[]
 for n,v in end.items():
  finite=all(math.isfinite(c) for a in v for c in a)
  maxmovement=max(math.dist(a,b) for a,b in zip(start[n],v))
  checks.append({'mesh':n,'vertices':len(v),'finite':finite,'max_motion_m':maxmovement,'numerical_smoke_pass':finite and maxmovement<1.5})
 results.append({'outfit':name,'frames':12,'checks':checks})
 print('CLOTH',name,checks,flush=True)
(root/'qa/cloth-validation.json').write_text(json.dumps(results,indent=2))
