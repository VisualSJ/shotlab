"""Measure paired silhouette contrast on shared geometry masks."""
from PIL import Image
import numpy as np
from pathlib import Path
import sys,json
root=Path('out/readability')
report=Path('report/readability')
def samples(mask,r):
    ys,xs=np.nonzero(mask)
    if not len(xs):return
    box=(slice(max(0,ys.min()-5),ys.max()+6),slice(max(0,xs.min()-5),xs.max()+6))
    m=mask[box]
    interior=m.copy()
    pairs=[]
    for dim in [0,1]:
        for sign in [-1,1]:
            shift=lambda k:np.roll(m,sign*k,dim)
            ok=m.copy()
            for k in range(1,r):ok &= shift(-k)
            for k in range(1,r+1):ok &= ~shift(k)
            for k in (1,2):interior &= shift(k)&shift(-k)
            a,b=np.where(ok)
            d=sign if dim==0 else 0
            e=sign if dim==1 else 0
            pairs.append(((a+d*(r-1),b+e*(r-1)),(a-d*r,b-e*r)))
    return box,interior,pairs

def measure(folder,side,tag):
    metrics={k:{'full':[],'half':[],'luma':[],'spread':[]} for k in ['lead','actor']}
    changed=count=0
    files=sorted(folder.glob('*_[0-9][0-9][0-9].png'))
    assert len(files)==222,len(files)
    for p in files:
        idname=p.stem+'.id.png'
        src=root/'dsl/base'/idname
        if side=='dsl':
            assert src.read_bytes()==(folder/idname).read_bytes()
        ids=np.asarray(Image.open(src))
        pic=Image.open(p).convert('RGB')
        if tag!='base':
            baseline=np.asarray(Image.open(root/side/'base'/p.name).convert('RGB'))
            changed+=int(((ids<16)&(np.asarray(pic)!=baseline).any(axis=2)).sum())
            count+=int((ids<16).sum())
        for size in ('full','half'):
            lum=np.asarray(pic if size=='full' else pic.resize((640,360),Image.Resampling.BOX))
            lum=np.asarray(Image.fromarray(lum).convert('L'),dtype=np.int16)
            for key,m in [('lead',(ids>=16)&(ids<22)),('actor',ids>=22)]:
                if size=='half':m=m.reshape(360,2,640,2).sum(axis=(1,3))>=2
                sample=samples(m,3 if size=='full' else 2)
                if not sample:continue
                box,inside,pairs=sample
                l=lum[box]
                delta=np.concatenate([abs(l[a]-l[b]) for a,b in pairs])
                if len(delta)>=20:metrics[key][size].append(float(np.mean(delta>=24)))
                if size=='full' and inside.sum()>250:
                    v=l[inside]
                    metrics[key]['luma'].append(float(np.median(v)))
                    metrics[key]['spread'].append(float(np.ptp(np.percentile(v,[10,90]))))
    summary={'changed':changed,'set_pixels':count}
    for key,m in metrics.items():
        lo,hi=(125,155) if key=='lead' else (70,100)
        summary[key]=dict(full=np.mean(m['full']),half=np.mean(m['half']),frames=[len(m['full']),len(m['half'])],
                          median=np.median(m['luma']),range=[min(m['luma']),max(m['luma'])],
                          in_band=sum(lo<=x<=hi for x in m['luma']),n=len(m['luma']),
                          spread=np.median(m['spread']))
    return summary
if __name__=='__main__':
    for tag in sys.argv[1:]:
        for side in ['dsl','blender']:
            score=measure(root/side/tag,side,tag)
            print(tag,side,score,flush=True)
            (report/f'{side}-{tag}.json').write_text(json.dumps(score,indent=2))
