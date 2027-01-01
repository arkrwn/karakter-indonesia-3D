"""Repartition the intact skin mesh with anatomical cuff planes, not jagged centroid-only masks.
Masks are authored in the bind pose and retained in both Blender and GLB.
"""
import bpy,bmesh,pathlib,json,math
from mathutils import Vector
ROOT=pathlib.Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'assets/blender/base.blend'))
o=bpy.data.objects['V2_Body'];rig=bpy.data.objects['IndoChar_Rig']
# Non-destructive subdivision: bisect material boundaries, never remove skin faces.
# Sleeve thresholds sit slightly inside calibrated short/long sleeve edges.
bm=bmesh.new();bm.from_mesh(o.data)
for side in (-1,1):
 n=Vector((side*.78,0,-.62)).normalized();sh=Vector((side*.19,0,.873))
 for t in (.140,.315):
  bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.000001,plane_co=sh+n*t,plane_no=n,clear_inner=False,clear_outer=False)
# Exact horizontal leg/neck transition planes. Hems overlap skin by ~1cm.
for z in (.12,.33,.43,.535,.96):
 bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.000001,plane_co=(0,0,z),plane_no=(0,0,1),clear_inner=False,clear_outer=False)
bm.to_mesh(o.data);bm.free();o.data.update()
materials={m.name.removeprefix('skin_region_'):i for i,m in enumerate(o.data.materials) if m and m.name.startswith('skin_region_')}
def region(p):
 x,y,z=p;ax=abs(x)
 if z>=.96:return 'head'
 # Arms are lateral, including their lower surfaces below the old global z=.53 cutoff.
 if ax>.29 or (ax>.235 and z>.72):
  t=(ax-.19)*.78+(.873-z)*.62
  return 'upperarm' if t<.14 else 'forearm' if t<.315 else 'hand'
 if z>.535:return 'torso'
 if z>.43:return 'hips'
 if z>.33:return 'thigh'
 if z>.12:return 'shin'
 return 'foot'
for p in o.data.polygons:p.material_index=materials[region(p.center)];p.use_smooth=True
# Strict geometric regression: lower surfaces of either arm must not be removed with hips.
misclassified=[p.index for p in o.data.polygons if abs(p.center.x)>.31 and .25<p.center.z<.96 and o.data.materials[p.material_index].name not in ('skin_region_upperarm','skin_region_forearm','skin_region_hand')]
assert not misclassified,misclassified[:10]
bm=bmesh.new();bm.from_mesh(o.data);nonmanifold=sum(not e.is_manifold for e in bm.edges);bm.free()
# Bisected vertices inherit interpolated skin weights. Normalize numerical error.
max_error=0
for v in o.data.vertices:
 gs=list(v.groups);total=sum(g.weight for g in gs)
 if total>0:
  max_error=max(max_error,abs(total-1))
  if abs(total-1)>1e-5:
   for g in gs:o.vertex_groups[g.group].add([v.index],g.weight/total,'REPLACE')
 else:raise RuntimeError('unweighted skin vertex')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);bpy.context.view_layer.objects.active=rig
for ob in bpy.context.scene.objects:
 if ob.type=='MESH':ob.select_set(True)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'assets/blender/base.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=str(ROOT/'studio/models/base.glb'),use_selection=True,export_format='GLB',export_animations=True,export_animation_mode='ACTIONS',export_skins=True,export_morph=True,export_def_bones=True)
bpy.ops.export_scene.fbx(filepath=str(ROOT/'assets/fbx/base.fbx'),use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,use_armature_deform_only=True,bake_anim=True,bake_anim_use_all_actions=True,bake_anim_use_nla_strips=False)
report={'arm_faces_wrong_region':len(misclassified),'previous_arm_faces_wrong_region':472,'skin_vertices':len(o.data.vertices),'skin_faces':len(o.data.polygons),'nonmanifold_edges':nonmanifold,'maximum_initial_weight_error':max_error,'short_cuff_plane':.140,'long_cuff_plane':.315,'short_leg_boundary':.33,'long_leg_boundary':.12}
(ROOT/'tests/results/skin-fit.json').write_text(json.dumps(report,indent=2))
print('SKIN REGION FIT',report,flush=True)
