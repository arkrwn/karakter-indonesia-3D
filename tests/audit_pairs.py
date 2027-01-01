"""Exhaustive compatible slot-pair rest-pose collision audit using Blender BVH.
Overlap means triangle surface intersection, NOT automatically a visual defect.
Layered garments and jewelry intentionally touch; no motion collision certification.
"""
import pathlib,struct,json,math,sys,time
import numpy as np
from mathutils import Matrix,Quaternion,Vector
from mathutils.bvhtree import BVHTree
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from skin_fit import fit_skin_point
CAT=json.loads((ROOT/'studio/catalog.json').read_text())
DT={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}
COMPS={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def load(p):
 with open(p,'rb') as f:
  f.read(12);n,_=struct.unpack('<II',f.read(8));d=json.loads(f.read(n));n,_=struct.unpack('<II',f.read(8));b=f.read(n)
 def arr(i):
  a=d['accessors'][i];v=d['bufferViews'][a['bufferView']];dt=np.dtype(DT[a['componentType']]);c=COMPS[a['type']];s=dt.itemsize
  return np.ndarray((a['count'],c),dtype=dt,buffer=b,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',s*c),s))
 matrices={}
 def walk(i,parent):
  n=d['nodes'][i]
  if 'matrix' in n:m=Matrix(np.array(n['matrix']).reshape((4,4),order='F').tolist())
  else:
   r=n.get('rotation',[0,0,0,1]); m=Matrix.LocRotScale(Vector(n.get('translation',[0,0,0])),Quaternion((r[3],r[0],r[1],r[2])),Vector(n.get('scale',[1,1,1])))
  world=parent@m;matrices[i]=np.asarray(world,dtype=np.float64)
  for c in n.get('children',[]):walk(c,world)
 for i in d['scenes'][d.get('scene',0)]['nodes']:walk(i,Matrix.Identity(4))
 out=[]
 for i,n in enumerate(d['nodes']):
  if 'mesh' not in n:continue
  mat=matrices.get(i,np.eye(4))
  for primitive in d['meshes'][n['mesh']]['primitives']:
   if primitive.get('mode',4)!=4:continue
   v=arr(primitive['attributes']['POSITION']).astype(np.float64); v=v@mat[:3,:3].T+mat[:3,3]
   idx=arr(primitive['indices']).ravel().reshape(-1,3) if 'indices' in primitive else np.arange(len(v)).reshape(-1,3)
   material=d['materials'][primitive['material']].get('name','') if 'material' in primitive else ''
   out.append((v,idx,n.get('name',''),material))
 return out
def merge(parts):
 vs=[];fs=[];offset=0
 for v,f,_,_ in parts:vs.append(v);fs.append(f+offset);offset+=len(v)
 return np.concatenate(vs),np.concatenate(fs)
def tree(v,f):
 return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True,epsilon=.00001)
def bounds(v):return (v.min(0),v.max(0))
def aabb(a,b):return bool(np.all(a[0]<=b[1]) and np.all(b[0]<=a[1]))
def allowed(a,b):
 x,y=a['category'],b['category']
 if x==y:return x=='accessories'
 if 'outfits' in (x,y) and any(z in (x,y) for z in ('upper','lower','cape')):return False
 return True
assets=[]
for m in CAT['modules']:
 v,f=merge(load(ROOT/'studio'/m['url']));assets.append((m,tree(v,f),bounds(v),len(f)))
 print('BVH',m['category'],m['id'],len(f),flush=True)
counts={};pairs=[];total=0;disjoint=0;overlap=0
for i,(a,av,ab,ac) in enumerate(assets):
 for b,bv,bb,bc in assets[i+1:]:
  if not allowed(a,b):continue
  total+=1;key=' × '.join(sorted([a['category'],b['category']]))
  bucket=counts.setdefault(key,{'pairs':0,'aabb_disjoint':0,'intersecting':0,'nonintersecting':0})
  bucket['pairs']+=1
  if not aabb(ab,bb):disjoint+=1;bucket['aabb_disjoint']+=1;bucket['nonintersecting']+=1;continue
  hits=av.overlap(bv)
  if hits:
   overlap+=1;bucket['intersecting']+=1
   pairs.append([a['category']+'/'+a['id'],b['category']+'/'+b['id'],len(hits)])
  else:bucket['nonintersecting']+=1
 print('PAIR PROGRESS',i,total,overlap,flush=True) if i%20==0 else None
# Per-outfit body intersection, after the actual continuous skin fitting.
base=[p for p in load(ROOT/'studio/models/base.glb') if p[3].startswith('skin_region_')]
v,f=merge(base);skin_checks=[]
for a,av,ab,ac in assets:
 if a['category']!='outfits':continue
 c=a.get('coverage',[]);fitted=np.array([fit_skin_point(*p,c) for p in v]);bv=tree(fitted,f);hits=bv.overlap(av);arm_hits=0;neck_hits=0
 for fi,oi in hits:
  p=v[f[fi]].mean(0)
  if abs(p[0])>.29 and .3<p[1]<.96:arm_hits+=1
  if .89<p[1]<.97 and abs(p[0])<.16:neck_hits+=1
 skin_checks.append({'outfit':a['id'],'surface_triangle_intersections':len(hits),'arm_triangle_intersections':arm_hits,'neck_triangle_intersections':neck_hits,'body_all_faces_retained':True})
 print('BODY',a['id'],len(hits),arm_hits,neck_hits,flush=True)
res={'modules':len(assets),'compatible_pairs_checked':total,'disjoint_bounds':disjoint,'intersecting_pairs':overlap,'nonintersecting_pairs':total-overlap,'rest_pose_only':True,'notes':'Surface intersections may be intentional; pairwise rest-pose check, not a claim of collision-free multi-layer or animated combinations.','by_category_pair':counts,'intersecting':pairs,'outfit_skin_fit':skin_checks}
(ROOT/'tests/results/pairwise-fit.json').write_text(json.dumps(res,separators=(',',':')))
# A separate compact lookup lets the viewer warn, rather than silently disable valid combinations.
priority={frozenset(x) for x in [('hair','headwear'),('headwear','accessories'),('hair','accessories'),('upper','bracelet'),('outfits','bracelet'),('footwear','lower'),('footwear','outfits'),('cape','accessories'),('cape','hair'),('upper','necklace'),('outfits','necklace')]}
warnings=[[a,b,n] for a,b,n in pairs if frozenset((a.split('/')[0],b.split('/')[0])) in priority and n>0]
(ROOT/'studio/fit-warnings.json').write_text(json.dumps({'rest_pose_only':True,'possible_intersections':warnings},separators=(',',':')))
print('PAIRWISE AUDIT',total,'pairs,',overlap,'intersecting,',len(skin_checks),'body fit checks',flush=True)
