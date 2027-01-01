import sys,pathlib,math,json
from mathutils import Vector
from math import pi,sin,cos
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from build_hair import *
def patterned(n,base,accent,kind):
 m=mat(n,base,.76);im=bpy.data.images.new(n+'_Tile',width=256,height=256,alpha=False)
 px=[]
 for y in range(256):
  for x in range(256):
   u=x%64;v=y%64;d=abs(u-32)+abs(v-32)
   if kind=='batik':flag=abs(d-22)<3 or abs(d-12)<2 or ((u-32)**2+(v-32)**2<10)
   elif kind=='songket':flag=abs(d-23)<4 or abs(d-10)<2 or y%32<2
   elif kind=='plaid':flag=x%32<5 or y%32<5
   elif kind=='stripe':flag=y%32<9
   elif kind=='tattoo':flag=abs(sin(x*.15+y*.12)+cos(y*.21-x*.08))<.25
   else:flag=(abs(u-32)<2 or abs(v-32)<2) and d<25
   c=accent if flag else base;noise=.97+.025*sin(x*2.7+y*1.7);px.extend((*[min(1,q*noise) for q in c],1))
 im.pixels.foreach_set(px);im.pack();node=m.node_tree.nodes.new('ShaderNodeTexImage');node.image=im;node.interpolation='Linear';m.node_tree.links.new(node.outputs['Color'],m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
 return m
def attach(o,rig,bones=None):return bind(o,rig,bones)
def torus(n,c,major,minor,m,rot=(0,0,0),scale=(1,1,1)):
 bpy.ops.mesh.primitive_torus_add(major_segments=32,minor_segments=8,location=c,rotation=rot,major_radius=major,minor_radius=minor);o=bpy.context.object;o.name=n;o.scale=scale;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 for p in o.data.polygons:p.use_smooth=True
 return o
def box(n,c,s,m,bevel=.025):
 bpy.ops.mesh.primitive_cube_add(size=2,location=c);o=bpy.context.object;o.name=n;o.scale=s;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 md=o.modifiers.new('Soft_edges','BEVEL');md.width=bevel;md.segments=3;bpy.ops.object.modifier_apply(modifier=md.name)
 o.data.materials.append(m);return o
def garment(rig,name,m,long=False,loose=False,length=.49):
 rx=.29 if loose else .267;ry=.21 if loose else .191
 rings=[(length,max(rx,.292),max(ry,.218),0,0),(.58,max(rx,.28),max(ry,.206),0,0),(.74,rx+.005,ry+.009,0,0),(.85,.289,.195,0,0),(.90,.245,.168,0,0),(.96,.128,.128,0,0)]
 torso=ringmesh(name+'_Torso',rings,m,wave=.018);parts=[attach(torso,rig,['hips','spine_01','spine_02','neck','clavicle.L','clavicle.R'])]
 for s,side in [(1,'L'),(-1,'R')]:
  a=(s*.202,0,.875);p=(s*.30,0,.817);parts.append(attach(ell(name+'_Shoulder.'+side,(s*.216,0,.879),(.123,.119,.114),m),rig,['clavicle.'+side,'upper_arm.'+side,'spine_02']));end=(s*.49,-.018,.63) if long else (s*.332,-.008,.785)
  pts=[a,p,end];rs=[.115,.104,.080] if long else [.12,.112,.105]
  parts.append(attach(swept(name+'_Sleeve.'+side,pts,rs,m,32),rig,['clavicle.'+side,'upper_arm.'+side,'forearm.'+side]))
  parts.append(attach(swept(name+'_Cuff.'+side,[tuple(Vector(end)-Vector((s*.015,0,-.013))),end],[rs[-1]*1.03,rs[-1]*1.03],m,32),rig,['upper_arm.'+side,'forearm.'+side]))
 return parts
def pants(rig,m,short=False):
 parts=[attach(ell('Trouser_Pelvis',(0,0,.479),(.275,.198,.146),m),rig,['hips','thigh.L','thigh.R']),attach(ringmesh('Trouser_Waist',[(.44,.261,.185,0,0),(.53,.266,.191,0,0),(.57,.26,.186,0,0)],m),rig,'hips')]
 for s,side in [(1,'L'),(-1,'R')]:
  z=.32 if short else .105
  parts.append(attach(ringmesh('Trouser.'+side,[(z,.116 if short else .106,.118,s*.145,0),(.30,.119,.12,s*.145,0),(.45,.136,.15,s*.135,0),(.52,.14,.15,s*.13,0)],m,wave=.012),rig,['hips','thigh.'+side,'shin.'+side]))
 return parts
def wrap(rig,m,z=.24):
 return attach(ringmesh('Kain_Wrap',[(z,.274,.197,0,0),(z+.07,.28,.204,0,0),(.41,.273,.204,0,0),(.54,.27,.192,0,0)],m,wave=.035),rig,['hips','thigh.L','thigh.R'])
def sash(rig,m):
 p=[(-.19,-.123,.89),(-.085,-.206,.80),(.08,-.205,.65),(.21,-.13,.53)]
 o=swept('Selendang',p,[.052]*4,m,16,.18);return attach(o,rig,['spine_02','spine_01','hips'])
def belt(rig,m):
 return attach(ringmesh('Belt',[(.52,.278,.197,0,0),(.56,.28,.197,0,0)],m),rig,'hips')
def shoes(rig,kind,bodycolor,trim):
 m=mat(kind+'_Upper',bodycolor,.63);sole=mat(kind+'_Sole',trim,.74);lace=mat(kind+'_Laces',(.88,.84,.73),.78);parts=[]
 for s,side in [(1,'L'),(-1,'R')]:
  x=s*.145;h=.116 if kind in ['casual','chunky','sneaker','sandal'] else .205 if kind=='high-top' else .24
  parts.append(attach(ell('Sole.'+side,(x,-.058,.038),(.118,.165,.038),sole),rig,'foot.'+side))
  parts.append(attach(ell('Toe_Box.'+side,(x,-.085,.092),(.111,.14,.084),m),rig,'foot.'+side))
  if kind!='sandal':
   parts.append(attach(ringmesh('Upper.'+side,[(.069,.112,.114,x,.006),(h-.016,.11,.106,x,.008),(h,.10,.091,x,.005)],m,wave=.01),rig,['foot.'+side,'shin.'+side]))
   for j in range(4):
    y=-.09-j*.013;z=.14-j*.007
    parts.append(attach(swept('Lace.'+side+str(j),[(x-.052,y,z),(x,y-.007,z+.01),(x+.052,y,z)],[.005]*3,lace,8),rig,'foot.'+side))
  else:
   parts.append(attach(swept('SandalStrap.'+side,[(x-.10,-.07,.068),(x,-.08,.16),(x+.10,-.07,.068)],[.029]*3,m,12,.6),rig,'foot.'+side))
  for j in range(5):parts.append(attach(box('Tread.'+side+str(j),(x,-.15+j*.042,.013),(.092,.014,.006),sole,.004),rig,'foot.'+side))
 return parts
def headwear(rig,kind,m,gold):
 parts=[]
 if kind=='peci' or kind=='songkok':
  parts.append(attach(ringmesh(kind,[(1.42,.285,.228,0,0),(1.57,.265,.218,0,0),(1.60,.21,.175,0,0)],m),rig,'head'));parts.append(attach(ell('CrownTop',(0,0,1.58),(.264,.218,.042),m),rig,'head'))
 elif kind=='crown':
  parts.append(attach(ringmesh('Siger_Base',[(1.41,.305,.246,0,0),(1.49,.295,.23,0,0)],gold),rig,'head'))
  for j in range(9):
   a=2*pi*j/9;p=(.28*cos(a),.22*sin(a),1.49);parts.append(attach(swept('Siger_Point_'+str(j),[p,(p[0]*.94,p[1]*.94,1.64+(.04 if j%2 else 0))],[.039,.002],gold,12,.5),rig,'head'))
 elif kind=='feather':
  parts.append(attach(ringmesh('Woven_Headband',[(1.40,.312,.256,0,0),(1.46,.302,.25,0,0)],m),rig,'head'))
  for j in range(11):
   a=pi*(j/10);x=.26*cos(a);y=.18*sin(a);parts.append(attach(swept('Ceremonial_Feather_'+str(j),[(x,y,1.43),(x*1.15,y+.03,1.58),(x*1.30,y+.06,1.72)],[.023,.042,.002],gold,10,.23),rig,'head'))
 elif kind=='hat':
  parts.append(attach(ell('Hat_Crown',(0,0,1.49),(.285,.245,.135),m),rig,'head'));parts.append(attach(ell('Hat_Brim',(0,0,1.42),(.40,.34,.029),gold),rig,'head'))
 else: # blangkon, udeng, deta, lenso, decorative folds
  parts.append(attach(ringmesh(kind+'_Band',[(1.36,.31,.263,0,0),(1.46,.303,.25,0,0),(1.53,.25,.219,0,0)],m,wave=.04),rig,'head'))
  parts.append(attach(ell(kind+'_Wrap',(0,.075,1.53),(.24,.20,.09),m),rig,'head'))
  parts.append(attach(swept(kind+'_Fold',[(-.20,-.19,1.41),(0,-.245,1.49),(.22,-.13,1.47)],[.03,.04,.024],gold,12,.42),rig,'head'))
 return parts
def cape(rig,m):
 vs=[];faces=[];uv=[];nr=22;nc=24
 for i in range(nr+1):
  t=i/nr
  for j in range(nc+1):
   u=j/nc*2-1;x=u*(.20+.145*t);y=.16+.14*t+.024*sin(u*5*pi)*t;z=.94-.65*t;vs.append((x,y,z));uv.append((j/nc,t))
 for i in range(nr):
  for j in range(nc):a=i*(nc+1)+j;faces.append((a,a+1,a+nc+2,a+nc+1))
 o=mesh('Cape_Cloth',vs,faces,m,uv);attach(o,rig,'spine_02');pin=o.vertex_groups.new(name='Cloth_Pin');pin.add(list(range(nc+1)),1,'REPLACE')
 # Actual authoring cloth modifier + pinned shoulder row; not exported as runtime physics.
 mod=o.modifiers.new('Cape Cloth Simulation','CLOTH');mod.settings.vertex_group_mass=pin.name;mod.settings.mass=.25;mod.settings.tension_stiffness=15;mod.settings.compression_stiffness=12;mod.settings.bending_stiffness=.5;mod.collision_settings.use_collision=True
 body=bpy.data.objects['Body'];body.modifiers.new('Body Collision','COLLISION');return o
def outfit(name,idx,spec):
 rig=load();
 for nm in ['Base_Shorts','Waistband']:
  ob=bpy.data.objects.get(nm)
  if ob:ob.hide_render=True;ob.hide_set(True)
 c,detail,kind,hat,lower=spec;main=mat(name+'_Fabric',c,.76);trim=mat(name+'_Trim',detail,.67);gold=mat(name+'_Metal',(.77,.57,.20),.37,.65)
 pattern=patterned(name+'_Pattern',c,detail,'batik' if kind=='batik' else 'songket' if kind in ('traditional','hero') else 'stripe' if kind=='stripe' else 'tattoo' if kind=='tattoo' else 'plaid')
 long=kind in ['formal','traditional','batik','cape','hero','tattoo','hoodie'];upper=pattern if kind in ('batik','tattoo','stripe') else main
 parts=garment(rig,name,upper,long,kind in ('hoodie','oversized','cape'),.45 if kind in ('cape','oversized') else .50)
 if lower=='wrap':parts+=[wrap(rig,pattern),belt(rig,trim)]
 else:parts+=pants(rig,trim,lower=='short')
 if kind in ('traditional','hero','batik'): parts.append(sash(rig,pattern))
 if kind=='formal':
  for s in [-1,1]:
   parts.append(attach(swept('Lapel.'+str(s),[(s*.105,-.153,.935),(s*.17,-.213,.84),(s*.065,-.229,.73)],[.029,.037,.015],trim,12,.28),rig,['spine_02','spine_01']))
  red=mat('Tie_Red',(.6,.13,.12),.5)
  parts.append(attach(swept('Formal_Tie',[(0,-.154,.93),(0,-.224,.81),(0,-.230,.65)],[.025,.04,.015],red,12,.25),rig,['spine_02','spine_01']))
 if kind=='hoodie':
  parts.append(attach(torus('Hood_Roll',(0,.055,.96),.145,.045,main,rot=(.35,0,0),scale=(1,.9,.9)),rig,'spine_02'))
  parts.append(attach(box('Kangaroo_Pocket',(0,-.20,.61),(.12,.022,.07),main,.025),rig,'spine_01'))
 if kind in ('cape','hero'):parts.append(cape(rig,trim));parts.append(attach(box('Chest_Emblem',(0,-.229,.79),(.053,.017,.048),gold,.012),rig,'spine_02'))
 if kind in ('traditional','formal','batik','hero'):
  for j in range(4):parts.append(attach(ell('Button_'+str(j),(0,-.227,.84-j*.073),(.015,.009,.015),gold if kind!='formal' else trim),rig,['spine_01','spine_02']))
 if hat!='none':parts+=headwear(rig,hat,pattern if hat not in ('peci','songkok') else mat('Peci_Black',(.06,.056,.05),.72),gold)
 parts+=shoes(rig,'sandal' if lower=='wrap' else 'casual',(.22,.16,.11),(.13,.10,.08))
 save_asset('outfits',name,[idx],rig,parts,dict(hide_base_shorts=True,coverage='procedural interpretation from sheet; cultural and fit review pending',cloth_simulation='Cape only: Blender pinned cloth and body collider; GLB rest mesh, no runtime solver' if kind in ('cape','hero') else 'skinned cloth; dynamic simulation pending'))
outfits=[
 ('01-modern-casual',76,((.83,.51,.21),(.27,.39,.48),'hoodie','none','short')),
 ('02-modern-formal',7,((.09,.14,.22),(.13,.18,.23),'formal','none','long')),
 ('03-jawa',12,((.10,.09,.075),(.73,.40,.19),'traditional','blangkon','wrap')),
 ('04-batik-koko',49,((.42,.22,.11),(.95,.68,.34),'batik','peci','long')),
 ('05-nusantara',73,((.87,.83,.71),(.64,.21,.12),'traditional','udeng','wrap')),
 ('06-lampung',75,((.94,.86,.62),(.57,.19,.08),'traditional','crown','wrap')),
 ('07-papua',60,((.65,.46,.23),(.32,.20,.11),'traditional','feather','wrap')),
 ('08-maluku',34,((.94,.9,.78),(.65,.12,.13),'traditional','lenso','long')),
 ('09-ntt',16,((.28,.16,.20),(.72,.47,.28),'traditional','hat','wrap')),
 ('10-minangkabau',8,((.10,.095,.08),(.70,.32,.18),'traditional','deta','wrap')),
 ('11-bali',57,((.93,.89,.75),(.46,.24,.1),'traditional','udeng','wrap')),
 ('12-dayak',48,((.65,.43,.20),(.25,.13,.10),'traditional','feather','wrap')),
 ('13-bugis-makassar',15,((.62,.10,.10),(.85,.59,.16),'traditional','songkok','wrap')),
 ('14-kaos-santai',41,((.87,.85,.78),(.25,.41,.51),'casual','none','short')),
 ('15-oversized-distro',9,((.16,.17,.18),(.20,.22,.23),'oversized','none','short')),
 ('16-jubah-modern',23,((.18,.23,.27),(.09,.12,.15),'cape','none','long')),
 ('17-jubah-pahlawan',20,((.08,.24,.37),(.14,.38,.51),'hero','none','long')),
 ('18-kaos-tato',35,((.16,.14,.12),(.49,.32,.21),'tattoo','none','short')),
 ('19-tato-full-print',64,((.65,.52,.35),(.20,.12,.09),'tattoo','none','short'))]
for name,idx,spec in outfits:outfit(name,idx,spec)
for name,kind,idx,c,t in [
 ('20-modern-casual','casual',6,(.78,.82,.82),(.22,.55,.58)),('21-chunky-streetwear','chunky',3,(.19,.20,.17),(.75,.81,.36)),('22-outdoor-boots','combat',63,(.54,.37,.22),(.15,.13,.1)),('23-leather-boots','boot',27,(.50,.24,.12),(.24,.15,.09)),('24-high-top','high-top',4,(.12,.23,.42),(.9,.86,.76)),('sandal-selop','sandal',65,(.56,.36,.20),(.32,.20,.12))]:
 rig=load();parts=shoes(rig,kind,c,t);save_asset('footwear',name,[idx],rig,parts,dict(physics='Foot and shin skin weights; foot roll/contact validation pending'))
# head and body separate props from reference sheets 1 and 2.
for name,idx,kind in [('peci',74,'peci'),('blangkon',74,'blangkon'),('udeng',74,'udeng'),('topi',74,'hat')]:
 rig=load();m=mat(name,(.21,.12,.08));g=mat('Trim',(.74,.39,.18));parts=headwear(rig,kind,m,g);save_asset('accessories',name,[idx],rig,parts,dict(socket='head'))
for name in ['kacamata','headset','tas-ransel','tas-selempang','jam-tangan','keris-prop']:
 rig=load();m=mat(name+'_Base',(.22,.13,.075),.49);tr=mat(name+'_Trim',(.12,.14,.15),.42);parts=[]
 if name=='kacamata':
  for s in [-1,1]:
   parts.append(attach(torus('Frame'+str(s),(s*.135,-.29,1.22),.087,.011,tr,rot=(pi/2,0,0),scale=(1,1,.91)),rig,'head'))
   parts.append(attach(swept('Temple'+str(s),[(s*.222,-.285,1.23),(s*.301,-.05,1.23)],[.009,.008],tr),rig,'head'))
  parts.append(attach(swept('Bridge',[(-.052,-.294,1.235),(0,-.31,1.25),(.052,-.294,1.235)],[.009]*3,tr),rig,'head'))
 elif name=='headset':
  parts.append(attach(swept('Headband',[(.34*cos(a),0,1.26+.34*sin(a)) for a in [i*pi/24 for i in range(25)]],[.03]*25,tr),rig,'head'))
  for s in [-1,1]:parts.append(attach(ell('EarPad'+str(s),(s*.337,0,1.18),(.045,.097,.11),m),rig,'head'))
 elif name in ['tas-ransel','tas-selempang']:
  if name=='tas-ransel':
   parts.append(attach(box('Backpack',(0,.23,.70),(.17,.12,.21),m,.055),rig,'spine_02'))
   parts.append(attach(box('FrontPocket',(0,.345,.63),(.13,.038,.093),tr,.026),rig,'spine_02'))
   for s in [-1,1]:parts.append(attach(swept('Strap'+str(s),[(s*.13,.20,.89),(s*.13,-.04,.94),(s*.12,-.19,.75),(s*.13,-.13,.59),(s*.15,.19,.59)],[.026]*5,m,12,.45),rig,['spine_02','spine_01']))
  else:
   parts.append(attach(box('Satchel',(.22,-.07,.51),(.11,.09,.13),m,.025),rig,'hips'));parts.append(sash(rig,tr))
 elif name=='jam-tangan':
  parts.append(attach(torus('WatchBand',(.49,-.018,.63),.071,.014,m,rot=(0,pi/2,0)),rig,'forearm.L'))
  parts.append(attach(ell('WatchFace',(.49,-.095,.63),(.045,.013,.045),tr),rig,'forearm.L'))
 else: # decorative sheathed Indonesian heritage prop; no functional mechanism.
  parts.append(attach(swept('Decorative_Sheath',[(.23,.10,.57),(.29,.13,.44),(.33,.13,.30)],[.040,.033,.012],m,16,.5),rig,'hips'))
  parts.append(attach(ell('Decorative_Handle',(.22,.10,.61),(.035,.027,.065),tr),rig,'hips'))
 save_asset('accessories',name,[74 if name in ('kacamata','headset') else 65],rig,parts,dict(socket='head' if name in ('kacamata','headset') else 'body',physics='bound to parent bones; accessories remain separate reusable geometry'))
(ROOT/'qa/wardrobe-catalog.json').write_text(json.dumps(schema,indent=2));print('WARDROBE COMPLETE',len(schema),flush=True)

