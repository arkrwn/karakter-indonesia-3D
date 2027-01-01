import bpy, sys, pathlib, math, json, bmesh
from mathutils import Vector, Quaternion
from math import pi,sin,cos,sqrt
ROOT=pathlib.Path(__file__).resolve().parents[1];DEST=ROOT;MODELS=DEST/'studio/models';BASE=DEST/'assets/blender/base.blend'
# Use established sculpture helpers but the validated V2 skeleton and separate output root.
ns={'__file__':str(ROOT/'tools/lib/build_hair.py'),'__name__':'catalog_helpers'}
exec((ROOT/'tools/lib/build_hair.py').read_text(),ns)
ward=(ROOT/'tools/lib/build_wardrobe.py').read_text()
exec(ward[ward.index('def patterned'):ward.index('outfits=[')],ns)
def load():
 bpy.ops.wm.open_mainfile(filepath=str(BASE));r=bpy.data.objects['IndoChar_Rig'];r.animation_data_clear()
 for o in list(bpy.context.scene.objects):
  if o.type=='MESH':bpy.data.objects.remove(o,do_unlink=True)
 for a in list(bpy.data.actions):bpy.data.actions.remove(a)
 bpy.context.preferences.filepaths.save_version=0
 return r
ns['load']=load
mat=ns['mat'];mesh=ns['mesh'];ell=ns['ell'];swept=ns['swept'];ringmesh=ns['ringmesh'];bind=ns['bind'];patterned=ns['patterned'];box=ns['box'];torus=ns['torus'];garment=ns['garment'];pants=ns['pants'];shoes=ns['shoes'];sash=ns['sash'];belt=ns['belt'];active=ns['active']
def save_asset(cat,name,idx,rig,parts,extra):
 path=MODELS/cat/(name+'.glb');path.parent.mkdir(parents=True,exist_ok=True)
 # Fit nonregional old head pieces to deeper approved head, via local-coordinate adjustment.
 if cat=='hair' or (cat=='accessories' and name in ['peci','blangkon','udeng','topi','kacamata','headset']):
  for o in parts:
   for v in o.data.vertices:
    p=o.matrix_local@v.co
    if p.z>1.02:
     # only rear hair extends to depth of this measured body; front facial placement stays original
     p.y=p.y*1.18+.009 if p.y>0 else p.y
     v.co=o.matrix_local.inverted()@p
  for b in rig.data.bones:
   if b.name.startswith('hair.'):pass
 active(rig)
 for o in parts:o.select_set(True)
 bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,export_animations=False,export_morph=True,export_skins=True,export_yup=True,export_def_bones=True)
 dest=DEST/'assets/blender/modules'/cat/(name+'.blend');dest.parent.mkdir(parents=True,exist_ok=True);bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
 meta={'id':name,'category':cat,'references':idx,'url':str(path.relative_to(DEST/'studio')),'parts':[o.name for o in parts],**extra}
 (path.with_suffix('.json')).write_text(json.dumps(meta,indent=2));print('MODULE',cat,name,len(parts),flush=True)
ns['save_asset']=save_asset
# Need modern garments with independent headwear and shoes instead of hardcoded accessories.
def safe_wrap(rig,m,bottom=.26):
 o=ringmesh('Kain_Wrap',[(bottom,.325,.319,0,0),(.36,.326,.311,0,0),(.43,.327,.306,0,0),(.49,.319,.28,0,0),(.54,.294,.221,0,0)],m,wave=.015)
 bind(o,rig,['hips','thigh.L','thigh.R'])
 for v in o.data.vertices:
  s='L' if v.co.x>=0 else 'R';a=.22*max(0,min(1,(.54-v.co.z)/max(.1,.54-bottom)))
  for g in o.vertex_groups:g.remove([v.index])
  o.vertex_groups['hips'].add([v.index],1-a,'REPLACE')
  if a:o.vertex_groups['thigh.'+s].add([v.index],a,'REPLACE')
 return o
def capsule(n,pts,rs,m,r,b,aspect=1):return bind(swept(n,pts,rs,m,16,aspect),r,b)
def disk(n,c,s,m,r,b):return bind(ell(n,c,s,m),r,b)
def ring(n,spec,m,r,b):return bind(ringmesh(n,spec,m,96),r,b)
def trim_band(r,m,z=.535):return ring('Waist_Trim',[(z-.022,.318,.262,0,0),(z+.022,.297,.231,0,0)],m,r,'hips')
def clothing(name,idx,c,detail,kind,lower='long',role='unisex',reg=None):
 r=load();main=mat(name+'_Fabric',c,.76);accent=mat(name+'_Trim',detail,.64);g=mat('Gold_Embroidery',(.91,.68,.23),.36,.56)
 pat=patterned(name+'_Woven',c,detail,'batik' if kind=='batik' else 'songket' if reg else 'stripe' if kind=='stripe' else 'tattoo' if kind=='tattoo' else 'plaid')
 clothbase=(.38,.13,.14) if reg in ('lampung','minangkabau','ntt','betawi','maluku') else (.31,.16,.10) if reg else c
 if reg=='bugis-makassar':clothbase=(.48,.14,.16)
 if role=='wanita' and reg in ('lampung','aceh','banjar','palembang','bali','minangkabau','bugis-makassar'):clothbase=(.44,.25,.11)
 wrapmat=patterned(name+'_Cloth',clothbase,(.86,.64,.24) if reg else detail,'plaid' if reg=='bugis-makassar' else 'batik' if reg in ('jawa','bali') else 'songket')
 trouser=mat(name+'_Underlayer',(.92,.87,.74) if reg=='lampung' and role=='pria' else (.14,.11,.095) if reg else detail,.78)
 islong=kind in ('formal','batik','hoodie','hero','cape','traditional') and (role!='wanita' or reg in ('lampung','aceh','betawi'))
 if reg and role=='pria':islong=reg in ('lampung','jawa','bugis-makassar','maluku','minangkabau','aceh','betawi')
 if reg and role=='wanita':islong=reg in ('betawi','maluku','aceh')
 parts=garment(r,name,pat if kind in ('batik','tattoo','stripe') else main,islong,kind in ('hoodie','cape','oversized'),.46 if kind=='oversized' else .515)
 if lower=='wrap':
  parts+=pants(r,trouser,False);parts.append(safe_wrap(r,wrapmat,.18 if role=='wanita' else .29))
 elif lower=='fringe':
  parts+=pants(r,accent,True);parts.append(ring('Woven_Skirt_Core',[(.34,.315,.28,0,0),(.52,.286,.22,0,0)],pat,r,['hips','thigh.L','thigh.R']))
  for j in range(50):
   a=2*pi*j/50;x=.31*cos(a);y=.285*sin(a);z=.51;parts.append(capsule('Fiber_Tassel',[(x,y,z),(x*1.025,y*1.025,.39),(x*1.09,y*1.06,.25+.018*sin(j*2))],[.011,.009,.006],accent,r,'hips',.6))
 else:parts+=pants(r,accent,lower=='short')
 if reg:
  # Waist binding is an interchangeable module; only decorative sewn fabric remains.
  if role=='wanita':
   y=-.205
   for j in range(5):
    z=.83-j*.055;w=.073+.012*j
    parts.append(capsule('Woven_Bodice_Edge',[(-w,y,z),(0,y-.013,z-.025),(w,y,z)],[.007]*3,g,r,['spine_02','spine_01']))
   # Short gold-overlaid shoulder piece, distinct from men's shirt.
   for side,ss in [('L',1),('R',-1)]:
    parts.append(disk('Shoulder_Embroidery',(ss*.205,-.098,.87),(.072,.036,.047),g,r,['clavicle.'+side,'upper_arm.'+side]))
  # traced design categories; gold edged neckline and diagonal sash for traditional clothing.
  parts.append(ring('Gold_Neck_Binding',[(.913,.15,.12,0,0),(.94,.122,.109,0,0)],g,r,['neck','spine_02']))
  # Selendang is independently selectable.
  for j in range(3):
   z=.85-j*.085;parts.append(disk('Embroidered_Clasp',(0,-.218,z),(.015,.008,.014),g,r,['spine_01','spine_02']))
  for s,side in [(1,'L'),(-1,'R')]:
   end=(s*.463,-.022,.645) if islong else (s*.315,-.006,.793)
   p=Vector(end);q=p+Vector((-s*.018,0,.016))
   parts.append(capsule('Sleeve_Gold_Piping',[q,end],[.091 if islong else .112]*2,g,r,['upper_arm.'+side,'forearm.'+side]))
 if kind=='formal':
  for s in [-1,1]:parts.append(capsule('Jacket_Lapel',[(s*.105,-.153,.935),(s*.17,-.213,.84),(s*.065,-.229,.73)],[.029,.037,.015],accent,r,['spine_02','spine_01'],.28))
  red=mat('Tie_Red',(.6,.13,.12),.5);parts.append(capsule('Tie',[(0,-.154,.93),(0,-.224,.81),(0,-.230,.65)],[.024,.036,.014],red,r,['spine_02','spine_01'],.3))
 if kind=='hoodie':
  parts.append(bind(torus('Hood_Roll',(0,.055,.96),.145,.045,main,rot=(.35,0,0),scale=(1,.9,.9)),r,'spine_02'))
  parts.append(bind(box('Hoodie_Pocket',(0,-.22,.61),(.12,.022,.07),main,.025),r,'spine_01'))
 if kind=='hero':
  bronze=mat('Hero_Copper',(.64,.33,.17),.35,.54)
  blue=mat('Hero_Armor_Blue',(.09,.25,.36),.43,.35)
  parts.append(disk('Chest_Plate',(0,-.177,.77),(.235,.081,.139),blue,r,['spine_01','spine_02']))
  parts.append(capsule('Chest_Trim',[(-.21,-.19,.79),(-.13,-.256,.72),(0,-.268,.67),(.13,-.256,.72),(.21,-.19,.79)],[.014]*5,bronze,r,['spine_01','spine_02']))
  parts.append(disk('Chest_Crest',(0,-.275,.79),(.056,.018,.055),g,r,'spine_02'))
  parts.append(ring('Hero_Waist_Belt',[(.51,.302,.238,0,0),(.56,.298,.229,0,0)],bronze,r,'hips'))
  for ss,side in [(1,'L'),(-1,'R')]:
   parts.append(disk('Layered_Pauldron',(ss*.225,0,.866),(.142,.141,.10),blue,r,['clavicle.'+side,'upper_arm.'+side]))
   parts.append(capsule('Pauldron_Trim',[(ss*.20,-.118,.885),(ss*.29,-.135,.85),(ss*.34,-.093,.816)],[.012]*3,bronze,r,['upper_arm.'+side]))
   parts.append(capsule('Bracer',[(ss*.37,-.016,.74),(ss*.44,-.02,.67)],[.104,.088],blue,r,'forearm.'+side))
   parts.append(capsule('Bracer_Trim',[(ss*.43,-.018,.685),(ss*.45,-.019,.664)],[.092,.089],bronze,r,'forearm.'+side))
 if kind in ('hero','cape'):
  vs=[];fs=[];uv=[]
  for i in range(22):
   t=i/21
   for j in range(25):
    u=2*j/24-1;vs.append((u*(.20+.17*t),.16+.15*t+.024*sin(u*5*pi)*t,.94-.65*t));uv.append((j/24,t))
  for i in range(21):
   for j in range(24):a=i*25+j;fs.append((a,a+1,a+26,a+25))
  o=bind(mesh('Cape_Cloth',vs,fs,accent,uv),r,'spine_02');parts.append(o)
  parts.append(bind(box('Chest_Emblem',(0,-.229,.79),(.053,.017,.048),g,.012),r,'spine_02'))
 coverage=['torso','upperarm','hips','thigh']+(['forearm'] if islong else [])+(['shin'] if lower in ('long','wrap') else [])
 save_asset('outfits',name,idx,r,parts,{'role':role,'region':reg,'coverage':coverage,'kind':kind,'status':'V2 procedural interpretation; visual/fit QA required'})
# New 13-region male/female combinations from provided sheets. Palette and silhouette mapped per reference.
# id: region, main, accent, headwear male, headwear female, lower
regiondata={
'lampung':((.95,.92,.82),(.47,.15,.19),'kopeah','siger','wrap'),
'minangkabau':((.45,.11,.12),(.81,.56,.23),'deta','suntiang','wrap'),
'bali':((.86,.67,.29),(.42,.22,.10),'udeng','gelungan','wrap'),
'jawa':((.33,.18,.105),(.75,.52,.22),'blangkon','cunduk','wrap'),
'bugis-makassar':((.64,.38,.16),(.92,.69,.24),'songkok','saloko','wrap'),
'dayak':((.25,.16,.10),(.82,.37,.17),'dayak-feather','lavung','wrap'),
'papua':((.46,.32,.18),(.77,.60,.33),'papua-feather','papua-flower','fringe'),
'maluku':((.69,.13,.13),(.30,.15,.12),'berang','konde','wrap'),
'ntt':((.30,.16,.15),(.74,.46,.25),'tiilangga','bula-molik','wrap'),
'aceh':((.48,.19,.12),(.76,.52,.19),'meukeutop','patham','wrap'),
'banjar':((.52,.32,.16),(.84,.59,.25),'laung','amar','wrap'),
'palembang':((.55,.32,.16),(.84,.59,.23),'pak-sangko-pria','pak-sangko-wanita','wrap'),
'betawi':((.10,.13,.12),(.57,.20,.19),'peci-betawi','siangko','long'),
}
newrefs=json.loads((DEST/'references/regional-accessories.json').read_text())
def closed_band(r,name,m,bottom=1.37,upper=1.48,rx=.333,ry=.342,peakfun=None,cap=False):
 N=128;vs=[];fs=[]
 for k in range(4):
  top=k in [1,2];inn=k in [2,3]
  for i in range(N):
   a=2*pi*i/N;z=upper if top else bottom
   if top and peakfun:z+=peakfun(a)
   xx=rx-(.012 if inn else 0)-(.009 if top else 0);yy=ry-(.012 if inn else 0)-(.01 if top else 0)
   vs.append((xx*cos(a),.024+yy*sin(a),z))
 for k in range(4):
  for i in range(N):j=(i+1)%N;l=(k+1)%4;fs.append((k*N+i,k*N+j,l*N+j,l*N+i))
 o=mesh(name,vs,fs,m);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges);bm.to_mesh(o.data);bm.free()
 return bind(o,r,'head')
def crown(r,kind,main,gold,accent):
 parts=[];f=lambda a:math.atan2(sin(a+pi/2),cos(a+pi/2))
 def w(a):return max(0,1-abs(f(a))/1.32)
 def jag(a,n=9,h=.15):return h*w(a)*abs(cos(f(a)*n*pi/2.65))
 if kind=='kopeah':
  parts.append(closed_band(r,'Kopeah_360',gold,peakfun=lambda a:jag(a,5,.175)))
 elif kind in ('siger','saloko','bula-molik'):
  parts.append(closed_band(r,kind+'_Closed_360',gold,1.37,1.438,peakfun=lambda a:(.18*(abs(f(a))/1.25)**1.5+.035) if kind=='bula-molik' and abs(f(a))<1.25 else jag(a,9 if kind=='siger' else 7,.24)))
  if kind=='siger':
   for i in range(9):
    a=-pi/2+(i-4)*.25;x=.32*cos(a);y=.024+.33*sin(a);z=1.51+.18*(1-abs(i-4)/5)
    parts.append(capsule('Siger_Floral_Stem',[(x,y,1.45),(x*1.06,y,z)],[.006,.005],gold,r,'head'))
    flower(parts,r,(x*1.06,y,z),gold,accent,.025)
 elif kind in ('suntiang','gelungan','siangko','amar','patham','pak-sangko-wanita','cunduk'):
  parts.append(closed_band(r,kind+'_Closed_360',gold,1.367,1.46,peakfun=lambda a:jag(a,7,.09) if kind!='cunduk' else 0))
  count=17 if kind in ('suntiang','gelungan') else 9
  rows=3 if kind=='suntiang' else 2 if kind in ('gelungan','siangko','amar','patham','pak-sangko-wanita') else 1
  for row in range(rows):
   for i in range(count):
    a=-pi/2+(i-(count-1)/2)*2.6/(count-1);x=(.33+row*.010)*cos(a);y=.024+(.33+row*.005)*sin(a);z=1.50+(.09+.045*row)*w(a)+row*.044
    parts.append(capsule('FlowerStem',[(x*.92,y,1.46),(x,y,z)],[.007,.005],gold,r,'head'))
    flower(parts,r,(x,y,z),gold,accent,.018 if rows>1 else .027)
  for s in [-1,1]:
   for j in range(3):
    x=s*(.30+j*.022);y=-.12-j*.015
    parts.append(capsule('Dangle',[(x,y,1.44),(x,y,1.23+.018*j)],[.004,.004],gold,r,'head'))
    for z in [1.29,1.25+.018*j]:parts.append(disk('Dangle_Bead',(x,y,z),(.009,.009,.015),gold,r,'head'))
 elif kind in ('papua-feather','papua-flower','dayak-feather','lavung'):
  parts.append(closed_band(r,kind+'_Woven_360',main,1.355,1.445))
  for i in range(16):
   a=2*pi*i/16;x=.331*cos(a);y=.024+.34*sin(a);parts.append(disk('Bead',(x,y,1.4),(.014,.014,.015),gold,r,'head'))
  count=11 if kind.startswith('papua') else 7
  for i in range(count):
   a=-pi/2+(i-(count-1)/2)*2.5/(count-1);x=.30*cos(a);y=.024+.30*sin(a)
   z=1.60+.10*w(a);parts.append(capsule('Sculpted_Feather',[(x,y,1.44),(x*1.19,y*1.03,z-.055),(x*1.35,y*1.08,z)],[.018,.035,.002],accent,r,'head',.28))
   parts.append(capsule('Feather_Quill',[(x,y,1.44),(x*1.19,y*1.03,z-.055),(x*1.35,y*1.08,z)],[.0035]*3,gold,r,'head'))
 elif kind=='tiilangga':
  parts.append(disk('Woven_Hat_Crown',(0,.024,1.49),(.323,.324,.143),main,r,'head'))
  parts.append(disk('Broad_Woven_Brim',(0,.024,1.44),(.455,.40,.034),gold,r,'head'))
  parts.append(capsule('Decorative_Peak',[(0,-.08,1.50),(0,-.09,1.65),(0,-.07,1.75)],[.051,.037,.002],gold,r,'head',.43))
 elif kind in ('peci-betawi','songkok'):
  parts.append(closed_band(r,kind+'_Cap_360',main,1.41,1.60,.326,.33))
  parts.append(disk('Cap_Top',(0,.024,1.59),(.312,.313,.036),main,r,'head'));parts.append(disk('Cap_Badge',(0,-.315,1.49),(.026,.009,.029),gold,r,'head'))
 elif kind=='konde':
  parts.append(disk('Konde_Bun',(0,.34,1.39),(.18,.145,.14),main,r,'head'))
  for i in range(7):
   a=i*pi/6;x=.15*cos(a);y=.38;z=1.39+.14*sin(a);flower(parts,r,(x,y,z),gold,accent,.023)
 else:
  parts.append(closed_band(r,kind+'_Closed_360',main,1.37,1.49,peakfun=lambda a:.10*w(a) if kind in ('laung','pak-sangko-pria','meukeutop') else .04*sin(a*2)))
  parts.append(disk('Woven_Fold',(0,.027,1.49),(.312,.314,.12 if kind=='meukeutop' else .085),main,r,'head'))
  parts.append(capsule('Diagonal_Crown_Trim',[(-.25,-.20,1.43),(0,-.316,1.54),(.25,-.20,1.49)],[.018,.020,.018],gold,r,'head',.55))
  if kind in ('meukeutop','laung','pak-sangko-pria'):flower(parts,r,(0,-.314,1.52),gold,accent,.037)
 return parts
def flower(parts,r,c,g,a,s):
 x,y,z=c
 for j in range(6):
  t=2*pi*j/6;parts.append(disk('Flower_Petal',(x+s*.68*cos(t),y,z+s*.68*sin(t)),(s*.45,s*.23,s*.45),g,r,'head'))
 parts.append(disk('Flower_Center',(x,y-.004,z),(s*.33,s*.22,s*.33),a,r,'head'))
def regional_accessories(entry):
 reg=entry['region'];role=entry['role'];idx=[entry['sheet']];key=reg+'-'+role;c,a,mh,fh,lower=regiondata[reg];kind=mh if role=='pria' else fh
 for slot in ['headwear','necklace','belt','bracelet','sash','footwear']+(['earrings'] if role=='wanita' else ['heritage-prop']):
  r=load();gold=mat('Satin_Gold',(.91,.68,.23),.30,.68);dark=mat('Gold_Shadow',(.56,.37,.15),.46,.48);main=patterned(reg+'_Weave',c,a,'songket');accent=mat('Accent',a,.68);parts=[]
  if slot=='headwear':
   black=mat('Hair_Black',(.09,.065,.05),.49)
   if kind in ('peci-betawi','konde'):main=black
   if kind.startswith('papua') or kind=='dayak-feather' or kind=='lavung':accent=mat('Feather_Color',(.18,.13,.10) if kind.startswith('papua') else (.83,.78,.64),.75)
   parts=crown(r,kind,main,gold,accent)
  elif slot=='necklace':
   rows=3 if role=='wanita' or reg in ('lampung','palembang','banjar','aceh') else 2
   for row in range(rows):
    rx=.135+.023*row;z0=.92;depth=.077+.068*row;pts=[(rx*cos(pi+t*pi),-.155-(.048+.015*row)*sin(t*pi),z0-depth*sin(t*pi)) for t in [i/32 for i in range(33)]]
    parts.append(capsule('Necklace_Chain',pts,[.008]*len(pts),gold,r,['spine_02','spine_01']))
    for j in range(2,31,4):
     parts.append(disk('Necklace_Bead',pts[j],(.012,.012,.013),accent if reg in ('dayak','papua','maluku','ntt') else gold,r,['spine_02','spine_01']))
    parts.append(disk('Pendant',(0,-.214-.014*row,z0-depth-.008),(.035+.013*row,.011,.023),gold,r,['spine_02','spine_01']))
  elif slot=='belt':
   parts.append(trim_band(r,main));parts.append(disk('Pending_Emblem',(0,-.268,.535),(.062,.015,.034),gold,r,'hips'));parts.append(disk('Pending_Center',(0,-.283,.535),(.024,.008,.018),dark,r,'hips'))
  elif slot=='bracelet':
   for s,side in [(1,'L'),(-1,'R')]:
    for j in range(2):
     p=(s*(.426+.024*j),-.019,.675-.023*j);q=(p[0]+s*.025,p[1],p[2]-.021);parts.append(capsule('Wrist_Cuff',[p,q],[.090,.090],gold,r,'forearm.'+side))
    p=(s*.275,0,.817);q=(s*.304,-.005,.791);parts.append(capsule('Upper_Armlet',[p,q],[.126,.124],main if reg in ('dayak','papua') else gold,r,'upper_arm.'+side))
  elif slot=='sash':parts.append(sash(r,main))
  elif slot=='footwear':parts=shoes(r,'sandal',(.21,.13,.08) if role=='pria' else (.40,.25,.13),(.14,.10,.07))
  elif slot=='earrings':
   for s in [-1,1]:
    for j in range(2):
     x=s*.307;y=-.045;z=1.18-j*.048;parts.append(disk('Ear_Ornament',(x,y,z),(.018,.014,.021),gold,r,'head'))
     parts.append(capsule('Ear_Drop',[(x,y,z),(x,y,z-.049)],[.005,.005],gold,r,'head'))
  elif slot=='heritage-prop':
   # Stylized decorative sheathed costume silhouette, no functional weapon geometry.
   parts.append(capsule('Ceremonial_Sheathed_Prop',[(.26,.12,.57),(.30,.15,.45),(.36,.15,.31)],[.037,.035,.013],main,r,'hips',.55))
   parts.append(disk('Ceremonial_Ornament',(.25,.12,.618),(.034,.028,.055),gold,r,'hips'))
  save_asset(slot,key+'-'+slot,idx,r,parts,{'role':role,'region':reg,'style':kind if slot=='headwear' else slot,'coverage':['foot'] if slot=='footwear' else [],'status':'V2 interpreted accessory geometry'})
modern=[
('01-modern-casual',1,(.83,.51,.21),(.27,.39,.48),'hoodie','short'),
('02-modern-formal',2,(.09,.14,.22),(.13,.18,.23),'formal','long'),
('04-batik-koko',4,(.42,.22,.11),(.95,.68,.34),'batik','long'),
('05-nusantara',5,(.87,.83,.71),(.64,.21,.12),'traditional','wrap'),
('14-kaos-santai',14,(.87,.85,.78),(.25,.41,.51),'casual','short'),
('15-oversized-distro',15,(.16,.17,.18),(.20,.22,.23),'oversized','short'),
('16-jubah-modern',16,(.18,.23,.27),(.09,.12,.15),'cape','long'),
('17-jubah-pahlawan',17,(.08,.24,.37),(.14,.38,.51),'hero','long'),
('18-kaos-tato',18,(.16,.14,.12),(.49,.32,.21),'tattoo','short'),
('19-tato-full-print',19,(.65,.52,.35),(.20,.12,.09),'tattoo','short')]
# Separate modern shoes and accessories from older sheets (geometry rebuilt on V2 rig).
foot_specs=[
('20-modern-casual','casual',20,(.78,.82,.82),(.22,.55,.58)),('21-chunky-streetwear','chunky',21,(.19,.20,.17),(.75,.81,.36)),('22-outdoor-boots','combat',22,(.54,.37,.22),(.15,.13,.1)),('23-leather-boots','boot',23,(.50,.24,.12),(.24,.15,.09)),('24-high-top','high-top',24,(.12,.23,.42),(.9,.86,.76)),('sandal-selop','sandal','accessory-sheet-2',(.56,.36,.20),(.32,.20,.12))]
def existing(cat,name):return (MODELS/cat/(name+'.json')).is_file() and (MODELS/cat/(name+'.glb')).is_file()
batch=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'all'
if batch in ('hair','all'):
 for name,kind,idx in ns['hair']:
  if existing('hair',name):continue
  r,parts,chains=ns['add_hair'](kind);save_asset('hair',name,[int(name[:2])],r,parts,{'secondary_chains':chains,'status':'V2 rig, runtime spring chains'})
if batch in ('outfits','refine','all'):
 for name,idx,c,a,kind,lower in modern:
  if batch=='refine' or not existing('outfits',name):clothing(name,[idx],c,a,kind,lower)
 for e in newrefs:
  reg=e['region'];role=e['role'];name=reg+'-'+role;c,a,mh,fh,lower=regiondata[reg]
  if batch!='refine' and existing('outfits',name):continue
  if role=='pria':
   c={'minangkabau':(.11,.10,.095),'jawa':(.14,.12,.10),'bugis-makassar':(.58,.12,.13),'bali':(.89,.86,.76),'maluku':(.88,.84,.73),'dayak':(.60,.42,.22)}.get(reg,c)
   if reg=='maluku':lower='long'
  else:
   c={'lampung':(.73,.46,.18),'minangkabau':(.75,.49,.18),'bali':(.82,.59,.23),'jawa':(.50,.29,.16),'bugis-makassar':(.78,.52,.23),'betawi':(.67,.22,.24),'maluku':(.33,.20,.15),'banjar':(.76,.50,.19),'palembang':(.80,.55,.20),'aceh':(.70,.48,.19)}.get(reg,c)
   a=(.88,.65,.25)
  clothing(name,[e['sheet']],c,a,'traditional',lower,role,reg)
if batch=='refine':
 for e in newrefs:
  reg=e['region'];role=e['role'];key=reg+'-'+role;r=load();parts=shoes(r,'sandal',(.21,.13,.08) if role=='pria' else (.40,.25,.13),(.14,.10,.07))
  save_asset('footwear',key+'-footwear',[e['sheet']],r,parts,{'role':role,'region':reg,'style':'selop','coverage':['foot'],'status':'V2 corrected footwear colors'})
if batch in ('accessories','all'):
 for name,kind,idx,c,a in foot_specs:
  if existing('footwear',name):continue
  r=load();parts=shoes(r,kind,c,a);save_asset('footwear',name,[idx],r,parts,{'coverage':['foot'],'role':'unisex'})
 for e in newrefs:
  # Individual slots are checkpointed; skip complete region on resume.
  reg=e['region'];role=e['role'];key=reg+'-'+role
  if all(existing(slot,key+'-'+slot) for slot in ['headwear','necklace','belt','bracelet','sash','footwear','earrings' if role=='wanita' else 'heritage-prop']):continue
  regional_accessories(e)
 # General props from established authoring code, re-bound against V2.
 start=ward.index('for name,idx,kind in')
 end=ward.index("(ROOT/'qa/wardrobe-catalog.json')")
 exec(ward[start:end],ns)
print('CATALOG MODULES FINISHED',flush=True)
