import bpy,pathlib,json,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import sin,cos,pi
ROOT=pathlib.Path(__file__).resolve().parents[1];DEST=ROOT;MODELS=DEST/'studio/models';SOURCE=DEST/'assets/blender/modules/hair'
bpy.ops.wm.open_mainfile(filepath=str(DEST/'assets/blender/base.blend'))
head=bpy.data.objects['V2_Body'];tree=BVHTree.FromPolygons([v.co for v in head.data.vertices],[tuple(p.vertices) for p in head.data.polygons]);ctr=Vector((0,.025,1.27))
ns={'__file__':str(ROOT/'tools/lib/build_hair.py'),'__name__':'hair_helpers'}
exec((ROOT/'tools/lib/build_hair.py').read_text(),ns)
def fitpoint(p,offset=.01):
 p=Vector(p);direction=(p-ctr).normalized();hit,n,i,d=tree.ray_cast(ctr,direction,1)
 if hit is None or hit.z<.97:return p
 return hit+direction*offset
def export(path,rig,obs):
 bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);bpy.context.view_layer.objects.active=rig
 for o in obs:o.select_set(True)
 bpy.ops.export_scene.gltf(filepath=str(path),use_selection=True,export_format='GLB',export_animations=False,export_skins=True,export_def_bones=True)
bpy.context.preferences.filepaths.save_version=0
# Fit the scalp surface exactly to V2, preserving independently sculpted locks and secondary rig.
for p in sorted(SOURCE.glob('*.blend')):
 bpy.ops.wm.open_mainfile(filepath=str(p));rig=bpy.data.objects['IndoChar_Rig'];ob=bpy.data.objects.get('Scalp')
 if not ob:continue
 for v in ob.data.vertices:v.co=ob.matrix_local.inverted()@fitpoint(ob.matrix_local@v.co,.009)
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True)
 obs=[o for o in bpy.context.scene.objects if o.type=='MESH'];export(MODELS/'hair'/(p.stem+'.glb'),rig,obs)
 print('FITTED',p.stem,flush=True)
# Low traditional bun is designed to sit below the 360-degree crown band, not through it.
bpy.ops.wm.open_mainfile(filepath=str(DEST/'assets/blender/base.blend'));rig=bpy.data.objects['IndoChar_Rig'];rig.animation_data_clear()
for ob in list(bpy.context.scene.objects):
 if ob.type=='MESH':bpy.data.objects.remove(ob,do_unlink=True)
for a in list(bpy.data.actions):bpy.data.actions.remove(a)
mat=ns['mat'];mesh=ns['mesh'];bind=ns['bind'];ell=ns['ell'];swept=ns['swept'];m=mat('Low_Bun_Chestnut',(.16,.085,.045),.56)
vs=[];fs=[];nt=96;nr=40
for i in range(nr+1):
 for j in range(nt):
  a=2*pi*j/nt;front=max(0,-sin(a));back=max(0,sin(a));end=1.60+(1.01-1.6)*front**3+(2.10-1.6)*back**3;t=.012+(end-.012)*i/nr
  p=(.32*sin(t)*cos(a),.025+.30*sin(t)*sin(a),1.27+.33*cos(t));v=fitpoint(p,.009+.0025*sin(16*a+5*t));vs.append(tuple(v))
for i in range(nr):
 for j in range(nt):a=i*nt+j;b=i*nt+(j+1)%nt;fs.append((a,b,b+nt,a+nt))
obs=[bind(mesh('Fitted_Low_Bun_Scalp',vs,fs,m),rig,'head')]
obs.append(bind(ell('Sanggul_Low',(0,.355,1.207),(.145,.122,.125),m),rig,'head'))
# Decorative sculpted ridges follow the bun, with continuous silhouette below crown.
for j in range(7):
 a=j*2*pi/7
 pts=[(.115*cos(a),.405,1.207+.1*sin(a)),(.082*cos(a+.55),.455,1.207+.071*sin(a+.55)),(.01*cos(a+1),.474,1.207+.01*sin(a+1))]
 obs.append(bind(swept('Sanggul_Ridge',pts,[.018,.016,.006],m,12,.65),rig,'head'))
id='56-sanggul-adat-low';path=MODELS/'hair'/(id+'.glb');export(path,rig,obs);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/(id+'.blend')),compress=True)
path.with_suffix('.json').write_text(json.dumps({'id':id,'category':'hair','references':[57,59,61,63,65,67,69,71,73,75,77,79,81],'url':str(path.relative_to(DEST/'studio')),'parts':[o.name for o in obs],'secondary_chains':[],'status':'V2 surface-fitted low bun compatible with traditional crown bands'},indent=2))
print('HAIR FIT FINISHED')
