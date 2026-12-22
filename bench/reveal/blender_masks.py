"""Re-open original Blender files and render the hidden figure in flat white."""
from pathlib import Path
import bpy,json,time
from PIL import Image
import numpy as np
out=Path('out/reveal/blender').resolve()
stats={}
start=time.perf_counter()
for k in json.loads((out/'tracks.json').read_text()):
    bpy.ops.wm.open_mainfile(filepath=str(out/(k+'.blend')))
    sc=bpy.context.scene
    sc.world=bpy.data.worlds.new('MaskWorld')
    sc.world.color=(0,0,0)
    sh=sc.display.shading
    sh.light='FLAT'
    sh.color_type='OBJECT'
    sh.show_shadows=sh.show_cavity=sh.show_specular_highlight=sh.show_object_outline=False
    for o in sc.objects:
        if o.type=='MESH':o.color=(1,1,1,1) if o.name.startswith('actor') else (0,0,0,1)
    counts=[]
    for i in range(144):
        sc.frame_set(i)
        sc.render.filepath=str(out/f'{k}_{i:03}.mask.png')
        bpy.ops.render.render(write_still=True)
        counts.append(int(np.count_nonzero(np.asarray(Image.open(sc.render.filepath).convert('L'))>128)))
    stats[k]=counts
    print(k,counts[:1],next((i for i,n in enumerate(counts) if n),None),counts[-1],flush=True)
Path('report/reveal/blender_pixels.json').write_text(json.dumps(stats))
print('elapsed',time.perf_counter()-start)
