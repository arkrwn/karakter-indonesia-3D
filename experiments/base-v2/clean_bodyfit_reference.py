"""Clean the reference-fit visual-hull mesh and reconstruct reference-traced face lines.
This is a still-pose sculpt candidate, not a final rigged replacement.
"""
from pathlib import Path
import numpy as np,trimesh
from PIL import Image
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from scipy.interpolate import UnivariateSpline
from trimesh.smoothing import filter_taubin
import json
root=Path(__file__).parent
base=trimesh.load(root/'sawo-matang-bodyfit-hull.glb',force='mesh',process=False)
pieces=base.split(only_watertight=False,repair=False);body=max(pieces,key=lambda m:len(m.vertices))
# Keep the connected outer body and preserve volume while smoothing small voxel ridges.
filter_taubin(body,lamb=.45,nu=.47,iterations=14)
body.fix_normals()
v=body.vertices
def linear(srgb):
 a=np.array(srgb,dtype=float)/255
 return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
skin=linear([174,106,71]);shorts=linear([209,196,174]);ink=linear([67,38,27])
colors=np.tile(skin,(len(v),1)); # reference underwear, not a new modular clothing asset
# waist line and hem are visible from the front and side source sheets.
cloth=(v[:,1]>.266)&(v[:,1]<.528)&(np.abs(v[:,0])<.287)
colors[cloth]=shorts
body.visual=trimesh.visual.ColorVisuals(mesh=body,vertex_colors=np.c_[np.clip(colors*255,0,255).astype(np.uint8),np.full(len(v),255,dtype=np.uint8)])
body.metadata['name']='Body_Sculpt_ReferenceFit'
# Source mask is already aligned to the exact pixel-to-world scale used by the hull.
im=np.asarray(Image.open(root/'views/front.png').convert('RGBA'))
front=np.where((v[:,2]>0)&(v[:,1]>1.02))[0]
tree=cKDTree(v[front,:2]);scale=1.6/484
def trace(box):
 x,y,X,Y=box;a=im[y:Y,x:X];m=(a[:,:,0]<115)&(a[:,:,1]<85)&(a[:,:,2]<65)&(a[:,:,3]>0)
 lab,num=ndi.label(m);cnt=np.bincount(lab.ravel());cnt[0]=0;k=cnt.argmax();yy,xx=np.where(lab==k);xx=xx+x;yy=yy+y
 coords=[]
 for j in np.unique(xx): coords.append((j,float(np.median(yy[xx==j]))))
 coords=np.array(coords);spl=UnivariateSpline(coords[:,0],coords[:,1],s=len(coords)*.5,k=min(3,len(coords)-1))
 sx=np.linspace(coords[0,0],coords[-1,0],28);sr=spl(sx)
 # Estimate stroke half-thickness from the foreground area.
 radius=np.clip((len(xx)/max(1,np.ptp(xx)))*.5*scale,.0038,.010)
 points=[]
 for xp,rp in zip(sx,sr):
  xxw=(xp-320)*scale;yw=(568-rp)*scale
  ids=tree.query_ball_point([xxw,yw],.009)
  if not ids: _,idx=tree.query([xxw,yw]);ids=[idx]
  z=float(np.max(v[front[ids],2]))
  points.append([xxw,yw,z+radius*.33])
 return np.array(points),radius
def curve_mesh(points,radius):
 vv=[];ff=[];n=len(points);sides=10
 for i,p in enumerate(points):
  tangent=points[min(n-1,i+1)]-points[max(0,i-1)];tangent/=np.linalg.norm(tangent)
  e1=np.cross(tangent,[0,0,1]);e1/=max(np.linalg.norm(e1),1e-8);e2=np.cross(tangent,e1)
  taper=.58+.42*np.sin(np.pi*i/(n-1))**.33
  for j in range(sides):
   a=2*np.pi*j/sides;vv.append(p+(e1*np.cos(a)+e2*np.sin(a))*radius*taper)
 for i in range(n-1):
  for j in range(sides):
   a=i*sides+j;b=i*sides+(j+1)%sides;c=b+sides;d=a+sides
   ff.extend([[a,b,d],[b,c,d]])
 # cap both ends using explicit centers
 vv.extend([points[0],points[-1]])
 for j in range(sides):
  ff.extend([[n*sides,(j+1)%sides,j],[n*sides+1,(n-1)*sides+j,(n-1)*sides+(j+1)%sides]])
 m=trimesh.Trimesh(vertices=np.array(vv),faces=np.array(ff),process=False);m.fix_normals()
 m.visual.vertex_colors=np.tile(np.r_[np.rint(ink*255).astype(np.uint8),255],(len(m.vertices),1))
 return m
scene=trimesh.Scene()
scene.add_geometry(body,node_name='Body_Sculpt_ReferenceFit',geom_name='Body_Sculpt_ReferenceFit')
for name,box in [('Brow_L',(250,150,300,181)),('Brow_R',(340,150,390,181)),('Eye_L',(253,185,302,211)),('Eye_R',(340,185,390,211)),('Mouth_Neutral',(285,232,355,255))]:
 points,radius=trace(box);m=curve_mesh(points,radius);scene.add_geometry(m,node_name=name,geom_name=name)
out=root/'sawo-matang-bodyfit-reference.glb';scene.export(out,include_normals=True)
qa={'body_components':1,'discarded_components':len(pieces)-1,'body_watertight':bool(body.is_watertight),'body_winding_consistent':bool(body.is_winding_consistent),'body_vertices':len(body.vertices),'body_triangles':len(body.faces),'facial_parts':5,'status':'clean reference-fit sculpt candidate; face neutral curves separate; retopology, shape keys and rigging pending'}
(root/'bodyfit-reference-topology.json').write_text(json.dumps(qa,indent=2));print(qa)
