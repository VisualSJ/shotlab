"""Paired replay without rendering. Run at repository root."""
import json,sys,time,importlib.util
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from bench.reveal.layouts import make,stage
from bench.reveal.blender import program as previous
sys.modules['previous']=previous
import reveal
here=Path(__file__).parent
output=Path('report/holdout')
layouts={k:make(**v) for k,v in json.loads((here/'cases.json').read_text()).items()}

def solve(side,version):
    import bpy
    script=here if version=='new' else here.parent/'reveal'
    if side=='blender':
        spec=importlib.util.spec_from_file_location('candidate',script/'blender/program.py')
        mod=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    data={}
    for key,layout in layouts.items():
        depth=[stage(layout,i)[0] for i in range(144)]
        tracks={}
        seconds=0
        try:
            if side=='dsl':
                t=time.perf_counter()
                tracks=reveal.compile_takes(script/'dsl/program.sl',layout,depth)
                seconds=time.perf_counter()-t
            else:
                for name in 'AB':
                    bpy.ops.wm.read_factory_settings(use_empty=True)
                    sc=bpy.context.scene
                    sc.frame_start=0
                    sc.frame_end=143
                    bpy.ops.object.camera_add(rotation=(1.57079632679,0,0))
                    cam=sc.camera=bpy.context.object
                    cam.data.sensor_fit='VERTICAL'
                    cam.data.sensor_height=24
                    cam.data.lens=24.6036461
                    for f,z in enumerate(depth):
                        cam.location=(layout['start'],-z,1.45)
                        cam.keyframe_insert(data_path='location',frame=f)
                    t=time.perf_counter()
                    mod.animate(sc,layout,name)
                    seconds+=time.perf_counter()-t
                    tracks[name]=[]
                    for f,z in enumerate(depth):
                        sc.frame_set(f)
                        assert abs(cam.location.y+z)<1e-5 and abs(cam.location.z-1.45)<1e-5
                        tracks[name].append(cam.location.x)
            data[key]=dict(tracks=tracks,seconds=seconds)
        except Exception as error:
            data[key]=dict(error=str(error),seconds=seconds)
        print(key,side,version,seconds,data[key].get('error',''),flush=True)
    (output/f'{side}-{version}.json').write_text(json.dumps(data))

if __name__=='__main__':
    for side in ['dsl','blender']:solve(side,sys.argv[1])
