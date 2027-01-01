import bpy, math, json, pathlib, sys
from mathutils import Vector, Matrix, Quaternion
from math import sin,cos,pi,sqrt,exp
OUT=pathlib.Path(__file__).resolve().parent
BASE=OUT.parent/'sawo-matang-bodyfit-reference.glb'
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=24
bpy.ops.import_scene.gltf(filepath=str(BASE))
body=max([o for o in scene.objects if o.type=='MESH'],key=lambda o:len(o.data.vertices))
def active(o):
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
for o in list(scene.objects):
 if o.type=='MESH':
  active(o);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
  for p in o.data.polygons:p.use_smooth=True
body.name='Body_Dressed_V2';active(body)
mod=body.modifiers.new('Dressed preview decimation','DECIMATE');mod.ratio=.33;bpy.ops.object.modifier_apply(modifier=mod.name)
# Same canonical deform names; adjust centers to measured V2 body.
bones={}
def bone(n,h,t,p=None,d=True):bones[n]=(Vector(h),Vector(t),p,d)
bone('root',(0,0,0),(0,0,.18),None,False);bone('hips',(0,0,.46),(0,0,.57),'root')
bone('spine_01',(0,0,.57),(0,0,.73),'hips');bone('spine_02',(0,0,.73),(0,0,.89),'spine_01')
bone('neck',(0,0,.89),(0,0,.96),'spine_02');bone('head',(0,0,.96),(0,0,1.48),'neck')
for side,s in [('L',1),('R',-1)]:
 sh=(s*.19,0,.873);el=(s*.345,-.012,.748);wr=(s*.465,-.023,.635);hand=(s*.535,-.023,.58)
 hip=(s*.138,0,.46);knee=(s*.144,-.01,.263);ank=(s*.15,.008,.088);toe=(s*.15,-.102,.055)
 bone('clavicle.'+side,(0,0,.873),sh,'spine_02');bone('upper_arm.'+side,sh,el,'clavicle.'+side);bone('forearm.'+side,el,wr,'upper_arm.'+side);bone('hand.'+side,wr,hand,'forearm.'+side)
 bone('thigh.'+side,hip,knee,'hips');bone('shin.'+side,knee,ank,'thigh.'+side);bone('foot.'+side,ank,toe,'shin.'+side);bone('toe.'+side,toe,(s*.15,-.165,.055),'foot.'+side)
rigdata=bpy.data.armatures.new('IndoChar_Skeleton_V2');rig=bpy.data.objects.new('IndoChar_Rig',rigdata);scene.collection.objects.link(rig);active(rig);bpy.ops.object.mode_set(mode='EDIT')
for n,(h,t,p,d) in bones.items():
 b=rigdata.edit_bones.new(n);b.head=h;b.tail=t;b.use_deform=d
 if p:b.parent=rigdata.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT');rig.show_in_front=True
def dist(p,a,b):
 v=b-a;return (p-a-v*max(0,min(1,(p-a).dot(v)/max(v.length_squared,1e-8)))).length
def weight(p,names):
 d=sorted((dist(p,*bones[n][:2]),n) for n in names);w=[(exp(-((q-d[0][0])/.075)**2),n) for q,n in d[:4] if q<d[0][0]+.16];tot=sum(x for x,n in w);return [(n,x/tot) for x,n in w]
def bind(o,choices=None):
 active(o);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);o.parent=rig
 md=o.modifiers.new('Skin','ARMATURE');md.object=rig;md.use_deform_preserve_volume=True
 groups={n:o.vertex_groups.new(name=n) for n,(_,_,_,d) in bones.items() if d}
 for v in o.data.vertices:
  x,y,z=v.co;s='L' if x>=0 else 'R'
  ns=choices if choices else (['head'] if z>.96 else ['head','neck','spine_02'] if z>.88 and abs(x)<.14 else ['upper_arm.'+s,'forearm.'+s,'hand.'+s,'clavicle.'+s] if abs(x)>.265 and z>.44 else ['hips','spine_01','spine_02','neck','clavicle.'+s] if z>.50 else ['hips','thigh.'+s,'shin.'+s,'foot.'+s,'toe.'+s])
  for n,w in weight(v.co,ns):groups[n].add([v.index],w,'REPLACE')
 return o
bind(body)
for o in list(scene.objects):
 if o.type=='MESH' and o!=body:bind(o,['head'])
# precise surface layers, body beneath clothing hidden via transparent-free face subset
# rather than depending on cloth intersection, preserve approved base in separate input file.
import bmesh
bm=bmesh.new();bm.from_mesh(body.data)
delete=[]
for f in bm.faces:
 x,y,z=f.calc_center_median();ax=abs(x)
 if (.135<z<.922 and ax<.287) or (.60<z<.91 and .235<ax<.47):delete.append(f)
bmesh.ops.delete(bm,geom=delete,context='FACES');bm.to_mesh(body.data);bm.free()
def lin(c):return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in c)
def mat(n,c,rough=.55,metal=0,tex=None):
 m=bpy.data.materials.new(n);m.diffuse_color=(*lin(c),1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 if tex:
  im=bpy.data.images.load(str(OUT/tex));im.pack();node=m.node_tree.nodes.new('ShaderNodeTexImage');node.image=im;m.node_tree.links.new(node.outputs['Color'],p.inputs['Base Color'])
 return m
ivory=mat('Ivory Kurung',(.95,.92,.82),.68);gold=mat('Satin Gold',(.91,.68,.23),.30,.68);darkgold=mat('Gold shadow',(.58,.36,.09),.38,.65)
wine=mat('Kain Tapis',(.31,.11,.16),.78,tex='tapis-repeat.png');panelmat=mat('Tapis Kapal Front',(.24,.13,.16),.76,tex='tapis-panel.png');black=mat('Selop leather',(.12,.10,.085),.58)
def mesh(n,vs,fs,m,uv=None):
 me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(n,me);scene.collection.objects.link(o);me.materials.append(m)
 for p in me.polygons:p.use_smooth=True
 if uv:
  layer=me.uv_layers.new(name='UVMap')
  for p in me.polygons:
   for j in p.loop_indices:layer.data[j].uv=uv[me.loops[j].vertex_index]
 return o
def rings(n,spec,m,choices,N=96):
 vs=[];fs=[];uv=[]
 for j,(z,rx,ry,cx,cy) in enumerate(spec):
  for i in range(N+1):
   a=2*pi*i/N;vs.append((cx+rx*cos(a),cy+ry*sin(a),z));uv.append((i/N,j/(len(spec)-1)))
 for j in range(len(spec)-1):
  for i in range(N):a=j*(N+1)+i;b=a+1;fs.append((a,b,b+N+1,a+N+1))
 o=mesh(n,vs,fs,m,uv);return bind(o,choices)
def ell(n,c,sc,m,choices):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,location=c);o=bpy.context.object;o.name=n;o.scale=sc;o.data.materials.append(m)
 for p in o.data.polygons:p.use_smooth=True
 return bind(o,choices)
def tube(n,points,rads,m,choices,N=16):
 vs=[];fs=[];pts=[Vector(p) for p in points]
 for k,p in enumerate(pts):
  a=(pts[min(len(pts)-1,k+1)]-pts[max(0,k-1)]).normalized();u=a.cross(Vector((0,1,0)))
  if u.length<.01:u=a.cross(Vector((1,0,0)))
  u.normalize();v=a.cross(u)
  for i in range(N):
   t=2*pi*i/N;vs.append(tuple(p+rads[k]*(cos(t)*u+sin(t)*v)))
 for j in range(len(pts)-1):
  for i in range(N):a=j*N+i;b=j*N+(i+1)%N;fs.append((a,b,b+N,a+N))
 fs += [tuple(reversed(range(N))),tuple((len(pts)-1)*N+i for i in range(N))]
 return bind(mesh(n,vs,fs,m),choices)
# kurung and collar with gold binding, shoulder rings and gold buttons
rings('Kurung_Torso',[(.525,.280,.206,0,0),(.56,.283,.213,0,0),(.64,.270,.200,0,0),(.73,.263,.192,0,0),(.82,.249,.180,0,0),(.89,.208,.145,0,0),(.93,.125,.107,0,0)],ivory,['hips','spine_01','spine_02','neck'])
rings('Collar_Gold',[(.925,.125,.108,0,0),(.952,.114,.104,0,0),(.958,.114,.104,0,0)],gold,['neck','spine_02'])
tube('Kurung_Opening_Trim',[(0,-.116,.935),(0,-.183,.83),(0,-.203,.68),(0,-.215,.55)],[.009]*4,gold,['spine_02','spine_01','hips'])
for z in [.84,.765,.69,.615]:ell('Gold_Button',(0,-(.174+(.84-z)*.17),z),(.012,.009,.012),gold,['spine_01','spine_02'])
for side,s in [('L',1),('R',-1)]:
 pts=[(s*.18,0,.865),(s*.26,0,.818),(s*.36,-.009,.749),(s*.465,-.023,.64)]
 arm=['clavicle.'+side,'upper_arm.'+side,'forearm.'+side]
 ell('Shoulder.'+side,pts[0],(.122,.121,.11),ivory,arm)
 tube('Kurung_Sleeve.'+side,pts,[.114,.119,.106,.086],ivory,arm,32)
 tube('Cuff_gold.'+side,[(s*.447,-.022,.655),(s*.465,-.023,.64)],[.091,.091],gold,arm,32)
 tube('Armlet.'+side,[(s*.262,0,.818),(s*.287,-.005,.798)],[.123,.122],gold,arm,32)
 # white trousers with gold trim
 cx=s*.145
 rings('White_Trousers.'+side,[(.14,.105,.118,cx,0),(.19,.114,.113,cx,0),(.30,.116,.116,cx,0),(.43,.132,.126,cx,0)],ivory,['hips','thigh.'+side,'shin.'+side])
 rings('Trouser_Gold_Hem.'+side,[(.146,.107,.119,cx,0),(.171,.109,.119,cx,0)],gold,['shin.'+side])
 # slippers: black capped toe with separate sole, stable foot-only weighting.
 ell('Selop_Sole.'+side,(cx,-.045,.035),(.118,.177,.032),black,['foot.'+side])
 ell('Selop_Upper.'+side,(cx,-.100,.067),(.111,.12,.058),black,['foot.'+side])
# tapis cloth lower section, hips at top and skirt blend toward thighs.
wrapobj=rings('Tapis_Wrap',[(.28,.325,.318,0,0),(.32,.325,.316,0,0),(.37,.324,.313,0,0),(.42,.326,.309,0,0),(.48,.321,.283,0,0),(.52,.306,.249,0,0),(.56,.282,.213,0,0)],wine,['hips','thigh.L','thigh.R'])
def skirt_weights(o,amount):
 gs=o.vertex_groups
 for v in o.data.vertices:
  x,y,z=v.co;side='L' if x>=0 else 'R';blend=amount*max(0,min(1,(.535-z)/.255))
  for g in gs:g.remove([v.index])
  gs['hips'].add([v.index],1-blend,'REPLACE')
  if blend>0:gs['thigh.'+side].add([v.index],blend,'REPLACE')
skirt_weights(wrapobj,.22)
rings('Gold_Belt',[(.515,.316,.261,0,0),(.545,.301,.236,0,0),(.567,.286,.218,0,0)],gold,['hips'])
ell('Belt_Emblem',(0,-.255,.542),(.056,.016,.038),gold,['hips'])
# hanging front panel with straight sides and a visible gold border.
vs=[];uv=[];fs=[]
for k,(z,y,w) in enumerate([(.55,-.245,.10),(.52,-.263,.105),(.48,-.297,.11),(.42,-.323,.112),(.37,-.327,.116),(.32,-.330,.118),(.27,-.333,.12)]):
 vs.extend([(-w,y,z),(w,y,z)]);uv.extend([(0,1-k/6),(1,1-k/6)])
 if k:fs.append((2*k-2,2*k-1,2*k+1,2*k))
panel=bind(mesh('Tapis_Front_Panel',vs,fs,panelmat,uv),['hips','thigh.L','thigh.R']);skirt_weights(panel,.22)
# two necklace chains and crescent medallions, fixed to chest bind not face.
for j,(z0,z1,rx) in enumerate([(.929,.805,.13),(.92,.717,.156)]):
 pts=[(rx*cos(pi+t*pi),-.14-.065*sin(t*pi),z0-(z0-z1)*sin(t*pi)) for t in [i/32 for i in range(33)]]
 tube('Necklace_Chain_'+str(j),pts,[.009]*len(pts),gold,['spine_02','spine_01'],12)
 for i in range(0,len(pts),4):ell('Necklace_Bead',pts[i],(.011,.011,.011),gold,['spine_02'])
 ell('Crescent_Medallion_'+str(j),(0,-.222,z1-.012),(.069,.013,.029),gold,['spine_02','spine_01'])
 ell('Crescent_Emblem_'+str(j),(0,-.239,z1-.012),(.021,.009,.018),darkgold,['spine_02','spine_01'])
# Kopeah: a single watertight 360° solid band, fitted to measured V2 rear
# head depth (+.326m at lower band) with an offset ellipse and five front peaks.
# The rear rim is continuous and smooth, not an open line or intersecting spikes.
N=192;vs=[];fs=[]
def peak(a):
 # angle around the canonical front (-Y)
 d=math.atan2(sin(a+pi/2),cos(a+pi/2))
 pts=[(-1.30,0),(-1.03,.077),(-.83,.02),(-.59,.115),(-.36,.035),(0,.185),(.36,.035),(.59,.115),(.83,.02),(1.03,.077),(1.30,0)]
 if d<pts[0][0] or d>pts[-1][0]:return 0
 for (x,y),(xx,yy) in zip(pts,pts[1:]):
  if x<=d<=xx:return y+(yy-y)*(d-x)/(xx-x)
 return 0
def band(a,top=False,inside=False,profile=False):
 front=max(0,-sin(a));bottom=1.370+.025*front
 z=bottom+(.100 if top else 0)+(peak(a) if top and profile else 0)
 # rear is deliberately deeper than front; inner shell clears the actual scalp.
 rx=(.318 if top else .332)-(.009 if inside else 0)
 ry=(.321 if top else .332)-(.009 if inside else 0)
 return (rx*cos(a),.024+ry*sin(a),z)
for ring in range(4):
 for i in range(N):
  a=2*pi*i/N;vs.append(band(a,top=(ring in (1,2)),inside=(ring in (2,3)),profile=True))
for ring in range(4):
 for i in range(N):
  j=(i+1)%N;k=(ring+1)%4
  fs.append((ring*N+i,ring*N+j,k*N+j,k*N+i))
crown=mesh('Kopeah_Continuous_Closed_Shell',vs,fs,gold);bind(crown,['head'])
# Orient crown faces consistently and keep the clean rear ellipse closed.
bm=bmesh.new();bm.from_mesh(crown.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(crown.data);bm.free()
def closed_rim(name,top=False,profile=False):
 vv=[];ff=[];S=10
 for i in range(N):
  a=2*pi*i/N;p=Vector(band(a,top=top,profile=profile))
  rad=Vector((cos(a),sin(a),0))
  for j in range(S):
   w=2*pi*j/S;vv.append(tuple(p+rad*.0055*cos(w)+Vector((0,0,.0055*sin(w)))))
 for i in range(N):
  ni=(i+1)%N
  for j in range(S):nj=(j+1)%S;ff.append((i*S+j,ni*S+j,ni*S+nj,i*S+nj))
 return bind(mesh(name,vv,ff,gold),['head'])
closed_rim('Kopeah_Lower_Closed_Rim')
closed_rim('Kopeah_Upper_Band_Rim',True,False)
closed_rim('Kopeah_Peak_Closed_Rim',True,True)
for i in range(16):
 a=2*pi*i/16;front=max(0,-sin(a));x=.327*cos(a);y=.024+.329*sin(a);z=1.420+.025*front
 ell('Kopeah_Embossed_Bead',(x,y,z),(.010,.010,.012),darkgold,['head'])
# Floral motifs across the front surface of the reference kopeah.
for x in [-.12,0,.12]:
 y=.024-.329*sqrt(max(0,1-(x/.327)**2))-.007
 for i in range(6):
  a=2*pi*i/6;ell('Kopeah_Petal',(x+.015*cos(a),y,1.445+.015*sin(a)),(.009,.007,.012),gold,['head'])
 ell('Kopeah_Flower_Center',(x,y-.005,1.445),(.008,.008,.008),darkgold,['head'])
# QA in rest: the main band must be watertight and clear the scalp.
from mathutils.bvhtree import BVHTree
def local_bvh(ob):
 vs=[ob.matrix_world@v.co for v in ob.data.vertices];fs=[tuple(f.vertices) for f in ob.data.polygons];return BVHTree.FromPolygons(vs,fs)
bm=bmesh.new();bm.from_mesh(crown.data);bad_edges=sum(not e.is_manifold for e in bm.edges);bm.free()
crown_qa={'main_shell_nonmanifold_edges':bad_edges,'head_shell_overlap_pairs':len(local_bvh(crown).overlap(local_bvh(body)))}
assert bad_edges==0,crown_qa
assert crown_qa['head_shell_overlap_pairs']==0,crown_qa
print('KOPEAH QA',crown_qa,flush=True)
# FK motion authored against calibrated V2 bone endpoints; no dependency on Blender-only IK export.
pb=rig.pose.bones;rig.animation_data_create()
def reset():
 for b in pb:b.matrix_basis=Matrix.Identity(4);b.rotation_mode='QUATERNION'
 bpy.context.view_layer.update()
def rootmove(z):
 pb['root'].location=rigdata.bones['root'].matrix_local.to_3x3().inverted()@Vector((0,0,z));bpy.context.view_layer.update()
def aim(n,t):
 b=pb[n];h=b.head.copy();q=(b.tail-h).normalized().rotation_difference((Vector(t)-h).normalized());rot=q@b.matrix.to_quaternion();b.matrix=Matrix.Translation(h)@rot.to_matrix().to_4x4();bpy.context.view_layer.update()
def limb(side,kind,target,pole):
 n1=('upper_arm.' if kind=='arm' else 'thigh.')+side;n2=('forearm.' if kind=='arm' else 'shin.')+side
 a=pb[n1].head.copy();d=Vector(target)-a;axis=d.normalized();l1=pb[n1].length;l2=pb[n2].length;dl=max(abs(l1-l2)+.0001,min(l1+l2-.0001,d.length));p=Vector(pole)-a;p=(p-axis*p.dot(axis)).normalized()
 k=(l1*l1-l2*l2+dl*dl)/(2*dl);j=a+axis*k+p*sqrt(max(0,l1*l1-k*k));t=a+axis*dl;aim(n1,j);aim(n2,t)
 if kind=='leg':b=pb['foot.'+side];aim(b.name,b.head+Vector((0,-1,-.05)))
def key(f):
 for b in pb:
  for prop in ['rotation_quaternion','location','scale']:b.keyframe_insert(prop,frame=f,group=b.name)
def end(name):
 a=rig.animation_data.action;a.name=name;a.use_fake_user=True;rig.animation_data.action=None;reset()
for f in range(0,25,2):
 t=f/24;reset();z=-.025+.035*(1-cos(4*pi*t))*.5;rootmove(z)
 pb['spine_02'].rotation_quaternion=Quaternion((1,0,0),math.radians(9));bpy.context.view_layer.update()
 for side,s,phase in [('L',1,t),('R',-1,t+.5)]:
  v=phase%1;stance=v<.5;w=(v-.5)*2;y=-.12+.48*v if stance else .12*cos(pi*w);up=0 if stance else .095*sin(pi*w)
  limb(side,'leg',(s*.145,y,.088+up),(s*.145,-.45,.25));limb(side,'arm',(s*.39,-.16*cos(2*pi*v),.62+z),(s*.48,.25,.74+z))
 key(1+f)
end('Run_In_Place')
for f in range(0,37,2):
 t=f/36;reset()
 if t<.25:z=-.075*sin(pi*t/.25)
 elif t<.75:z=.32*sin(pi*(t-.25)/.5)
 else:z=-.055*sin(pi*(t-.75)/.25)
 rootmove(z)
 for side,s in [('L',1),('R',-1)]:
  flight=max(0,z);limb(side,'leg',(s*.145,-.012,.088+flight),(s*.145,-.5,.27+z));up=max(0,sin(pi*(t-.25)/.5)) if .25<=t<=.75 else 0;limb(side,'arm',(s*(.43+.04*up),-.07,.63+z+.32*up),(s*.56,.12,.74+z))
 key(1+f)
end('Jump_Normal')
reset();scene.frame_set(1);scene.frame_end=37
# QA: finite deformed coordinates and normalized weights in every modeled part.
models=[o for o in scene.objects if o.type=='MESH'];report={'crown_qa':crown_qa,'mesh_count':len(models),'bone_count':len(bones),'actions':['Run_In_Place','Jump_Normal'],'weights':{},'poses':[]}
for o in models:
 err=max((abs(sum(g.weight for g in v.groups)-1) for v in o.data.vertices),default=0);report['weights'][o.name]=err;assert err<.003,(o.name,err)
for a in ['Run_In_Place','Jump_Normal']:
 rig.animation_data.action=bpy.data.actions[a]
 if len(bpy.data.actions[a].slots):rig.animation_data.action_slot=bpy.data.actions[a].slots[0]
 for f in (range(1,26) if a=='Run_In_Place' else range(1,38)):
  scene.frame_set(f);dep=bpy.context.evaluated_depsgraph_get();finite=True;low=99.;high=-99.
  for o in models:
   e=o.evaluated_get(dep);m=e.to_mesh()
   for v in m.vertices:
    p=e.matrix_world@v.co;finite=finite and all(math.isfinite(c) for c in p);low=min(low,p.z);high=max(high,p.z)
   e.to_mesh_clear()
  assert finite
  from mathutils.bvhtree import BVHTree
  def bv(ob):
   ev=ob.evaluated_get(dep);me=ev.to_mesh();vs=[ev.matrix_world@v.co for v in me.vertices];fs=[tuple(p.vertices) for p in me.polygons];tree=BVHTree.FromPolygons(vs,fs);ev.to_mesh_clear();return tree
  skirt=bv(wrapobj);pairs={side:skirt.overlap(bv(bpy.data.objects['White_Trousers.'+side])) for side in ['L','R']}
  intersections={side:len(pairs[side]) for side in pairs}
  points=[wrapobj.data.polygons[i].center for side in pairs for i,j in pairs[side]]
  if points:print('SKIRT_CONTACT',a,f,[(round(min(v[k] for v in points),3),round(max(v[k] for v in points),3)) for k in range(3)],flush=True)
  report['poses'].append({'action':a,'frame':f,'min_z':round(low,5),'max_z':round(high,5),'finite':finite,'skirt_trouser_triangle_overlap':intersections})
rig.animation_data.action=None;reset();scene.frame_set(1)
rig['Status']='Lampung V2 first outfit + two FK movement tests; facial morphs/cloth solver not yet integrated'
# Keep the saved native scene rest pose, with material colors visible.
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   area.spaces.active.shading.type='MATERIAL';area.spaces.active.region_3d.view_distance=3.6;area.spaces.active.region_3d.view_location=(0,0,.86);area.spaces.active.region_3d.view_rotation=Quaternion((1,0,0),pi/2)
bpy.context.preferences.filepaths.save_version=0;active(rig);bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'lampung-v2-rig.blend'),compress=True)
for o in models:o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(OUT/'lampung-v2-rig.glb'),use_selection=True,export_format='GLB',export_animations=True,export_animation_mode='ACTIONS',export_skins=True,export_morph=True,export_def_bones=True)
(OUT/'rig-qa.json').write_text(json.dumps(report,indent=2));print('LAMPUNG V2 QA',report['mesh_count'],report['bone_count'],report['poses'],flush=True)
