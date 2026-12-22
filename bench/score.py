"""Check actual matrices against independent screen-space probe points."""
import numpy as np,json,math
from pathlib import Path
from PIL import Image
from itertools import product
from statistics import median
import sys
revision='--revision' in sys.argv
editing=revision or '--edits' in sys.argv
output=Path('out/revision' if revision else 'out/edit' if editing else 'out')
report=Path('report/revision' if revision else 'report/edit' if editing else 'report')
D,B=[json.loads(Path(output,s,'meta.json').read_text()) for s in ['dsl','blender']]
def unit(a):return a/np.linalg.norm(a)
def basis(e,a,r):
    z=unit(np.subtract(a,e))
    x=unit(np.cross(z,[0,1,0]))
    y=np.cross(x,z)
    c,s=np.cos(r),np.sin(r)
    return np.array([c*x+s*y,c*y-s*x,z])
def reference(k,t):
    e=[0,1,8];a=[0,1,0];r=0;f=135/math.tan(math.radians(20))
    if k=='S01': e,a=[3,3,4],[0,.8,0]
    if k=='B09': e,a=[5,4,9],[0,1.3,0]
    if k=='F02':a=[8*80/f,1,0]
    if k=='M01':e[2]-=4*t
    if k=='M03':a=[8*math.tan(math.radians(40*t-20)),1,0]
    if k=='M05':e[0]=a[0]=4*t-2
    if k=='M07':e=[8*np.sin(t*np.pi),1,8*np.cos(t*np.pi)]
    if k=='M11':f*=1+t
    if k=='M12':r=math.radians(25*t)
    if k=='C01':e[2]=3+3*t;f=135/math.tan(math.radians(25))*(1+t)
    if editing:
        def smooth(x): return x*x*(3-2*x)
        u=smooth(t)
        e=[0,1,8];a=[0,1,0];r=0;f=135/math.tan(math.radians(20))
        if k=='S01': e,a=[3,3.35,4],[0,1.15,0]
        if k=='B09':
            angle=math.atan2(5,9)-math.radians(55)*u
            e,a=[106**.5*math.sin(angle),4,106**.5*math.cos(angle)],[0,1.3,0]
        if k=='F02':a=[-8*80/f,1,0]
        if k=='M01':e[2]-=2.75*smooth(min(1,t*23/17))
        if k=='M03':a=[8*math.tan(math.radians(48*u-32)),1,0]
        if k=='M05':e[0]=a[0]=4*u-1.25
        if k=='M07':
            angle=math.radians(-125)*smooth(max(0,(t*23-4)/19))
            e=[8*math.sin(angle),1,8*math.cos(angle)]
        if k=='M11':f*=1+.65*u
        if k=='M12':r=math.radians(30*u-12)
        if k=='C01':e[2]=3+4.5*u;f=135/math.tan(math.radians(25))*e[2]/3
    if revision:
        if k=='M05':e[0]=a[0]=1.6-4.8*u
        if k=='M03':a=[8*math.tan(math.radians(21-47*u)),1,0]
        if k=='M07':
            angle=math.radians(105)*smooth(max(0,(t*23-4)/19))
            e=[8*math.sin(angle),1,8*math.cos(angle)]
        if k=='C01':e[2]=3+2.7*u;f=135/math.tan(math.radians(25))*e[2]/3
        if k=='M11':f=135/math.tan(math.radians(20))*(1+.4*u)
    uv=np.array(list(product([-200,0,200],[-110,0,110])))
    pts=np.concatenate([e+d*(np.c_[uv/f,np.ones(9)]@basis(e,a,r)) for d in [2,8]])
    return pts,np.tile(uv,(2,1))
def geometry(k):
    g=[[0,-.1,0,20,.2,20]]
    if k=='S01':return g+[[0,1,0,2,.1,1.2],[.85,1.17,.45,.16,.24,.16]]+[[x,.475,z,.1,.95,.1] for x,z in product([-.85,.85],[-.45,.45])]
    if k=='B09':return g+[[2*j-2,h+.5,0,1.9,1,2] for j in range(3) for h in range(j+1)]
    g+=[[-3,1.5,-4,1,3,1],[3,1,-4,1,2,1]]
    if k=='C01':return g+[[0,1,-6,2,2,.1]]+[[x,1,0,.1,2,.1] for x in [-.95,.95]]+[[0,y,0,1.8,.1,.1] for y in [.05,1.95]]
    return g+[[0,1,0,1,2,1],[0,.4,-6,10,.8,.4]]
rows={}
assert set(D)==set(B)==set('S01 B09 F02 M01 M03 M05 M07 M11 M12 C01'.split())
for k in D:
    errors=[]
    if editing:
        for name,side in zip(['dsl','blender'],[D,B]):
            assert side[k]['boxes']==json.loads(Path('out',name,'meta.json').read_text())[k]['boxes']
    assert set(D[k]['boxes'])==set(B[k]['boxes'])
    for side in [D,B]:
        actual=side[k]['boxes']
        for v in geometry(k):assert min(np.max(np.abs(np.subtract(v,a))) for a in actual.values())<1e-5
        assert len(actual)==len(geometry(k))
    for i in range(24):
        p,uv=reference(k,i/23)
        c=D[k]['frames'][i]
        q=(p-c[:3])@basis(c[:3],c[3:6],math.radians(c[7])).T
        m=np.c_[p[:,0],-p[:,2],p[:,1],np.ones(len(p))]@np.array(B[k]['frames'][i]).T
        assert min(q[:,2])>0 and min(m[:,3])>0
        d=q[:,:2]/q[:,2:]*135/math.tan(math.radians(c[6]/2))
        b=m[:,:2]/m[:,3:]*[240,135]
        pics=[np.asarray(Image.open(f'{output}/{s}/{k}_{i:02}.png').convert('RGB'),float) for s in ['dsl','blender']]
        assert all(a.shape==(270,480,3) and a.std()>4 for a in pics)
        if revision and k not in ('M05','M03','M07','C01','M11'):
            for j,name in enumerate(['dsl','blender']):
                prev=np.asarray(Image.open(f'out/edit/{name}/{k}_{i:02}.png').convert('RGB'))
                assert np.array_equal(prev,pics[j]),(k,i,name)
        errors.append([*(np.linalg.norm(x,axis=1).max() for x in [d-uv,b-uv,d-b]),np.abs(pics[0]-pics[1]).mean()])
    rows[k]=[*np.max(errors,axis=0)[:3],np.mean(errors,axis=0)[3]]
    print(k,*[round(v,5) for v in rows[k]])
(report/'score.json').write_text(json.dumps(rows,indent=2))
times=json.loads((report/'time.json').read_text())
for side in ['dsl','blender']:
    print(side,[median(row[k] for row in times if row['side']==side) for k in ['prepare','render','wall'] if k in times[0]])
