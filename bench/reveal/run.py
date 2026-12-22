from pathlib import Path
import time,sys,subprocess,math,json
from layouts import stage,cases
sys.path.insert(0,str(Path.cwd()))
import reveal
root=Path(__file__).parent
side=sys.argv[1]
sample='--holdout' in sys.argv
if sample:
    from bench.holdout.run import layouts
    key=next(iter(layouts))
    cases={key:layouts[key]}
    saved=json.loads(Path('report/holdout',side+'-new.json').read_text())[key]['tracks']
out=Path('out/holdout' if sample else 'out/reveal',side).resolve()
out.mkdir(parents=True,exist_ok=True)
start=time.perf_counter()
result={}
if side=='dsl':
    with (out/'frames.txt').open('w') as stream:
        for key,layout in cases.items():
            depth=[stage(layout,i)[0] for i in range(144)]
            tracks=saved if sample else reveal.compile_takes(root/'dsl/program.sl',layout,depth)
            for shot,xs in tracks.items():
                name=key+shot
                result[name]=xs
                for f,x in enumerate(xs):
                    z,boxes=stage(layout,f)
                    print('frame',f'{name}_{f:03}',x,1.45,z,x,1.45,z-1,52,0,file=stream)
                    for i,box in enumerate(boxes.values(),1): print('box',i,*box,file=stream)
                    print('end',file=stream)
    subprocess.run(['renderer/target/release/shotlab-renderer',out/'frames.txt',out,'--hd'],check=True)
elif side=='blender':
    import bpy
    from blender.program import animate
    for key,layout in cases.items():
        for shot in 'AB':
            name=key+shot
            result[name]=[]
            bpy.ops.wm.read_factory_settings(use_empty=True)
            sc=bpy.context.scene
            sc.render.engine='BLENDER_WORKBENCH'
            sc.render.resolution_x,sc.render.resolution_y=1280,720
            sc.render.resolution_percentage=100
            sc.render.fps=24
            sc.frame_start,sc.frame_end=0,143
            sc.display.render_aa='OFF'
            sh=sc.display.shading
            sh.color_type='SINGLE'
            sh.single_color=(.86,.84,.8)
            sh.show_shadows=True
            sh.show_cavity=True
            sh.cavity_type='WORLD'
            sc.view_settings.view_transform='Standard'
            bpy.ops.object.camera_add(rotation=(math.pi/2,0,0))
            cam=sc.camera=bpy.context.object
            cam.data.sensor_fit='VERTICAL'
            cam.data.sensor_height=24
            cam.data.lens=12/math.tan(math.radians(26))
            obs={}
            for f in range(144):
                z,boxes=stage(layout,f)
                cam.location=(layout['start'],-z,1.45)
                cam.keyframe_insert(data_path='location',frame=f)
                for label,(x,y,bz,w,h,d) in boxes.items():
                    if f==0:
                        bpy.ops.mesh.primitive_cube_add(size=1,location=(x,-bz,y))
                        obj=obs[label]=bpy.context.object
                        obj.name=label
                        obj.dimensions=(w,d,h)
                    if label.startswith('lead'):
                        obs[label].location=(x,-bz,y)
                        obs[label].keyframe_insert(data_path='location',frame=f)
            if sample:
                for f,x in enumerate(saved[shot]):
                    cam.location.x=x
                    cam.keyframe_insert(data_path='location',index=0,frame=f)
            else:
                animate(sc,layout,shot)
            sc.frame_set(0)
            bpy.ops.wm.save_as_mainfile(filepath=str(out/(name+'.blend')))
            for f in range(144):
                sc.frame_set(f)
                z,boxes=stage(layout,f)
                assert abs(cam.location.y+z)<1e-5 and abs(cam.location.z-1.45)<1e-5
                assert abs(cam.data.lens-12/math.tan(math.radians(26)))<1e-5
                assert abs(cam.rotation_euler.x-math.pi/2)<1e-5 and not any(cam.rotation_euler[1:])
                for label,(x,y,bz,w,h,d) in boxes.items():
                    obj=obs[label]
                    assert not obj.hide_render and max(abs(a-b) for a,b in zip((*obj.location,*obj.dimensions),(x,-bz,y,w,d,h)))<1e-5
                result[name].append(cam.location.x)
                sc.render.filepath=str(out/f'{name}_{f:03}.png')
                bpy.ops.render.render(write_still=True)
else:raise ValueError(side)
(out/'tracks.json').write_text(json.dumps(result))
print('elapsed',time.perf_counter()-start)
