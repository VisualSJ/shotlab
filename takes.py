"""Immutable alternate camera takes. Commands operate on the opening pose."""
from math import atan, atan2, tan, degrees, radians, sin, cos, hypot, isfinite
from pathlib import Path

ARITY = dict(shift=3,orbit=1,compose=1,pan=2,truck=2,world_x=2,dolly=1,locksize=0,
             zoom=1,roll=2,smooth=0,range=2)

def parse(path, shots, count):
    edits = {}
    ops = None
    for line, raw in enumerate(Path(path).read_text().splitlines(),1):
        if not raw.strip(): continue
        cmd,*args = raw.split()
        try:
            if cmd=='take':
                key, = args
                if key not in shots or key in edits: raise ValueError('unknown or duplicate take')
                ops = edits[key] = {}
                continue
            if ops is None or cmd in ops or ARITY.get(cmd)!=len(args):
                raise ValueError('unknown, misplaced or duplicate command, or wrong arity')
            v = list(map(float,args))
            if not all(map(isfinite,v)): raise ValueError('expected finite numbers')
            if cmd=='range' and not (all(x.is_integer() for x in v) and 0<=v[0]<v[1]<count):
                raise ValueError('invalid frame interval')
            if cmd=='zoom' and v[0]<=0: raise ValueError('zoom must be positive')
            if cmd=='compose' and not 0<=v[0]<=1: raise ValueError('outside image')
            ops[cmd] = v
            for group in [('dolly','orbit','truck','world_x'),('pan','compose','orbit'),('zoom','locksize')]:
                if sum(k in ops for k in group)>1: raise ValueError(f'conflicting controls {group}')
        except ValueError as exc:
            raise ValueError(f'{path}:{line}: {exc}') from exc
    if not edits: raise ValueError('empty edit file')
    return edits

def sample(pose,ops,frame,count):
    first,last=ops.get('range',(0,count-1))
    t=max(0,min(1,(frame-first)/max(1,last-first)))
    if 'smooth' in ops: t=t*t*(3-2*t)
    def mix(a,b):return a+(b-a)*t
    x,y,z,u,v,w,fov,roll=pose
    dx,dy,dz=ops.get('shift',(0,0,0))
    x,y,z,u,v,w=x+dx,y+dy,z+dz,u+dx,v+dy,w+dz
    lens=1/tan(radians(fov/2))
    start=hypot(x-u,y-v,z-w)
    if 'truck' in ops or 'world_x' in ops:
        d=mix(*ops['truck']) if 'truck' in ops else mix(*ops['world_x'])-x
        x,u=x+d,u+d
    if 'dolly' in ops: z=mix(z,*ops['dolly'])
    if 'orbit' in ops:
        angle=radians(ops['orbit'][0]*t)
        c,s=cos(angle),sin(angle)
        x,z=u+c*(x-u)+s*(z-w),w-s*(x-u)+c*(z-w)
    radius=hypot(x-u,z-w)
    if radius<1e-8: raise ValueError('undefined camera direction')
    if 'locksize' in ops: lens*=hypot(radius,y-v)/start
    if 'zoom' in ops: lens*=mix(1,*ops['zoom'])
    if 'roll' in ops: roll=mix(*ops['roll'])
    if 'compose' in ops or 'pan' in ops:
        if 'compose' in ops:
            if abs(y-1)>1e-8 or abs(v-y)>1e-8 or roll or hypot(x,z)<1e-8: raise ValueError('compose requires a level camera')
            # Compose the default subject (0,1,0) by yawing a level camera.
            yaw=atan2(-x,z)-atan((ops['compose'][0]-.5)*32/9/lens)
        else: yaw=radians(mix(*ops['pan']))
        u,w=x+radius*sin(yaw),z-radius*cos(yaw)
    return [x,y,z,u,v,w,degrees(2*atan(1/lens)),roll]
