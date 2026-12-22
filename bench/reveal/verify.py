from pathlib import Path
import json
from layouts import cases

def read(name):
    return json.loads(Path('report/reveal',name+'.json').read_text())

pixels=read('blender_pixels')
for side in ['dsl','blender']:
    rows=read(side)
    for scene,layout in cases.items():
        pair=[]
        for shot in 'AB':
            key=scene+shot
            row=rows[key]
            assert row['passed'],(side,key,row)
            if side=='dsl': first=row['native']
            else:
                counts=pixels[key]
                first=next(i for i,n in enumerate(counts) if n)
                assert len(counts)==144 and all(counts[first:])
            assert first==row['first'],(side,key,first,row['first'])
            pair.append(first)
        assert abs(pair[1]-pair[0]-24)<=1
        print(side,scene,pair)
