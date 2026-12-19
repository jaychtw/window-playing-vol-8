"""Transfer the six browser pose sequences to Blender. Run on the freshly built rig."""
import bpy,json,sys
from mathutils import Quaternion,Vector
from pathlib import Path
scene=bpy.context.scene
rig,=[o for o in scene.objects if o.type=='ARMATURE']
keys=json.loads(Path(sys.argv[sys.argv.index('--')+1]).read_text())['timeline']
scene.render.fps=30
t=0
for key in keys:
 t+=key['dt']
 frame=1+round(30*t)
 if key['label']:scene.timeline_markers.new(key['label'],frame=frame)
 for name,values in key['bones'].items():
  x,y,z,qx,qy,qz,qw=values
  b=rig.pose.bones[name]
  b.rotation_mode='QUATERNION'
  b.rotation_quaternion=Quaternion((qw,qx,qy,qz))
  b.keyframe_insert(data_path='rotation_quaternion',group=name,frame=frame)
  if name=='Pelvis' or name.startswith('Shutter'):
   b.location=Vector((x,y+key['base'] if name=='Pelvis' else y,z))
   b.keyframe_insert(data_path='location',group=name,frame=frame)
action=rig.animation_data.action
action.name='Window Playing VIII | 06 mechanical sequences'
for layer in action.layers:
 for strip in layer.strips:
  for bag in strip.channelbags:
   for curve in bag.fcurves:
    for k in curve.keyframe_points:
     k.interpolation='BEZIER'
     k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
scene.frame_end=frame
scene.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
print('Motion sequence',scene.frame_end,'frames',[(m.name,m.frame) for m in scene.timeline_markers])
