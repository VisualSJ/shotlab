"""Independent column-ray silhouette grader for the locked corridor scenes."""
import json,sys
from pathlib import Path
from PIL import Image
import numpy as np
if __package__:
    from .layouts import cases,stage
else:
    from layouts import cases,stage

focal=360/np.tan(np.deg2rad(26))
slopes=(np.arange(1280)+.5-640)/focal

def mask(boxes,x,z):
    image=np.zeros((720,1280),bool)
    for bx,by,bz,w,h,d in boxes:
        near=np.maximum((bx-x)/slopes-w/2/abs(slopes),z-bz-d/2)
        far=np.minimum((bx-x)/slopes+w/2/abs(slopes),z-bz+d/2)
        columns=np.where(far>=near)[0]
        lo=(by-1.45-h/2)*focal
        hi=(by-1.45+h/2)*focal
        top=np.ceil(359.5-np.maximum(hi/near[columns],hi/far[columns])).astype(int)
        bot=np.floor(359.5-np.minimum(lo/near[columns],lo/far[columns])).astype(int)
        for a,b,c in zip(top,bot,columns):
            if a<720 and b>=0: image[max(a,0):b+1,c]=True
    return image

def grade(folder):
    tracks=json.loads((folder/'tracks.json').read_text())
    return evaluate(tracks,cases,folder)

def evaluate(tracks,cases,folder=None):
    rows={}
    for k,layout in cases.items():
        for shot in 'AB':
            name=k+shot
            xs=np.asarray(tracks[name])
            assert xs.shape==(144,)
            delta=np.diff(xs)
            checks=[abs(xs[0]-layout['start'])<1e-5,abs(xs[-1]-layout['end'])<1e-5,
                    np.all(delta*np.sign(xs[-1]-xs[0])>=-1e-6),max(abs(delta))<=.120001,
                    max(abs(np.diff(delta)))<=.015001]
            pixels=[]; share=[]; native=[]; lead_ok=True; wall_only=True
            for i,x in enumerate(xs):
                z,boxes=stage(layout,i)
                actor=mask(layout['actor'],x,z)
                wall=mask([layout['wall']],x,z)
                lead=mask([b for key,b in boxes.items() if key.startswith('lead')],x,z)
                lead_ok &= lead.any() and not lead[:,[0,-1]].any()
                assert actor.any() and not actor[:,[0,-1]].any()
                visible=actor & ~wall & ~lead
                pixels.append(int(visible.sum()))
                share.append(float(pixels[-1]/actor.sum()))
                if not pixels[-1] and (actor & ~wall).any():wall_only=False
                if folder is None:continue
                path=folder/f'{name}_{i:03}.png'
                with Image.open(path) as im:
                    assert im.size==(1280,720)
                    im.verify()
                if folder.name=='dsl':
                    ids=np.asarray(Image.open(folder/f'{name}_{i:03}.id.png'))
                    native.append(int((ids>=list(boxes).index('actor0')+1).sum()))
            first=next((i for i,v in enumerate(pixels) if v),144)
            wanted=layout['F']+24*(shot=='B')
            native_first=next((i for i,v in enumerate(native) if v),None)
            checks.extend([abs(first-wanted)<=1,all(pixels[first:]),share[-1]>=.85,lead_ok,wall_only])
            if native:checks.extend([abs(native_first-wanted)<=1,all(native[native_first:])])
            if shot=='B':checks.append(abs(first-rows[k+'A']['first']-24)<=1)
            rows[name]=dict(first=first,expected=wanted,native=native_first,
                final=share[-1],half=next((i for i,v in enumerate(share) if v>=.5),None),
                max_step=float(max(abs(delta))),max_accel=float(max(abs(np.diff(delta)))),
                passed=bool(all(checks)),failed=[i for i,v in enumerate(checks) if not v])
            if folder:print(folder.name,name,rows[name],flush=True)
    return rows

if __name__=='__main__':
    for side in sys.argv[1:] or ['dsl','blender']:
        rows=grade(Path('out/reveal',side))
        Path('report/reveal',side+'.json').write_text(json.dumps(rows,indent=2))
