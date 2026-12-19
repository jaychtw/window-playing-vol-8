"""Render reproducible preview stills from the marked timeline."""
import bpy
from pathlib import Path
from mathutils import Vector, Quaternion
out=Path(__file__).resolve().parents[1]/'previews'
out.mkdir(exist_ok=True)
sc=bpy.context.scene
rig=next(o for o in sc.objects if o.type=='ARMATURE')
assert len(rig.pose.bones)==48 and len(sc.timeline_markers)==7
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=94
sc.render.resolution_percentage=100;sc.cycles.samples=16
for name,frame,camera,at,lens,w,h in [
 ('standing',1,(8.4,-11,4.15),(0,0,2.11),98,1050,1160),
 ('flight',100,(10,-7,3.18),(0,0,2.24),81,1250,785),
 ('hatch',638,(5,-10,3.1),(0,0,2.52),134,880,810),
 ('head',1,(2.85,-3.79,4.56),(0,-.37,3.915),162,1050,990),
 ('front',1,(0,-5.3,4.33),(0,-.37,3.86),181,930,970),
 ('crown',1,(0,-.37,9.2),(0,-.37,3.9),184,910,960),
 ('profile',1,(5,-.36,4.06),(0,-.36,3.86),175,1010,980),
]:
 sc.frame_set(frame)
 if frame==100:assert rig.pose.bones['Head'].head.y < -1
 if frame==638:assert rig.pose.bones['Shutter.L'].location.x>.14
 # Fit the close-ups to the supplied photographs, without altering the saved action.
 if name in ("head","front","crown","profile"):
  if rig.animation_data:rig.animation_data_clear()
  rig.pose.bones['Jaw'].rotation_quaternion=Quaternion((1,0,0),{'head':.14,'front':.25,'crown':0,'profile':.51}[name])
  bpy.context.view_layer.update()
 sc.render.resolution_x=w;sc.render.resolution_y=h
 cam=sc.camera;cam.data.lens=lens;cam.location=camera;cam.rotation_euler=(0,0,0) if name=='crown' else (Vector(at)-cam.location).to_track_quat('-Z','Y').to_euler()
 sc.render.filepath=str(out/(name+'.jpg'));bpy.ops.render.render(write_still=True)
