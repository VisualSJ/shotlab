from pathlib import Path
import sys,json,time,importlib.util
import bpy
tag=sys.argv[1]
if tag!='base':
    spec=importlib.util.spec_from_file_location('style',Path(__file__).parent/'blender'/f'{tag}.py')
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
dest=Path('out/readability/blender',tag).resolve()
dest.mkdir(exist_ok=True,parents=True)
start=time.perf_counter()
for name,track in json.loads(Path('out/reveal/dsl/tracks.json').read_text()).items():
    bpy.ops.wm.open_mainfile(filepath=str(Path('out/reveal/blender',name+'.blend').resolve()))
    sc=bpy.context.scene
    cam=sc.camera
    if tag!='base':mod.style(sc)
    for i in [*range(0,144,4),143]:
        sc.frame_set(i)
        cam.location.x=track[i]
        cam.keyframe_insert(data_path='location',index=0,frame=i)
        sc.frame_set(i)
        assert abs(cam.matrix_world.translation.x-track[i])<1e-5
        sc.render.filepath=str(dest/f'{name}_{i:03}.png')
        bpy.ops.render.render(write_still=True)
print('elapsed',time.perf_counter()-start)
