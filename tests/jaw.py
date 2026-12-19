"""Check tooth clearance in the forward jaws. The concealed pivot is a nested joint.
Run in a disposable background session on the exported .blend file.
"""
import bpy,math
from mathutils import Quaternion,Vector
from mathutils.bvhtree import BVHTree
sc=bpy.context.scene
rig=next(o for o in sc.objects if o.type=='ARMATURE')
def part(n):
 dg=bpy.context.evaluated_depsgraph_get();v=[];f=[]
 for o in sc.objects:
  if o.parent_bone!=n or o.type!='MESH':continue
  mesh=o.evaluated_get(dg).data
  mesh.calc_loop_triangles()
  f.extend([tuple(i+len(v) for i in t.vertices) for t in mesh.loop_triangles])
  v.extend([o.matrix_world@p.co for p in mesh.vertices])
 return BVHTree.FromPolygons(v,f,all_triangles=True),v,f
sc.frame_set(1)
rig.animation_data_clear()
head,vs,fs=part('Head')
for a in range(43):
 rig.pose.bones['Jaw'].rotation_quaternion=Quaternion((1,0,0),math.radians(a))
 bpy.context.view_layer.update()
 jaw,v,f=part('Jaw')
 points=[sum([v[i] for i in f[j]],Vector())/3 for _,j in head.overlap(jaw)]
 # Teeth start at depth 0.49. Ignore the hidden base behind the cheek plates.
 assert all(-p.y<.41 for p in points),(a,max(-p.y for p in points))
print('No intersections in forward jaws from 0 through 42 degrees, sampled every degree.')
