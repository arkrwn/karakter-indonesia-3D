import bpy,pathlib,sys
root=pathlib.Path(__file__).resolve().parents[1]
group=sys.argv[-1] if '--' in sys.argv else 'hair'
for p in sorted((root/'assets'/group).glob('*.blend')):
 bpy.ops.wm.open_mainfile(filepath=str(p));sc=bpy.context.scene;sc.render.resolution_x=360;sc.render.resolution_y=360;sc.cycles.samples=12;sc.cycles.use_denoising=True
 out=root/'previews'/group;out.mkdir(parents=True,exist_ok=True);sc.render.filepath=str(out/(p.stem+'.png'));bpy.ops.render.render(write_still=True)
