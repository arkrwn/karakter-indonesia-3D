import json,struct,pathlib,math,hashlib
root=pathlib.Path(__file__).resolve().parents[1]
formats={5120:'b',5121:'B',5122:'h',5123:'H',5125:'I',5126:'f'}
sizes={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def load(p):
 d=p.read_bytes();magic,v,length=struct.unpack_from('<4sII',d)
 assert magic==b'glTF' and v==2 and length==len(d)
 n,typ=struct.unpack_from('<II',d,12);assert typ==0x4e4f534a
 g=json.loads(d[20:20+n]);pos=20+n
 if pos<len(d):
  bn,bt=struct.unpack_from('<II',d,pos);assert bt==0x004e4942;binary=d[pos+8:pos+8+bn]
 else:binary=b''
 return g,binary
def rows(g,b,aidx):
 a=g['accessors'][aidx];view=g['bufferViews'][a['bufferView']];fmt='<'+formats[a['componentType']]*sizes[a['type']];size=struct.calcsize(fmt);stride=view.get('byteStride',size);off=view.get('byteOffset',0)+a.get('byteOffset',0)
 assert off+max(0,a['count']-1)*stride+size<=len(b)
 for i in range(a['count']):
  v=struct.unpack_from(fmt,b,off+i*stride)
  if a.get('normalized') and a['componentType'] in (5121,5123):v=tuple(x/(255 if a['componentType']==5121 else 65535) for x in v)
  yield v
results=[]
for p in sorted(root.glob('characters/base/*.glb'))+sorted(root.glob('assets/*/*.glb')):
 r={'path':str(p.relative_to(root)),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
 try:
  g,b=load(p);vcount=0;tri=0;morphs=[];max_err=0;deforms=0;skinned_primitives=0;unweighted=0
  for m in g.get('meshes',[]):
   assert all(abs(x)<1e-5 for x in m.get('weights',[])),f'nonzero default morph {m.get("name")}'
   morphs+=m.get('extras',{}).get('targetNames',[])
   for pr in m['primitives']:
    attrs=pr['attributes'];n=g['accessors'][attrs['POSITION']]['count'];vcount+=n
    if 'indices' in pr:tri+=g['accessors'][pr['indices']]['count']//3
    for pos in rows(g,b,attrs['POSITION']):assert all(math.isfinite(v) for v in pos)
    if 'WEIGHTS_0' in attrs:
     skinned_primitives+=1
     for ww in rows(g,b,attrs['WEIGHTS_0']):
      s=sum(ww);max_err=max(max_err,abs(s-1));unweighted+=s<1e-6
     assert 'JOINTS_0' in attrs
  assert g.get('skins') and skinned_primitives>0 and unweighted==0 and max_err<.025
  for skin in g['skins']:
   assert all(0<=i<len(g['nodes']) for i in skin['joints']);deforms=max(deforms,len(skin['joints']))
  anim={a.get('name',''):len(a.get('channels',[])) for a in g.get('animations',[])}
  if p.parent.name=='base': assert len(anim)>=11 and len(morphs)>=25
  r.update(status='pass',vertices=vcount,triangles=tri,skinned_primitives=skinned_primitives,joints=deforms,morph_target_names=morphs,animations=anim,maximum_weight_sum_error=max_err)
 except Exception as e:r.update(status='fail',error=str(e))
 results.append(r)
(root/'qa/glb-validation.json').write_text(json.dumps(results,indent=2))
print('GLB files',len(results),'passed',sum(x['status']=='pass' for x in results))
for r in results:
 if r['status']!='pass':print(r['path'],r.get('error'))

if any(r["status"] != "pass" for r in results) or not results: raise SystemExit(1)
