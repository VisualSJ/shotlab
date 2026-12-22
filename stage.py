"""Load a locked level tracking shot for the reveal DSL."""
from math import isfinite
from pathlib import Path
import json
from reveal import compile_takes

def load_stage(path,program,count):
    doc=json.loads(Path(path).read_text())
    if count<2:raise ValueError('at least two frames required')
    boxes=doc['boxes']
    def vector(v,n):
        if len(v)!=n or not all(isfinite(x) for x in v):raise ValueError('invalid vector')
    if not 1<=len(boxes)<=254:raise ValueError('need 1..254 boxes')
    for b in boxes.values():
        vector(b,6)
        if min(b[3:])<=0:raise ValueError('box dimensions must be positive')
    groups=doc.get('groups',{})
    params=doc.get('params',{})
    if len(set(boxes)|set(groups)|set(params))!=len(boxes)+len(groups)+len(params):
        raise ValueError('duplicate symbol')
    for name,members in groups.items():
        if not members or len(set(members))!=len(members):raise ValueError(name)
        for m in members:
            if m not in boxes:raise ValueError(m)
    motion={}
    for key,delta in doc.get('translate',{}).items():
        vector(delta,3)
        for name in groups.get(key,[key]):
            if name not in boxes or name in motion:raise ValueError(key)
            motion[name]=delta
    symbols={**params,**boxes,**{k:[boxes[m] for m in v] for k,v in groups.items()}}
    for line in Path(program).read_text().splitlines():
        parts=line.split()
        if parts[:1]==['reveal']:
            _,subject,wall,_=parts
            if subject not in groups or wall not in boxes:raise ValueError('expected group and wall')
            if any(key in motion for key in [wall,*groups[subject]]):
                raise ValueError('moving target or wall is not supported')
    z0,z1=doc['depth']
    vector([z0,z1],2)
    depth=[z0+(z1-z0)*f/(count-1) for f in range(count)]
    tracks=compile_takes(program,symbols,depth)
    def at(frame):
        return {k:([b[j]+motion[k][j]*frame/(count-1) for j in range(3)]+b[3:]
                   if k in motion else b) for k,b in boxes.items()}
    return depth,tracks,at
