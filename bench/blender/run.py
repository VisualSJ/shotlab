from pathlib import Path
import time, json,sys
start=time.perf_counter()
import bpy
from shots import build
from mathutils import Vector
out=Path('out/blender').resolve()
out.mkdir(parents=True,exist_ok=True)
meta={}
prep=render=save=0
for task in 'S01 B09 F02 M01 M03 M05 M07 M11 M12 C01'.split():
    tick=time.perf_counter()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=build(task)
    scene.render.engine='BLENDER_WORKBENCH'
    sh=scene.display.shading
    sh.light='STUDIO'
    sh.color_type='SINGLE'
    sh.single_color=(.86,.84,.8)
    sh.show_shadows=True
    sh.show_cavity=True
    sh.cavity_type='WORLD'
    scene.display.render_aa='8'
    world=bpy.data.worlds.new('Studio')
    scene.world=world
    world.color=(.085,.12,.16)
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.render.film_transparent=False
    scene.view_settings.view_transform='Standard'
    def conv(v):return [v.x,v.z,-v.y]
    boxes={ob.name:conv(ob.location)+[ob.dimensions.x,ob.dimensions.z,ob.dimensions.y] for ob in scene.objects if ob.type=='MESH'}
    frames=[]
    meta[task]=dict(boxes=boxes,frames=frames)
    prep+=time.perf_counter()-tick
    tick=time.perf_counter()
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(task+'.blend')))
    save+=time.perf_counter()-tick
    for i in range(24):
        tick=time.perf_counter()
        scene.frame_set(i)
        cam=scene.camera
        P=cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=480,y=270)
        M=P@cam.matrix_world.inverted()
        frames.append([list(row) for row in M])
        scene.render.filepath=str(out/f'{task}_{i:02}.png')
        bpy.ops.render.render(write_still=True)
        render+=time.perf_counter()-tick
    print(task,prep,render,save,flush=True)
(out/'meta.json').write_text(json.dumps(meta))
print('prepare',prep,'render',render,'save',save,'total',time.perf_counter()-start)
