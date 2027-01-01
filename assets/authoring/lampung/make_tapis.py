from PIL import Image, ImageDraw
from pathlib import Path
p=Path(__file__).parent
N=1024;im=Image.new("RGB",(N,N),"#582832");d=ImageDraw.Draw(im);gold='#d7a946';dark='#a36f28';light='#f0cf73'
# Woven repeating rhombi, dotted edges, vessel motif; styled from provided Lampung sheet.
def diamond(x,y,r,w=4):d.line([(x,y-r),(x+r,y),(x,y+r),(x-r,y),(x,y-r)],fill=gold,width=w)
for x in range(-64,N+128,128):
 for y in range(110,940,125):
  cx=x+((y//125)%2)*64;diamond(cx,y,59,5);diamond(cx,y,47,2);diamond(cx,y,18,4)
  for dx,dy in [(0,0),(0,-24),(0,24),(-24,0),(24,0)]:d.rectangle((cx+dx-2,y+dy-2,cx+dx+2,y+dy+2),fill=light)
for ya,yb in [(0,90),(930,1024)]:
 d.rectangle((0,ya,N,yb),fill='#381e2b')
 d.line((0,ya+7,N,ya+7),fill=gold,width=5);d.line((0,yb-8,N,yb-8),fill=gold,width=5)
 for x in range(0,N+32,32):diamond(x,(ya+yb)//2,13,3)
im.save(p/'tapis-repeat.png')
im=Image.new('RGB',(384,768),'#381e2b');d=ImageDraw.Draw(im)
for x in [12,25,359,372]:d.line((x,0,x,768),fill=gold,width=4)
for y in [24,40,720,740]:d.line((0,y,384,y),fill=gold,width=5)
for y in [110,180,250,600,664]:
 d.line([(50,y),(192,y-30),(334,y),(192,y+30),(50,y)],fill=gold,width=5)
 d.line([(78,y),(192,y-22),(306,y),(192,y+22),(78,y)],fill=light,width=3)
# stylized kapal / tree motif in the supplied reference.
d.line([(48,468),(93,495),(286,495),(337,465)],fill=gold,width=13)
d.line((75,479,309,479),fill=gold,width=7)
for x,h in [(105,94),(145,122),(192,160),(239,122),(279,94)]:
 d.line((x,478,x,478-h),fill=gold,width=6);d.line((x-15,478-h+28,x,478-h,x+15,478-h+28),fill=gold,width=5)
for x in range(48,340,28):d.line((x,520,x+12,554),fill=gold,width=4)
for x in range(36,354,16):d.line((x,746,x,765),fill=gold,width=5)
im.save(p/'tapis-panel.png')
