import bpy,sys,math,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
out,folder=sys.argv[sys.argv.index('--')+1:][:2]
f=Path(folder)/'GT_23617.blend'
bpy.ops.wm.open_mainfile(filepath=str(f.resolve()),load_ui=False)
print('offline',not bpy.app.online_access,'SHA256',hashlib.sha256(f.read_bytes()).hexdigest(),bpy.ops.file.report_missing_files(),list(bpy.utils.blend_paths()))
s=bpy.context.scene;O=s.objects
C=O['CTRL_23617']
moving=set(bpy.data.collections['11 Slide'].objects)
deps=bpy.context.evaluated_depsgraph_get()
cache={}
def collision(u):
 C['stroke_mm']=float(u);C.update_tag();bpy.context.view_layer.update()
 boxes=[]
 for o in O:
  if o.type!='MESH':continue
  e=o.evaluated_get(deps)
  if o in moving:cache.pop(o,None)
  v=[e.matrix_world@Vector(p) for p in e.bound_box]
  boxes.append(([min(a[i] for a in v) for i in range(3)],[max(a[i] for a in v) for i in range(3)],o))
 def tree(o):
  if o not in cache:
   e=o.evaluated_get(deps);m=e.data
   cache[o]=BVHTree.FromPolygons([e.matrix_world@v.co for v in m.vertices],[p.vertices[:] for p in m.polygons])
  return cache[o]
 boxes.sort(key=lambda k:k[0][0])
 issues=[];num=0;active=[]
 for lo,hi,o in boxes:
  active=[a for a in active if a[1][0]-lo[0]>.00001]
  for l,h,p in active:
   if u and o not in moving and p not in moving:continue
   if any(min(hi[i],h[i])-max(lo[i],l[i])<.00001 for i in (1,2)):continue
   num+=1
   if tree(p).overlap(tree(o)):issues.append((p.name,o.name))
  active.append((lo,hi,o))
 print('mm',u,'broadphase',num,'BVH intersections',len(issues),issues[:35],flush=True)
 return issues
hits={v:collision(v) for v in [0,175,350]}
(Path(out)/'overlap.json').write_text(json.dumps(hits),'utf8')
assert not any(hits.values())
