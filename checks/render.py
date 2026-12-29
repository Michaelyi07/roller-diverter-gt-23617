import bpy,sys,pathlib,hashlib
args=sys.argv[sys.argv.index('--')+1:]
out=pathlib.Path(args[0])
path=pathlib.Path(args[1])/'GT_23617.blend'
print('SHA256',hashlib.sha256(path.read_bytes()).hexdigest(),flush=True)
bpy.ops.wm.open_mainfile(filepath=str(path.resolve()),load_ui=False)
assert not bpy.app.online_access
s=bpy.context.scene
print('OFFLINE',not bpy.app.online_access,'Report Missing Files',bpy.ops.file.report_missing_files(),list(bpy.utils.blend_paths()),flush=True)
s.render.resolution_x=int(args[2]);s.render.resolution_y=int(args[2])*5//8;s.cycles.samples=int(args[3])
s.render.threads_mode='FIXED';s.render.threads=2
for n in args[4:]:
 s.camera=s.objects[n];s.render.filepath=str((out/(n+'.png')).resolve())
 print('RENDER',n,s.render.resolution_x,s.cycles.samples,flush=True)
 bpy.ops.render.render(write_still=True)
