import bpy,pathlib,json,math
root=pathlib.Path(__file__).resolve().parents[1];results=[]
for p in sorted((root/'assets/outfits').glob('*.blend')):
 bpy.ops.wm.open_mainfile(filepath=str(p));s=bpy.context.scene;body=bpy.data.objects['Body'];targets=[]
 for ob in s.objects:
  if ob.type!='MESH' or not (ob.name.startswith('Kain_Wrap') or ob.name.startswith('Selendang') or ob.name.startswith('Cape_Cloth')):continue
  if not any(m.type=='CLOTH' for m in ob.modifiers):
   vg=ob.vertex_groups.new(name='Cloth_Pin');coords=[(ob.matrix_world@v.co).z for v in ob.data.vertices];zmax=max(coords);zmin=min(coords)
   for i,z in enumerate(coords):
    fac=max(0,min(1,(z-(zmax-(zmax-zmin)*.25))/max((zmax-zmin)*.25,1e-6)))
    if fac>0:vg.add([i],fac,'REPLACE')
   m=ob.modifiers.new('Secondary Cloth','CLOTH');m.settings.vertex_group_mass=vg.name;m.settings.mass=.22;m.settings.tension_stiffness=18;m.settings.compression_stiffness=15;m.settings.shear_stiffness=12;m.settings.bending_stiffness=.7;m.settings.quality=6;m.collision_settings.use_collision=True;m.collision_settings.distance_min=.006;m.collision_settings.use_self_collision=True
  targets.append(ob)
 if targets:
  if not any(m.type=='COLLISION' for m in body.modifiers):body.modifiers.new('Body_Collision','COLLISION')
  body.collision.thickness_outer=.005
  for ob in targets:ob['Runtime_Physics']='Blender cloth with pin weights and body collision; bake per shot or implement engine solver'
  s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True)
  results.append({'outfit':p.stem,'simulated_meshes':[o.name for o in targets],'body_collision':True})
  meta=p.with_suffix('.json');d=json.loads(meta.read_text());d['cloth_simulation']='Blender cloth modifiers, pin weights and body collider on '+', '.join(o.name for o in targets)+'. GLB contains skinned rest geometry; physics must be baked or run in target engine.';meta.write_text(json.dumps(d,indent=2))
(root/'qa/cloth-setup.json').write_text(json.dumps(results,indent=2))
print('CLOTH SETUP',len(results),'outfits')
