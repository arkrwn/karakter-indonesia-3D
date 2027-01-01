import bpy,json,pathlib,math
from mathutils import Vector
root=pathlib.Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/'characters/base/03-sawo-matang.blend'))
sc=bpy.context.scene;cam=sc.camera;rig=bpy.data.objects['IndoChar_Rig'];sc.render.resolution_x=384;sc.render.resolution_y=384;sc.cycles.samples=16;sc.cycles.use_denoising=True
source=json.loads((root/'rigs/expressions.json').read_text());face=root/'previews/expressions';face.mkdir(exist_ok=True)
motion=root/'previews/motions';motion.mkdir(exist_ok=True)
def expression(n):
 p=source[n]
 for o in sc.objects:
  if o.type!='MESH' or not o.data.shape_keys or o.name.startswith(('Mouth_Interior','Mouth_Teeth','Mouth_Tongue','Eye_Pupil')):continue
  group='Mouth' if o.name.startswith('Mouth') else 'Eye' if o.name.startswith('Eye') else 'Brow' if o.name.startswith('Brow') else 'Cheek' if o.name.startswith('Cheek') else ''
  for k in list(o.data.shape_keys.key_blocks)[1:]:k.value=p.get(group,{}).get(k.name,0)
 bpy.context.view_layer.update()
def render(path,target,pos,scale):
 cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;sc.render.filepath=str(path);bpy.ops.render.render(write_still=True)
rig.animation_data.action=None
for name in source:
 expression(name);render(face/(name+'.png'),(0,0,1.265),(0,-4,1.265),.93)
expression('neutral')
frames={'Walk':9,'Run':7,'Run_In_Place':7,'Sneak':13,'Jump_Normal':19,'Jump_Happy':19,'Sit':30,'Lie_Down':40,'Wave_Right':20,'Dance':12,'Idle':16}
results=[]
for name,f in frames.items():
 a=bpy.data.actions[name];rig.animation_data.action=a
 if len(a.slots):rig.animation_data.action_slot=a.slots[0]
 sc.frame_set(f);bpy.context.view_layer.update()
 dep=bpy.context.evaluated_depsgraph_get();body=bpy.data.objects['Body'].evaluated_get(dep);me=body.to_mesh();zs=[(body.matrix_world@v.co).z for v in me.vertices];allfinite=all(math.isfinite(z) for z in zs);body.to_mesh_clear()
 results.append({'action':name,'sample_frame':f,'minimum_body_z':min(zs),'maximum_body_z':max(zs),'finite':allfinite})
 render(motion/(name+'.png'),(0,0,.8),(2.4,-5.1,2.0),2.2)
(root/'qa/pose-samples.json').write_text(json.dumps(results,indent=2))
print('POSE SAMPLES',results)
