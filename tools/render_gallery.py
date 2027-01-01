"""Generate README galleries from actual QA screenshots; no synthesized images."""
from PIL import Image,ImageDraw,ImageFont,ImageOps
from pathlib import Path
import shutil,sys
root=Path(__file__).resolve().parents[1];q=Path(sys.argv[1]) if len(sys.argv)>1 else root/'tests/results';out=root/'docs/images';out.mkdir(exist_ok=True)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',20)
regions=['lampung','minangkabau','bali','jawa','bugis-makassar','dayak','papua','maluku','ntt','aceh','banjar','palembang','betawi']
def grid(items,name,rect,cols,tw,th):
 rows=(len(items)+cols-1)//cols;im=Image.new('RGB',(cols*tw,rows*(th+44)), '#f4f3ef');d=ImageDraw.Draw(im)
 for i,(f,label) in enumerate(items):
  src=Image.open(q/f).convert('RGB').crop(rect);src=ImageOps.contain(src,(tw-14,th-8));x=(i%cols)*tw;y=(i//cols)*(th+44)
  if i//cols==rows-1 and len(items)%cols:x+=(cols-len(items)%cols)*tw//2
  im.paste(src,(x+(tw-src.width)//2,y+4));d.text((x+tw/2,y+th+8),label,font=font,fill='#183930',anchor='mt')
 im.save(out/name,optimize=True,quality=92)
for role in ['pria','wanita']:
 grid([(f'release-{r}-{role}.png',r.replace('-',' / ').title()+' · '+role.title()) for r in regions],f'gallery-{role}.jpg',(467,220,974,710),4,360,372)
grid([(f'release-face-{e}.png',e.title()) for e in ['neutral','smile','laugh','happy','angry','sad','cry','fear','surprise','confused','thinking','sleepy','suspicious','proud','shy','wink']], 'expressions.jpg',(485,400,957,737),4,330,245)
grid([(f'release-{e}.png',e.title()) for e in ['modern','formal','hero']], 'modern-hero.jpg',(467,220,974,710),3,380,380)
# 37 outfit audits from below: crop the model, not the interface.
import json
fit=json.loads((q/'fitting-browser.json').read_text())
grid([(f'fit-{x}-rest.png',x.replace('-',' ').title()) for x in fit['outfits']], 'fitting-rest.jpg',(435,166,1010,748),5,300,310)
grid([(f'fit-{x}-run.png',x.replace('-',' ').title()) for x in fit['outfits']], 'fitting-motion.jpg',(435,166,1010,748),5,300,310)
for f,n in [('release-lampung-ntt-mix.png','studio-mix.png'),('release-studio-mobile.png','studio-mobile.png'),('release-siger-rear.png','siger-rear.png'),('release-cross-region-jump.png','motion-mix.png'),('release-clothing-mix.png','clothing-mix.png'),('fit-lampung-underarm.png','fit-underarm.png')]:
 shutil.copy2(q/f,out/n)
print('UPDATED',len(list(out.iterdir())),'documentation images from verified renders')
