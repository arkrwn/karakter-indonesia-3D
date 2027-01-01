import bpy, sys, math, pathlib, json, random, hashlib
from mathutils import Vector
from math import pi,sin,cos,sqrt
ROOT=pathlib.Path(__file__).resolve().parents[1]
BASE=ROOT/'characters/base/03-sawo-matang.blend'
# Modular components use the same rest-pose skeleton; no generative models.
# Source IDs refer to source-inventory.json contact sheet index.
schema=[]
def load():
 bpy.ops.wm.open_mainfile(filepath=str(BASE))
 rig=bpy.data.objects['IndoChar_Rig']
 rig.animation_data_clear()
 for pb in rig.pose.bones:pb.rotation_euler=(0,0,0);pb.location=(0,0,0);pb.scale=(1,1,1)
 return rig
def lin(rgb):return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in rgb)
def mat(n,c,rough=.55,metal=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*lin(c),1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 return m
def active(o):
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
def mesh(n,vs,fs,m,uvs=None):
 me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(n,me);bpy.context.scene.collection.objects.link(o);me.materials.append(m)
 for p in me.polygons:p.use_smooth=True
 if uvs:
  u=me.uv_layers.new(name='UVMap')
  for p in me.polygons:
   for j in p.loop_indices:u.data[j].uv=uvs[me.loops[j].vertex_index]
 return o
def ell(n,c,s,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,location=c);o=bpy.context.object;o.name=n;o.scale=s;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 for p in o.data.polygons:p.use_smooth=True
 return o
def swept(n,pts,rads,m,side=12,aspect=1.0):
 vs=[];fs=[];uv=[];pts=[Vector(p) for p in pts]
 for i,p in enumerate(pts):
  t=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized();u=t.cross(Vector((0,1,0)))
  if u.length<.001:u=t.cross(Vector((1,0,0)))
  u.normalize();v=t.cross(u)
  for j in range(side):
   a=2*pi*j/side;vs.append(tuple(p+rads[i]*(u*cos(a)+v*sin(a)*aspect)));uv.append((j/(side-1),i/(len(pts)-1)))
 for i in range(len(pts)-1):
  for j in range(side):
   a=i*side+j;b=i*side+(j+1)%side;fs.append((a,b,b+side,a+side))
 fs+=[tuple(reversed(range(side))),tuple((len(pts)-1)*side+j for j in range(side))]
 return mesh(n,vs,fs,m,uv)
def ringmesh(n,rings,m,side=64,wave=0):
 vs=[];fs=[];uv=[]
 for i,(z,rx,ry,x,y) in enumerate(rings):
  for j in range(side):
   a=2*pi*j/side;rr=1+wave*cos(12*a);vs.append((x+rx*cos(a)*rr,y+ry*sin(a)*rr,z));uv.append((j/(side-1),i/max(1,len(rings)-1)))
 for i in range(len(rings)-1):
  for j in range(side):
   a=i*side+j;b=i*side+(j+1)%side;fs.append((a,b,b+side,a+side))
 return mesh(n,vs,fs,m,uv)
def bind(o,rig,bones=None):
 o.parent=rig;mod=o.modifiers.new('Skin','ARMATURE');mod.object=rig;mod.use_deform_preserve_volume=True
 if isinstance(bones,str):
  vg=o.vertex_groups.new(name=bones);vg.add([v.index for v in o.data.vertices],1,'REPLACE');return o
 bones=bones or [b.name for b in rig.data.bones if b.use_deform]
 groups={n:o.vertex_groups.new(name=n) for n in bones}
 def dist(p,b):
  a,c=b.head_local,b.tail_local;v=c-a;t=max(0,min(1,(p-a).dot(v)/max(v.length_squared,1e-8)));return (p-a-t*v).length
 for v in o.data.vertices:
  p=o.matrix_local@v.co;ds=sorted((dist(p,rig.data.bones[n]),n) for n in bones)[:4];w=[(math.exp(-((d-ds[0][0])/.065)**2),n) for d,n in ds if d<=ds[0][0]+.15];tot=sum(x for x,_ in w)
  for x,n in w:groups[n].add([v.index],x/tot,'REPLACE')
 return o
def chain(rig,name,pts):
 active(rig);bpy.ops.object.mode_set(mode='EDIT');parent=rig.data.edit_bones['head'];ns=[]
 for i,(a,b) in enumerate(zip(pts,pts[1:])):
  n=f'{name}.{i+1:02d}';bone=rig.data.edit_bones.new(n);bone.head=a;bone.tail=b;bone.parent=parent;bone.use_deform=True;parent=bone;ns.append(n)
 bpy.ops.object.mode_set(mode='OBJECT');return ns
def catmull(p):
 out=[]
 for i in range(len(p)-1):
  p0=Vector(p[max(0,i-1)]);p1=Vector(p[i]);p2=Vector(p[i+1]);p3=Vector(p[min(len(p)-1,i+2)])
  for k in range(6):
   t=k/6;out.append(tuple(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t*t*t)))
 out.append(p[-1]);return out
def lock(n,pts,r0,r1,m,rig,bones='head',asp=.65):
 ps=catmull(pts);rs=[(r0*(1-t)+r1*t)*(0.65+.35*sin(pi*t)) for t in [i/(len(ps)-1) for i in range(len(ps))]]
 o=swept(n,ps,rs,m,16,asp);return bind(o,rig,bones)
def scalp(n,rig,m,front=1.02,back=2.05,side=1.65,ruffle=.007):
 vs=[];fs=[];uv=[];nt=72;nr=27
 for i in range(nr+1):
  for j in range(nt):
   a=2*pi*j/nt;f=max(0,-sin(a));b=max(0,sin(a));end=side+(front-side)*f**3+(back-side)*b**3
   t=.016+(end-.016)*i/nr;wig=ruffle*cos(13*a+2.7*t)*sin(t)**1.4
   vs.append(((.32+wig)*sin(t)*cos(a),.005+(.27+wig)*sin(t)*sin(a),1.265+(.335+wig)*cos(t)));uv.append((j/(nt-1),i/nr))
 for i in range(nr):
  for j in range(nt):a=i*nt+j;b=i*nt+(j+1)%nt;fs.append((a,b,b+nt,a+nt))
 o=mesh(n,vs,fs,m,uv);return bind(o,rig,'head')
def add_hair(kind):
 rig=load();rnd=random.Random(721);m=mat('Hair_Sculpted_Chestnut',(.225,.14,.095),.49);m2=mat('Hair_Subtle_Highlight',(.27,.18,.125),.48);parts=[];chains=[]
 front=1.06;back=2.05;side=1.65
 if kind in ('buzz','undercut'):front=.90;side=1.25;back=1.5
 if kind in ('bob','long','waves'):front=1.05;side=1.85;back=2.15
 parts.append(scalp('Scalp',rig,m,front,back,side,.004 if kind=='buzz' else .009))
 if kind=='buzz':
  pass
 elif kind=='curls':
  for j in range(65):
   a=j*2.399963;t=1.35*sqrt(j/65);p=(.305*sin(t)*cos(a),.26*sin(t)*sin(a),1.27+.317*cos(t))
   parts.append(bind(ell(f'Curl_{j:02d}',p,(.054,.054,.045),m if j%4 else m2),rig,'head'))
 elif kind in ('spiky','undercut','comma','sidepart'):
  if kind=='spiky':
   for j in range(11):
    a=j*2.399963;x=.20*cos(a);y=.16*sin(a)
    parts.append(lock(f'SculptedSpike_{j}',[(x*.7,y*.7,1.52),(x,y,1.58),(x*1.13,y*1.12,1.64),(x*1.37,y*1.32,1.66+.045*sin(j))],.078,.003,m,rig,asp=.82))
  else:
   for j in range(7):
    y=-.19+j*.061
    if kind=='comma':
     points=[(-.20,y,1.49),(-.12,y-.035,1.59),(.025,y-.035,1.63),(.17,y-.065,1.56),(.22,y-.085,1.44)]
    elif kind=='sidepart':
     points=[(-.26,y,1.44),(-.17,y,1.54),(-.005,y,1.61),(.17,y+.02,1.55),(.27,y+.035,1.42)]
    else:
     points=[(-.20,y,1.49),(-.10,y-.04,1.58),(.045,y-.015,1.65),(.18,y+.05,1.58),(.25,y+.09,1.48)]
    parts.append(lock(f'SculptedSweep_{j}',points,.084,.014,m if j%4 else m2,rig,asp=.57))
 elif kind in ('bun','manbun','ponytail'):
  for j in range(9):
   x=-.23+j*.057;parts.append(lock(f'PulledLock_{j}',[(x,-.16,1.48),(x*.85,-.03,1.58),(x*.45,.18,1.54),(0,.26,1.46)],.05,.023,m,rig))
  if kind in ('bun','manbun'):
   c=(0,.255,1.39 if kind=='bun' else 1.55)
   parts.append(bind(ell('Bun',c,(.145,.14,.125),m),rig,'head'))
   for j in range(4):parts.append(lock(f'BunRidge_{j}',[(.11*cos(j),.24,1.42),(.10*cos(j+.7),.36,c[2]),(0,.37,c[2]+.04)],.025,.014,m2,rig))
  else:
   p=[(0,.25,1.45),(0,.36,1.47),(.01,.42,1.32),(.02,.36,1.16),(.03,.30,1.03)];ns=chain(rig,'hair.ponytail',p);chains.append(dict(bones=ns,stiffness=.35,damping=.40,limit_degrees=35,colliders=['head','neck']))
   parts.append(lock('Ponytail',p,.10,.018,m,rig,['head']+ns,1.0))
 elif kind in ('doublebraid','sidebraid'):
  for s in ([-1,1] if kind=='doublebraid' else [1]):
   p=[(s*.23,.07,1.26),(s*.28,-.03,1.16),(s*.27,-.11,1.03),(s*.25,-.14,.91),(s*.24,-.12,.80),(s*.23,-.10,.72)]
   ns=chain(rig,'hair.braid.'+('L' if s>0 else 'R'),p);chains.append(dict(bones=ns,stiffness=.45 if kind=='doublebraid' else .40,damping=.35,limit_degrees=35 if kind=='doublebraid' else 30,colliders=['head','neck','shoulder']))
   for strand in range(3):
    pts=[];rs=[]
    for j in range(64):
     t=j/63;z=1.22-.48*t;x=s*(.27-.035*t);y=-.03-.11*sin(pi*t);a=2*pi*(3.6*t+strand/3)
     rad=.037*(1-.36*t);pts.append((x+rad*cos(a),y+rad*sin(a),z));rs.append(.030*(1-.33*t))
    parts.append(bind(swept(f'Braid_Strand_{s}_{strand}',pts,rs,m if strand else m2,14,.82),rig,['head']+ns))
   parts.append(lock('Braid_Tip',p[-2:],.035,.006,m,rig,ns))
 else: # fitted short bob, long straight, or long waves
  for j in range(15):
   a=pi*(j/14);x=.29*cos(a);y=.19*sin(a)+.03
   endz=1.10 if kind=='bob' else .86
   p=[(x*.35,y*.4,1.55),(x*.85,y,1.43),(x,y*1.1,1.25),(x*(1.05 if kind=='bob' else .95),y*.95,endz+.13),(x*.96,y*.85,endz)]
   if kind=='waves':p[3]=(x+.035*sin(j),y+.05,endz+.16);p[4]=(x-.03*sin(j),y-.015,endz)
   ns=chain(rig,f'hair.lock.{j:02d}',p[1:]);chains.append(dict(bones=ns,stiffness=.40,damping=.45,limit_degrees=30,colliders=['head','neck','shoulder']))
   parts.append(lock(f'LongLock_{j}',p,.065,.021,m if j%3 else m2,rig,['head']+ns))
  # Front fringe, feathered downward but does not cover the eyes.
  for j in range(9):
   x=-.23+j*.057;parts.append(lock(f'Fringe_{j}',[(x*.5,-.035,1.58),(x,-.18,1.49),(x,-.25,1.365+.02*cos(j))],.052,.012,m,rig))
 return rig,parts,chains
def save_asset(cat,name,idx,rig,parts,extra):
 out=ROOT/'assets'/cat;out.mkdir(parents=True,exist_ok=True)
 active(rig)
 for o in parts:o.select_set(True)
 bpy.ops.export_scene.gltf(filepath=str(out/(name+'.glb')),export_format='GLB',use_selection=True,export_animations=False,export_morph=True,export_skins=True,export_yup=True,export_def_bones=True)
 # Full Blender assembly retained for editing and fit review, not a claim of production certification.
 bpy.ops.wm.save_as_mainfile(filepath=str(out/(name+'.blend')),compress=True)
 meta=dict(id=name,category=cat,source_contact_indices=idx,status='prototype_requires_fit_motion_and_visual_review',glb=str((out/(name+'.glb')).relative_to(ROOT)),blend=str((out/(name+'.blend')).relative_to(ROOT)),parts=[o.name for o in parts],**extra)
 (out/(name+'.json')).write_text(json.dumps(meta,indent=2));schema.append(meta);print('ASSET',cat,name,len(parts),flush=True)
hair=[('42-undercut','undercut',[67]),('43-comma','comma',[25]),('44-keriting-pendek','curls',[62]),('45-buzz-fade','buzz',[33]),('46-side-part','sidepart',[42]),('47-man-bun','manbun',[71]),('48-spiky','spiky',[72]),('49-bob-berponi','bob',[31]),('50-lurus-panjang','long',[68]),('51-high-ponytail','ponytail',[30]),('52-sanggul-modern','bun',[39]),('53-kepang-dua','doublebraid',[24]),('54-ikal-panjang','waves',[18]),('55-kepang-samping','sidebraid',[61])]
if __name__=='__main__':
 for name,kind,idx in hair:
  rig,parts,chains=add_hair(kind);save_asset('hair',name,idx,rig,parts,dict(secondary_chains=chains,physics_status='bone_chains_and_parameters_only; runtime simulation not baked'))
 (ROOT/'qa/hair-catalog.json').write_text(json.dumps(schema,indent=2))
 print('HAIR COMPLETE',len(schema),flush=True)
 
