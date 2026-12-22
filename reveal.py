"""Resolve timed side reveals for a level, -Z camera and tall box occluder."""
from math import isfinite
from pathlib import Path
import re

def crossing(actor,wall,z,side):
    """Earliest directed camera X where a target corner clears both wall faces."""
    edge=wall[0]*side+wall[3]/2
    faces=[wall[2]+k*wall[5]/2 for k in (-1,1)]
    candidates=[]
    for x,y,bz,w,h,d in actor:
        outer=side*x+w/2
        for corner in (bz-d/2,bz+d/2):
            if not corner<min(faces)<=max(faces)<z:
                raise ValueError('required depth order: camera, occluder, target')
            candidates.append(max(edge+(edge-outer)*(z-face)/(face-corner) for face in faces))
    return min(candidates)

def smooth(t):
    t=max(0,min(1,t))
    return t*t*(3-2*t)

def track(start,end,depth,duration=None,event=None,expose=None):
    if expose and not event: raise ValueError("expose requires reveal")
    n=len(depth)
    if n<2: raise ValueError('need at least two frames')
    if duration is None:
        if event: raise ValueError('reveal requires ease')
        return [start+(end-start)*f/(n-1) for f in range(n)]
    if not 0<duration<=n-1: raise ValueError('bad ease duration')
    begin=(n-1-duration)/2
    if event:
        actor,wall,frame=event
        if not 1<=frame<n or not float(frame).is_integer() or start==end:
            raise ValueError('invalid event or static track')
        frame=int(frame)
        side=1 if end>start else -1
        threshold=side*crossing(actor,wall,(depth[frame-1]+depth[frame])/2,side)
        ratio=(threshold-start)/(end-start)
        if not 0<ratio<1: raise ValueError('no crossing inside travel range')
        if expose:
            from exposure import plan
            return plan(start,end,depth,duration,event,expose,threshold)
        lo,hi=0.,1.
        for _ in range(48):
            m=(lo+hi)/2
            if smooth(m)<ratio: lo=m
            else: hi=m
        begin=frame-.5-duration*(lo+hi)/2
        if begin<0 or begin+duration>n-1: raise ValueError('ease window exceeds shot')
    positions=[start+(end-start)*smooth((f-begin)/duration) for f in range(n)]
    if event:
        for i,(x,z) in enumerate(zip(positions,depth)):
            if (side*x>crossing(actor,wall,z,side))!=(i>=frame):
                raise ValueError(f'nonpersistent geometric reveal at frame {i}')
    return positions

def compile_takes(path,params,depth):
    def number(token):
        match=re.fullmatch(r'\$(\w+)([+-]\d+)?',token)
        value=float(params[match[1]])+int(match[2] or 0) if match else float(token)
        if not isfinite(value):raise ValueError(token)
        return value
    blocks={}
    block=None
    for line in Path(path).read_text().splitlines():
        if not line.strip():continue
        cmd,*args=line.split()
        if cmd=='take':
            name,source=args
            if not re.fullmatch('[A-Za-z0-9_-]+',name) or name in blocks or source!='base':
                raise ValueError(line)
            block=blocks[name]={}
        elif block is None or cmd in block or len(args)!={'world_x':2,'ease':1,'reveal':3,'expose':2}.get(cmd):
            raise ValueError(line)
        elif cmd=='reveal':
            block[cmd]=(params[args[0]],params[args[1]],number(args[2]))
        else: block[cmd]=list(map(number,args))
    if not blocks:raise ValueError('empty program')
    return {k:track(*b['world_x'],depth,b.get('ease',[None])[0],b.get('reveal'),b.get('expose')) for k,b in blocks.items()}
