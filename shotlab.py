"""Shotlab 0.2: strict line DSL, random access timeline, Rust CPU render backend."""
import takes, shutil
import argparse, json, math, subprocess, time, re
from pathlib import Path

def load(path):
    scenes, shots = {}, {}
    mode = None
    for i,line in enumerate(Path(path).read_text().splitlines(),1):
        if not line.strip(): continue
        try:
            cmd,*args=line.split()
            def nums(n):
                vals=list(map(float,args))
                if len(vals)!=n or not all(map(math.isfinite,vals)): raise ValueError('invalid numbers')
                return vals
            def name():
                key=args.pop(0)
                if not re.fullmatch('[a-zA-Z0-9_-]+',key): raise ValueError('invalid name')
                return key
            if cmd=='scene':
                s=name()
                if args or s in scenes: raise ValueError('unexpected args or duplicate')
                scenes[s]={}
                mode='scene'
            elif cmd=='box' and mode=='scene':
                b=name()
                v=nums(6)
                if b in scenes[s] or min(v[3:])<=0 or len(scenes[s])>=254: raise ValueError('invalid box')
                scenes[s][b]=v
            elif cmd=='shot':
                k=name()
                s=name()
                if args or k in shots or not scenes[s]: raise ValueError('invalid shot')
                q=shots[k]=dict(scene=s,keys={},orbit=0)
                mode='shot'
            elif cmd=='key' and mode=='shot':
                f=int(args.pop(0))
                v=nums(8)
                if not 0<v[6]<180 or f in q['keys'] or f<0: raise ValueError('invalid key')
                v[6]=1/math.tan(math.radians(v[6]/2))
                q['keys'][f]=v
            elif cmd=='orbit' and mode=='shot':
                q['orbit']=nums(1)[0]
            else: raise ValueError('unexpected command')
        except (IndexError,ValueError,KeyError) as ex:
            raise ValueError(f'{path}:{i}: {line}: {ex}') from ex
    if not shots or any(not q['keys'] for q in shots.values()): raise ValueError('missing key or shot')
    return scenes,shots

def evaluate(q,f,count):
    ks=q['keys']
    a=max((i for i in ks if i<=f),default=min(ks))
    b=min((i for i in ks if i>=f),default=max(ks))
    t=(f-a)/(b-a) if b!=a else 0
    x,y,z,u,v,w,l,r=[p+(s-p)*t for p,s in zip(ks[a],ks[b])]
    theta=math.radians(q['orbit'])*f/max(1,count-1)
    c,s=math.cos(theta),math.sin(theta)
    if math.hypot(x-u,z-w)<1e-8: raise ValueError('undefined camera right')
    return [u+c*(x-u)+s*(z-w),y,w-s*(x-u)+c*(z-w),u,v,w,math.degrees(2*math.atan(1/l)),r]

def run(src,out,count,edits=None):
    if count<1: raise ValueError("positive frame count required")
    start=time.perf_counter()
    scenes,shots=load(src)
    out.mkdir(parents=True,exist_ok=True)
    variants=takes.parse(edits,shots,count) if edits else {}
    meta={}
    copies=[]
    with (out/'frames.txt').open('w') as stream:
        for k,q in shots.items():
            if edits and k not in variants: continue
            seen={}
            opening=evaluate(q,0,count)
            boxes=scenes[q['scene']]
            meta[k]=dict(boxes=boxes,frames=[])
            for i in range(count):
                cam=takes.sample(opening,variants[k],i,count) if edits else evaluate(q,i,count)
                meta[k]['frames'].append(cam)
                name=f'{k}_{i:02}'
                if tuple(cam) in seen:
                    copies.append((seen[tuple(cam)],name))
                    continue
                seen[tuple(cam)]=name
                print('frame' ,f'{k}_{i:02}',*cam,file=stream)
                for j,box in enumerate(boxes.values(),1): print('box',j,*box,file=stream)
                print('end',file=stream)
    (out/'meta.json').write_text(json.dumps(meta))
    mid=time.perf_counter()
    subprocess.run([Path(__file__).resolve().parent/'renderer/target/release/shotlab-renderer',out/'frames.txt',out],check=True)
    for old,new in copies:
        for suffix in ('.png','.id.png'):
            shutil.copyfile(out/(old+suffix),out/(new+suffix))
    print('prepare' ,mid-start,'render',time.perf_counter()-mid)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('src')
    p.add_argument('out',type=Path)
    p.add_argument('--frames',type=int,default=24)
    p.add_argument('--edits')
    args=p.parse_args()
    run(args.src,args.out,args.frames,args.edits)
