"""Mirror studio/skin-fit.mjs exactly; canonical glTF Y-up bind coordinates."""
import math
def clamp(x,a=0,b=1):return max(a,min(b,x))
def smooth(a,b,x):
 t=clamp((x-a)/(b-a));return t*t*(3-2*t)
def lerp(a,b,t):return a+(b-a)*t
def fit_skin_point(x,y,z,coverage):
 c=set(coverage or [])
 if not c or y>=.965:return (x,y,z)
 ax=abs(x);s=-1 if x<0 else 1
 arm=smooth(.215,.315,ax)*smooth(.30,.46,y)*(1-smooth(.925,.965,y))
 t=(ax-.19)*.782+.873*.622-y*.622
 end=.325 if 'forearm' in c else .148 if 'upperarm' in c else -1
 amount=0 if end<0 else arm*(1-smooth(end-.035,end+.032,t))
 a=clamp(t,0,.47);cx=s*(.19+.782*a);cy=.873-.622*a;cz=.018*clamp(a/.33);ar=.58*amount
 ax2,ay2,az2=lerp(x,cx,ar),lerp(y,cy,ar),lerp(z,cz,ar)
 tx,ty,tz=x,y,z
 if 'torso' in c:
  f=.47*(1-arm)*smooth(.40,.57,y)*(1-smooth(.885,.948,y));tx*=1-f;tz*=1-f
 if 'hips' in c:
  f=.42*(1-arm)*smooth(.30,.46,y)*(1-smooth(.51,.58,y));tx*=1-f;tz*=1-f
 leg=(1-arm)*(1-smooth(.43,.50,y));end=.12 if 'shin' in c else .33 if 'thigh' in c else -1
 if end>=0:
  f=.45*leg*smooth(end-.03,end+.045,y);tx=lerp(tx,s*.145,f);tz*=1-f
 if 'foot' in c:
  f=.55*(1-arm)*(1-smooth(.07,.135,y));tx=lerp(tx,s*.145,f);tz=lerp(tz,.02,f);ty=lerp(ty,.055,f)
 return (tx+ax2-x,ty+ay2-y,tz+az2-z)
