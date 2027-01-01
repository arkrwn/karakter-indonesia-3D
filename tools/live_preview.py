import bpy,pathlib
root=pathlib.Path(__file__).resolve().parents[1]
last=None
def setup_view():
 for screen in bpy.data.screens:
  for a in screen.areas:
   if a.type=='VIEW_3D':
    s=a.spaces.active;s.shading.type='MATERIAL';s.overlay.show_overlays=False;s.region_3d.view_perspective='CAMERA'
def update():
 global last
 if bpy.context.scene and bpy.context.scene.get('Pause_Live_Preview',False):return 5
 files=[p for p in (root/'assets').glob('*/*.blend') if p.stat().st_size>0]
 if not files:return 5
 newest=max(files,key=lambda p:p.stat().st_mtime)
 stamp=(str(newest),newest.stat().st_mtime)
 if stamp!=last:
  try:
   bpy.ops.wm.open_mainfile(filepath=str(newest));last=stamp
   bpy.context.scene['Pause_Live_Preview']=False
   bpy.context.scene['Live_Preview_Asset']=newest.stem
   setup_view()
  except Exception as e:print('Live preview retry:',e)
 return 8
bpy.app.timers.register(update,first_interval=1,persistent=True)
setup_view()
