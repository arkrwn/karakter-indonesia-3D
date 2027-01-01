# Region-specific sculpted footwear; open sandals retain underlying foot skin.
import pathlib,sys
from math import sin,cos,pi
src=pathlib.Path(__file__).with_name('build_modules.py')
exec(src.read_text().split("batch=sys.argv")[0])
styles={
 'lampung':('selop tapis',(.30,.15,.09),(.87,.59,.22),'closed'),
 'minangkabau':('selop songket',(.25,.11,.09),(.77,.46,.15),'closed'),
 'bali':('selop prada',(.27,.15,.075),(.95,.71,.31),'closed'),
 'jawa':('selop batik',(.20,.10,.055),(.68,.40,.16),'closed'),
 'bugis-makassar':('selop lipa',(.32,.10,.13),(.84,.58,.19),'closed'),
 'dayak':('sandal anyam manik',(.48,.28,.12),(.71,.21,.12),'woven'),
 'papua':('sandal serat',(.62,.46,.22),(.33,.20,.11),'woven'),
 'maluku':('selop cele',(.17,.10,.07),(.69,.20,.15),'closed'),
 'ntt':('sandal tenun ikat',(.21,.12,.09),(.64,.26,.15),'cross'),
 'aceh':('selop songket aceh',(.33,.16,.09),(.88,.64,.27),'closed'),
 'banjar':('selop sasirangan',(.31,.19,.09),(.68,.47,.19),'closed'),
 'palembang':('selop songket palembang',(.32,.11,.07),(.92,.64,.21),'closed'),
 'betawi':('selop betawi',(.12,.095,.065),(.69,.28,.20),'closed')}
for entry in newrefs:
 reg=entry['region'];role=entry['role'];name=reg+'-'+role+'-footwear';style,c,a,kind=styles[reg];r=load()
 if role=='wanita':c=tuple(min(1,v*1.25) for v in c)
 main=mat(style+'_upper',c,.72);trim=mat(style+'_ornament',a,.58);sole=mat('Leather_Sole',(.13,.08,.045),.75);parts=[]
 for side,s in [('L',1),('R',-1)]:
  x=s*.145;b='foot.'+side
  parts.append(disk('Sole_'+side,(x,-.023,.013),(.12,.164,.013),sole,r,b))
  if kind=='closed':
   # Fitted toe cap, heel opening; skin hidden because the selop is a closed preview variant.
   parts.append(disk('Selop_Upper_'+side,(x,-.043,.067),(.116,.152,.067),main,r,b))
   for line in range(3 if role=='wanita' else 2):
    y=-.09+line*.038
    parts.append(capsule('Woven_Embroidery_'+side,[(x-.09,y,.107),(x,y-.012,.135),(x+.09,y,.107)],[.0045]*3,trim,r,b))
   if role=='wanita':parts.append(disk('Selop_Floral_'+side,(x,-.105,.113),(.030,.020,.011),trim,r,b))
  elif kind=='cross':
   # Open sandal; two diagonal bands over the visible approved base foot.
   for ss in [-1,1]:
    parts.append(capsule('Ikat_Cross_Strap_'+side,[(x+ss*.100,-.115,.052),(x+ss*.055,-.075,.104),(x-ss*.016,-.034,.146),(x-ss*.088,.024,.073)],[.018,.020,.020,.016],main,r,b,.6))
    parts.append(capsule('Ikat_Trim_'+side,[(x+ss*.10,-.116,.064),(x+ss*.055,-.075,.116),(x-ss*.016,-.034,.158),(x-ss*.088,.024,.085)],[.006]*4,trim,r,b))
  else:
   for j in range(3):
    y=-.085+j*.055
    parts.append(capsule('Woven_Strand_'+side,[(x-.105,y,.055),(x-.05,y,.112),(x,y,.137),(x+.05,y,.112),(x+.105,y,.055)],[.014,.018,.019,.018,.014],main,r,b,.65))
    for k in [-1,0,1]:parts.append(disk('Woven_Bead_'+side,(x+.044*k,y,.138 if k==0 else .119),(.009,.008,.008),trim,r,b))
 save_asset('footwear',name,[entry['sheet']],r,parts,{'role':role,'region':reg,'style':style,'coverage':['foot'] if kind=='closed' else [],'status':'Region-specific footwear interpretation; independent interchangeable slot'})
 f=DEST/'assets/fbx/footwear'/(name+'.fbx')
 active(r)
 for o in parts:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(f),use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,use_armature_deform_only=True,bake_anim=False)
print('REGIONAL FOOTWEAR REFINED')
