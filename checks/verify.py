"""Open only a working copy. Input: -- results_directory folder_with_blend [pictures]"""
import bpy,sys,math,hashlib,json,csv
from mathutils import Vector
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:]
out=Path(args[0]);source=Path(args[1])/'GT_23617.blend'
digest=lambda:hashlib.sha256(source.read_bytes()).hexdigest()
h=digest()
assert bpy.app.version==(5,0,0) and not bpy.app.online_access
print('VERSION',bpy.app.version_string,bpy.app.build_hash,'SHA256',h,flush=True)
bpy.ops.wm.open_mainfile(filepath=str(source.resolve()),load_ui=False)
s=bpy.context.scene;O=s.objects;B=bpy.data
print('OFFLINE',not bpy.app.online_access,'Report Missing Files',bpy.ops.file.report_missing_files(),'external',list(bpy.utils.blend_paths()),flush=True)
assert not B.libraries and not list(bpy.utils.blend_paths()) and s.render.engine=='CYCLES'
assert not B.actions and not B.armatures and not B.texts
assert not [m for m in O if m.type=='MESH' and (not m.active_material or m.hide_select or m.hide_render or m.hide_viewport)]
assert not [m for m in O if m.type=='MESH' and any(abs(v-1)>1e-6 for v in m.scale)]
C=O['CTRL_23617'];D=O['Slide_Y']
assert C['stroke_mm']==0 and D.parent==C.parent==O['Station_DATUM']
assert len(D.animation_data.drivers)==1 and D.constraints[0].type=='LIMIT_LOCATION'
print('objects',len(O),'meshes',len(B.meshes),'materials',len(B.materials),'mesh_objects',sum(x.type=='MESH' for x in O),'bevels',sum(m.type=='BEVEL' for x in O for m in x.modifiers),'lights',len(B.lights),'cameras',len(B.cameras))
def rows():
 for o in sorted(O,key=lambda o:o.name):
  yield ['Scene Collection/'+o.users_collection[0].name+'/'+o.name,o.type,o.data.name if o.data else '',o.active_material.name if o.active_material else '',o.parent.name if o.parent else '',','.join(m.type for m in o.modifiers),'Michael / Codex + bpy 5.0.0','Project geometry and setup','G1']
 for group,items in [('Materials',B.materials),('Worlds',B.worlds)]:
  for item in items:yield [group+'/'+item.name,group,item.name,'','','','Michael / Codex + bpy 5.0.0','Procedural nodes','G1']
 for name in ['Main.png','Structure.png','Detail.png','GT_23617.blend','README.md','EDIT.md','RIGHTS.md','assets.csv','checks/verify.py','checks/collision.py','checks/render.py','evidence/*']:
  yield [name,'File','','','','','Michael / Codex + Blender 5.0.0','Project files, measurements or renders','G1']
with (out/'assets.csv').open('x',encoding='utf8',newline='') as f:
 w=csv.writer(f);w.writerow(['Path','Type','Source_data','Material','Parent','Modifier','Creator_and_tools','Origin','Grant']);w.writerows(rows())
def update():
 bpy.context.view_layer.update()
 return bpy.context.evaluated_depsgraph_get()
deps=update()
def pts(n):
 e=O[n].evaluated_get(deps);return [e.matrix_world@v.co for v in e.data.vertices]
def lo(n,i=1):return min(p[i] for p in pts(n))*1000
def hi(n,i=1):return max(p[i] for p in pts(n))*1000
def near(x,y,t=.02):
 assert abs(x-y)<t,(x,y)
def box(o):
 e=o.evaluated_get(deps);p=[e.matrix_world@Vector(v) for v in e.bound_box]
 return [(min(a[i] for a in p),max(a[i] for a in p)) for i in range(3)]
def station(n):
 e=O[n].evaluated_get(deps);return list(v for row in e.matrix_world for v in row)
def check_lane():
 stripes=[o for o in O if o.name.startswith('AisleStripe')];assert len(stripes)==2
 stripes.sort(key=lambda o:o.location.y)
 a=hi(stripes[0].name);b=lo(stripes[1].name)
 assert b-a>=1200
 for o in stripes:assert lo(o.name,0)<=-5320+.02 and hi(o.name,0)>=5320-.02
 assert max(hi(o.name) for o in B.collections['20 Guard'].objects)<a
 bad=[]
 for o in O:
  if o.type!='MESH':continue
  x,y,z=box(o)
  if x[0]<5.32 and x[1]>-5.32 and y[0]*1000<b and y[1]*1000>a and z[0]<2.1 and z[1]>.0013:bad.append(o.name)
 print('Clear lane X +/-5320 Y',a,b,'width',b-a,'obstructions',bad)
 assert not bad
check_lane()
def surfaces():
 mats=['Zinc','Enamel','Epoxy']
 assert len({B.materials[n].node_tree.as_pointer() for n in mats})==3
 def values():
  return [(n,B.materials[n].node_tree.nodes['Roughness'].outputs[0].default_value,B.materials[n].node_tree.nodes['Relief'].inputs['Distance'].default_value) for n in mats]
 orig=values()
 for i,n in enumerate(mats):
  nodes=B.materials[n].node_tree.nodes
  bs=nodes.get('Principled BSDF')
  for inp,label in [('Roughness','Roughness'),('Normal','Relief'),('Base Color','Variation')]:
   assert bs.inputs[inp].links[0].from_node.name==label
  assert nodes['Relief'].inputs['Height'].is_linked and nodes['Variation'].inputs[1].links[0].from_node.name=='Tint'
  for socket in [nodes['Roughness'].outputs[0],nodes['Relief'].inputs['Distance']]:
   v=socket.default_value;socket.default_value=v*1.4;update()
   assert [j for j in range(3) if orig[j]!=values()[j]]==[i]
   socket.default_value=v;update();assert values()==orig
 print('isolated finish changes +40% and reset',orig)
surfaces()
drums=sorted(o.name for o in O if o.name.startswith('Drum_'))
assert len(drums)==61 and len({O[n].data.as_pointer() for n in drums})==1
assert len([o for o in O if o.name.startswith('Bearing_')])==122
fixed=['Barrel','Gland','BackCap','RamTable']+drums+[n.replace('Drum','Axle') for n in drums]
initial={n:station(n) for n in fixed}
crowns=[]
with (out/'bearings.csv').open('x',encoding='utf8',newline='') as f:
 w=csv.writer(f);w.writerow(['drum','side','axis_x_mm','axis_z_mm','crown_mm','seat_mm','journal_overlap_mm','bore_radius_mm'])
 for n in drums:
  a=n.replace('Drum','Axle');top=hi(n,2);near(top,900);crowns.append(top)
  x=O[a].matrix_world.translation.x;near(O[n].matrix_world.translation.x*1000,x*1000)
  near(O[n].matrix_world.translation.z*1000,835);near(O[a].matrix_world.translation.z*1000,835)
  for k,side in enumerate(['S','N']):
   b=n.replace('Drum','Bearing')+'_'+side
   near(O[b].matrix_world.translation.x*1000,x*1000);near(O[b].matrix_world.translation.z*1000,835)
   seat=lo(b,2);near(seat,hi(['SideBeam','SideBeam.001'][k],2))
   overlap=min(hi(a),hi(b))-max(lo(a),lo(b));near(overlap,76)
   r=min(math.hypot(v.x-x,v.z-.835) for v in pts(b))*1000;near(r,21.5)
   near((hi(a,2)-lo(a,2))/2,21)
   w.writerow([n,side,x*1000,835,top,seat,overlap,r])
print('61 crowns and 122 end bearings, linked drum source OK')
def setmm(v):
 C['stroke_mm']=float(v);C.update_tag();update()
def measure(u):
 blade=lo('Blade');rod=lo('Rod_End');gap=lo('Blade',2)-max(crowns)
 near(blade,340-u);near(rod,395-u);near(gap,5)
 near(hi('Blade'),lo('Splice'));near(hi('Splice'),rod)
 near(hi('Rod_End'),lo('Piston'));near(hi('Saddle',2),lo('Gland',2))
 near(hi('RamTable',2),lo('Saddle',2));near(lo('RamTable',2),hi('Outrigger',2))
 near(lo('Barrel'),hi('Gland'));near(hi('Barrel'),lo('BackCap'))
 assert lo('Piston')>lo('Barrel') and hi('Piston')<hi('Barrel')
 guide=min(hi(n) for n in ['Guide_L','Guide_R'])-max(hi(o.name) for o in O if o.name.startswith('GuideSeal'))
 assert guide>65
 for n in ['Guide_L','Guide_R']:near(lo(n),rod)
 delta=max(abs(a-b) for n in fixed for a,b in zip(initial[n],station(n)))
 assert delta<1e-7
 return dict(blade_face_y=blade,rod_end_y=rod,gap=gap,guide_excess=guide,barrel_y=lo('Barrel'),max_fixed_matrix_change=delta)
states=[]
for v in (0,175,350,0,-25,425,0):
 setmm(v);r=measure(max(0,min(350,v)));print('command',v,r,flush=True);states.append(dict(input_mm=v,**r))
assert states[0]==states[3]==states[-1]
# Faults are transient in this working copy.
def mustfail(name,expected):
 try:measure(expected)
 except AssertionError as e:print('DETECTED',name,str(e));return
 raise AssertionError('missed '+name)
setmm(350)
for n,axis in [('Blade',2),('Rod_End',1),('Drum_31',0),('Barrel',1)]:
 o=O[n];loc=o.location.copy();o.location[axis]+=.001;update()
 mustfail(n+' +1 mm',350);o.location=loc;update();measure(350)
D.constraints[0].mute=True;setmm(425);mustfail('inactive stop',350)
D.constraints[0].mute=False;setmm(0);measure(0)
(out/'stroke.json').write_text(json.dumps(states,indent=2),'utf8')
assert h==digest()
print('PASS readings + injected faults; original digest unchanged',flush=True)
if 'pictures' in args:
 s.render.threads_mode='FIXED';s.render.threads=2
 s.render.resolution_x=560;s.render.resolution_y=350;s.cycles.samples=3
 for n,v,title in [('Back',0,'A0'),('Back',175,'B175'),('Back',350,'C350'),('Back',0,'D0'),('Underside',0,'Underside'),('Aisle',0,'Aisle'),('Gauge',0,'Gauge')]:
  setmm(v);measure(v)
  s.camera=O[n];s.render.filepath=str((out/(title+'.png')).resolve());bpy.ops.render.render(write_still=True)
assert h==digest()
