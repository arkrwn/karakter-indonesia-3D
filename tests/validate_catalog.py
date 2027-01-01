import pathlib,struct,json,math
from collections import Counter
import numpy as np
ROOT=pathlib.Path(__file__).resolve().parents[1];SITE=ROOT/'studio'
def read(p):
 with open(p,'rb') as f:
  magic,version,total=struct.unpack('<4sII',f.read(12));assert magic==b'glTF' and version==2 and total==p.stat().st_size
  n,kind=struct.unpack('<II',f.read(8));d=json.loads(f.read(n));n,bkind=struct.unpack('<II',f.read(8));buf=f.read(n)
 return d,buf
def arr(d,b,i):
 a=d['accessors'][i];v=d['bufferViews'][a['bufferView']];dt={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
 n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']];s=np.dtype(dt).itemsize
 return np.ndarray((a['count'],n),dtype=dt,buffer=b,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',s*n),s))
base,raw=read(SITE/'models/base.glb')
def inverse(d,b):
 out={}
 for skin in d['skins']:
  mats=arr(d,b,skin['inverseBindMatrices'])
  for j,m in zip(skin['joints'],mats):
   name=d['nodes'][j]['name'];out[name]=m
 return out
canon=inverse(base,raw);report={'base_joints':len(canon),'animation_count':len(base['animations']),'assets':[],'errors':[],'categories':{}}
for p in sorted((SITE/'models').glob('**/*.glb')):
 d,b=read(p);inv=inverse(d,b);common=set(canon)&set(inv)
 maxbind=max((float(np.max(np.abs(canon[k]-inv[k]))) for k in common),default=999)
 errs=[];count=0;maximum=0.;tri=0
 if not common or maxbind>.0001:errs.append('inverse bind mismatch '+str(maxbind))
 for mesh in d['meshes']:
  for prim in mesh['primitives']:
   att=prim['attributes'];pos=arr(d,b,att['POSITION']);count+=len(pos);tri+=d['accessors'][prim['indices']]['count']//3 if 'indices' in prim else len(pos)//3
   if not np.isfinite(pos).all():errs.append('nonfinite position')
   if 'WEIGHTS_0' not in att or 'JOINTS_0' not in att:errs.append('mesh lacks skin');continue
   weights=arr(d,b,att['WEIGHTS_0']);weighta=d['accessors'][att['WEIGHTS_0']]
   if weighta.get('normalized') and weights.dtype.kind in 'ui':weights=weights.astype('float64')/np.iinfo(weights.dtype).max
   err=float(np.max(np.abs(weights.sum(axis=1)-1)));maximum=max(maximum,err)
   if err>.005:errs.append('non-normalized weights '+str(err))
 for s in d['skins']:
  if any(not np.isfinite(m).all() for m in arr(d,b,s['inverseBindMatrices'])):errs.append('invalid inverse bind')
 row={'path':str(p.relative_to(SITE)),'vertices':count,'triangles':tri,'joints':len(inv),'bind_error':maxbind,'max_weight_error':maximum,'size':p.stat().st_size,'errors':sorted(set(errs))}
 report['assets'].append(row)
 if errs:report['errors'].append(row)
report['categories']=dict(Counter(p.parent.name for p in (SITE/'models').glob('*/*.glb')))
report['total_assets']=len(report['assets']);report['total_bytes']=sum(x['size'] for x in report['assets']);report['pass']=not report['errors'];(ROOT/'tests/results/catalog-geometry.json').write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k not in ('assets','errors')}));print('ERRORS',[(x['path'],x['errors']) for x in report['errors']][:30])
