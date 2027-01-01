"""Deterministic 8-view visual-hull GLB baseline. No Blender, AI model or cloud needed.
Only a geometry/appearance comparison candidate, NOT a rig-ready production asset.
"""
from pathlib import Path
import numpy as np, json, struct
from scipy import ndimage as ndi
from skimage.measure import marching_cubes
from PIL import Image,ImageDraw
root=Path(__file__).parent
views=json.loads((root/'views/views.json').read_text())['views']
images=[np.array(Image.open(root/'views'/(v['name']+'.png'))) for v in views]
masks=[im[:,:,3]>127 for im in images]
step=2
xs=np.arange(-206,207,step,dtype=np.float32)
ys=np.arange(-115,116,step,dtype=np.float32)
rows=np.arange(75,578,step,dtype=np.float32)
Y,X=np.meshgrid(ys,xs,indexing='ij')
angles=np.deg2rad([v['azimuth_deg'] for v in views])
fields=[]
for a,m in zip(angles,masks):
    sdf=ndi.distance_transform_edt(m)-ndi.distance_transform_edt(~m)
    u=np.clip(np.rint(320+X*np.cos(a)+Y*np.sin(a)).astype(int),0,639)
    f=sdf[rows.astype(int)[:,None,None],u[None,:,:]].astype(np.float32)
    fields.append(f)
stack=np.stack(fields)
# Mildly relax silhouettes to account for the separate synthetic views' slight inconsistency.
allmin=np.min(stack,axis=0); second=np.partition(stack,1,axis=0)[1]
field=np.minimum(allmin+5.0,second+2.0)
del stack,fields,allmin,second
# Head cross sections are constrained by front/back and profile masks rather than
# their visual-hull intersection. Exclude the ears from the skull radius, model
# them as separate anatomical lobes and fuse smoothly. This avoids horizontal
# ridges caused by ears being mistaken for skull width in all projections.
from scipy.interpolate import PchipInterpolator
r=rows[:,None,None]
xr=X[None,:,:];yr=Y[None,:,:]
knots=[84,90,100,110,130,150,170,180,190,200,210,220,230,238,248,258,268,278,285,292]
rx=np.array([1,31,54,66,81,88,90,90,90,88,86,83,80,80,78,73,63,44,32,27],np.float32)
depth=np.array([1,30,53,66,81,89,92,93,92,91,89,88,86,83,78,70,60,49,35,33],np.float32)
# Head/face reference profile is slightly posterior of the centered body axis,
# and the chin sweeps forward; fit the profile instead of using a perfect sphere.
cy=np.array([5,5,6,7,7,7,7,7,7,6,5,2,-1,-3,-6,-9,-14,-16,-10,-3],np.float32)
rs=np.clip(r,84,292)
rxr=PchipInterpolator(knots,rx)(rs)
dyr=PchipInterpolator(knots,depth)(rs)
ycr=PchipInterpolator(knots,cy)(rs)
head=(1-np.sqrt((xr/np.maximum(rxr,1))**2+((yr-ycr)/np.maximum(dyr,1))**2))*np.minimum(rxr,dyr)
head=np.minimum(head, np.minimum(r-84,292-r))
def ell(x,y,z,a,b,c):
 return (1-np.sqrt(((xr-x)/a)**2+((yr-y)/b)**2+((r-z)/c)**2))*min(a,b,c)
def smax(a,b,k):
 h=np.maximum(k-np.abs(a-b),0)/k
 return np.maximum(a,b)+h*h*k*.25
for sign in [-1,1]:
 ear=ell(sign*91,10,207,21,17,26)
 # Bowl inset, shallow and fused at root.
 inset=ell(sign*104,4,206,10,10,15)
 ear=np.minimum(ear,-inset)
 head=smax(head,ear,7)
nose=ell(0,-83,216,13,15,11)
head=smax(head,nose,8)
# blend progressively back into the source-fit neck and torso
w=np.clip((292-r)/15,0,1)
# Measured body sections. The sheet has three distinct front silhouette intervals
# below the shoulders; fitting them separately avoids false bridges at waist/hands.
def section(rows_i,cx_i,cy_i,rx_i,ry_i):
 R=np.clip(r,rows_i[0],rows_i[-1]);f=lambda a:PchipInterpolator(rows_i,a)(R)
 cx=f(cx_i);cy=f(cy_i);rx=np.maximum(f(rx_i),1);ry=np.maximum(f(ry_i),1)
 d=(1-np.sqrt(((xr-cx)/rx)**2+((yr-cy)/ry)**2))*np.minimum(rx,ry)
 return np.minimum(d,np.minimum(r-rows_i[0],rows_i[-1]-r))
bodyrows=[278,285,290,300,310,320,330,340,350,360,370,380,390,400,410,420,430,440,450,460,467,473]
bx=[27,34,44,58,65,69,71,72,73,73,75,76,77,78,80,80,80,80,79,77,65,8]
by=[26,30,34,39,44,48,50,52,54,55,57,59,61,63,63,63,62,58,52,46,36,8]
torso=section(bodyrows,[0]*len(bodyrows),[1]*len(bodyrows),bx,by)
prior=torso
ar=[289,295,300,310,320,330,340,350,360,370,380,390,400,410,420,428,432]
ac=[46,54,60,70,82,94,104,114,115,131,144,153,158,158,158,159,159]
ax=[6,18,23,27,28,30,31,32,35,37,37,34,30,27,20,8,1]
ay=[6,20,25,29,30,30,30,29,28,28,29,30,30,28,20,8,1]
lr=[430,440,450,460,470,480,490,500,510,520,530,540,550,560,566,568]
lc=[35,38,40,40,41,40,41,41,41,41,42,45,47,49,48,48]
lx=[18,35,38,38,36,34,32,31,30,29,29,31,33,27,13,1]
ly=[20,43,45,43,40,37,34,33,33,33,37,44,46,39,17,1]
lcy=[0,0,1,2,4,4,6,7,7,7,2,-5,-7,-6,-7,-7]
for sign in [-1,1]:
 arm=section(ar,[sign*x for x in ac],[7]*len(ar),ax,ay)
 leg=section(lr,[sign*x for x in lc],lcy,lx,ly)
 prior=smax(prior,arm,8)
 prior=smax(prior,leg,7)
prior=smax(prior,head,8)
# Preserve some diagonal-view constraints while favoring a smooth anatomically
# separated body. Ignore extreme negative values of either field during blending.
field=.84*np.clip(prior,-30,30)+.16*np.clip(field,-30,30)
field=ndi.gaussian_filter(field,2.25)
field[0]=field[-1]=-5;field[:,0]=field[:,-1]=-5;field[:,:,0]=field[:,:,-1]=-5
verts,faces,_,_=marching_cubes(field,0,spacing=(step,step,step),allow_degenerate=False)
vr=verts[:,0]+rows[0];vy=verts[:,1]+ys[0];vx=verts[:,2]+xs[0]
# Standard glTF coordinates: Y up, Z forward, source height normalized to 1.6 meters.
scale=1.6/484
p=np.c_[vx,(568-vr),-vy].astype(np.float32)*scale
faces=faces.astype(np.uint32)
# Ensure globally outward triangle winding, then compute smooth vertex normals.
vol=np.sum(np.einsum('ij,ij->i',p[faces[:,0]],np.cross(p[faces[:,1]],p[faces[:,2]])))/6
if vol<0: faces=faces[:,::-1].copy()
t=np.cross(p[faces[:,1]]-p[faces[:,0]],p[faces[:,2]]-p[faces[:,0]])
n=np.zeros_like(p)
for i in range(3):np.add.at(n,faces[:,i],t)
n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-8)
# Project user-provided colors from visible views, weighted by outward normal.
acc=np.zeros_like(p);ws=np.zeros(len(p),dtype=np.float32)
for a,im in zip(angles,images):
    u=np.clip(np.rint(320+vx*np.cos(a)+vy*np.sin(a)).astype(int),0,639)
    v=np.clip(np.rint(vr).astype(int),0,639)
    mask=im[:,:,3]>127
    safe=ndi.binary_erosion(mask,iterations=3)
    dist,nearest=ndi.distance_transform_edt(~safe,return_indices=True)
    sample_y=nearest[0,v,u];sample_x=nearest[1,v,u]
    c=im[sample_y,sample_x,:3].astype(np.float32)/255
    c=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
    ndot=n@np.array([np.sin(a),0,np.cos(a)],dtype=np.float32)
    # Camera has world x=sin(angle), and glTF Z=cos(angle).
    w=np.maximum(ndot,0)**4*np.exp(-dist[v,u]/10)
    # top/bottom have no suitable eye-level lighting; blend side samples lightly
    w+=.002*np.exp(-dist[v,u]/10)
    acc+=c*w[:,None];ws+=w
colors=acc/np.maximum(ws[:,None],1e-8)
fallback=np.array([.36,.17,.085],dtype=np.float32);colors[ws<1e-5]=fallback
colors=np.clip(colors,0,1).astype(np.float32)
# GLB writer (positions,normals,vertex color,indices); no third-party output code.
bins=[];bviews=[];accessors=[]
def add(a,component,typ,target=None,minmax=False):
    a=np.ascontiguousarray(a);offset=sum(len(b) for b in bins);b=a.tobytes();bins.append(b+b'\0'*((-len(b))%4))
    bv={'buffer':0,'byteOffset':offset,'byteLength':len(b)}
    if target:bv['target']=target
    bviews.append(bv);ac={'bufferView':len(bviews)-1,'componentType':component,'count':len(a),'type':typ}
    if minmax:ac.update(min=a.min(0).astype(float).tolist(),max=a.max(0).astype(float).tolist())
    accessors.append(ac);return len(accessors)-1
pos=add(p,5126,'VEC3',34962,True);norm=add(n,5126,'VEC3',34962);color=add(colors,5126,'VEC3',34962);idx=add(faces.ravel(),5125,'SCALAR',34963)
binary=b''.join(bins)
doc={'asset':{'version':'2.0','generator':'3D Indo Char experimental silhouette baseline'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0,'name':'Base_Raw_VisualHull'}],'meshes':[{'primitives':[{'attributes':{'POSITION':pos,'NORMAL':norm,'COLOR_0':color},'indices':idx,'material':0}]}],'materials':[{'name':'Reference projected vertex color','pbrMetallicRoughness':{'baseColorFactor':[1,1,1,1],'metallicFactor':0,'roughnessFactor':.75}}],'accessors':accessors,'bufferViews':bviews,'buffers':[{'byteLength':len(binary)}]}
j=json.dumps(doc,separators=(',',':')).encode();j+=b' '*((-len(j))%4)
(root/'sawo-matang-bodyfit-hull.glb').write_bytes(struct.pack('<4sII',b'glTF',2,12+8+len(j)+8+len(binary))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(binary),b'BIN\0')+binary)
# Project volume into input-aligned silhouette planes; numerical baseline, not visual approval.
rz,ry,rx=np.where(field>0)
qx=xs[rx];qy=ys[ry];qrow=rows[rz].astype(int)
comparison=Image.new('RGB',(4*320,2*340),'#eee');draw=ImageDraw.Draw(comparison)
scores=[]
for i,(a,m,im,v) in enumerate(zip(angles,masks,images,views)):
    up=np.rint(320+qx*np.cos(a)+qy*np.sin(a)).astype(int)
    pred=np.zeros_like(m);pred[qrow,up]=True
    pred=ndi.binary_fill_holes(ndi.binary_closing(ndi.binary_dilation(pred,iterations=1),iterations=2))
    iou=np.sum(pred&m)/np.sum(pred|m)
    overlay=np.zeros((640,640,3),np.uint8)+235
    overlay[m&pred]=[129,183,146];overlay[m&~pred]=[222,97,80];overlay[pred&~m]=[68,117,211]
    comp=Image.fromarray(overlay).resize((320,320));pt=(i%4*320,i//4*340)
    comparison.paste(comp,pt);draw.text((pt[0]+8,pt[1]+320),f"{v['name']}  IoU {iou:.1%}",fill='black')
    scores.append({'view':v['name'],'silhouette_iou':float(iou)})
comparison.save(root/'bodyfit-overlays.jpg',quality=95)
report={'status':'experimental raw visual hull; not rigged, exact face/concavity not recoverable from silhouette','vertices':len(p),'triangles':len(faces),'scores':scores,'average_iou':float(np.mean([s['silhouette_iou'] for s in scores]))}
(root/'bodyfit-hull-qa.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
