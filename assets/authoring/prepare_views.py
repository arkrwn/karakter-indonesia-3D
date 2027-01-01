"""Extract eight aligned source views from the approved sawo-matang sheet, without AI matting."""
from pathlib import Path
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
import numpy as np, json
root=Path(__file__).resolve().parents[2]
out=Path(__file__).parent/'views';out.mkdir(exist_ok=True)
src=root/'references/sheets/RUID0f33603944914908a2143f06d0791566.jpg'
a=np.array(Image.open(src).convert('RGB'))
# The sheet's canonical views share a horizontal ground guide and scale.
# Centers are the head/torso axes, not each silhouette bounding-box midpoint.
views=[('front',0,267,65,461),('right-front',-45,636,471,809),('right',-90,927,825,1022),('right-back',-135,1211,1050,1357),('back',180,1566,1370,1758),('left-back',135,1916,1768,2070),('left',90,2197,2097,2300),('left-front',45,2486,2310,2656)]
N=640; top=136; bottom=661
meta=[]
def segment(rgb):
    x=rgb.astype(np.int16)
    # Neutral gray sheet, rules and text are excluded by chroma; beige shorts remain.
    seed=((x.max(2)-x.min(2))>17)&(x.min(2)<220)&(x[:,:,0]-x[:,:,2]>10)
    labels,n=ndi.label(seed)
    counts=np.bincount(labels.ravel());counts[0]=0
    m=labels==np.argmax(counts)
    m=ndi.binary_fill_holes(ndi.binary_closing(m,iterations=2))
    # identify disconnected tiny details only if adjacent to the main silhouette
    return ndi.binary_fill_holes(ndi.binary_dilation(m,iterations=1))
for name,angle,cx,l,r in views:
    crop=a[top:bottom,l:r,:];m=segment(crop)
    canvas=np.zeros((N,N,4),dtype=np.uint8)
    # Same width, same height, same baseline; centered on chosen body axis.
    yoff=(N-(bottom-top))//2;xoff=N//2-(cx-l)
    canvas[yoff:yoff+crop.shape[0],xoff:xoff+crop.shape[1],:3]=crop
    canvas[yoff:yoff+crop.shape[0],xoff:xoff+crop.shape[1],3]=m*255
    canvas[canvas[:,:,3]==0,:3]=0
    Image.fromarray(canvas,'RGBA').save(out/f'{name}.png')
    ys,xs=np.where(canvas[:,:,3]>0)
    meta.append({'name':name,'azimuth_deg':angle,'center_x':N//2,'source_bbox':[l,top,r,bottom],'mask_bbox':[int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)],'height_px':int(ys.max()-ys.min()+1)})
(out/'views.json').write_text(json.dumps({'source':str(src.relative_to(root)),'size':N,'views':meta},indent=2))
sheet=Image.new('RGB',(4*320,2*340),'#eeeeee');d=ImageDraw.Draw(sheet)
for i,v in enumerate(meta):
    im=Image.open(out/(v['name']+'.png')).resize((320,320))
    p=(i%4*320,i//4*340);sheet.paste(im,p,im);d.text((p[0]+8,p[1]+320),v['name'],fill='black')
sheet.save(out/'aligned-contact.jpg',quality=95)
print(json.dumps(meta,indent=2))
