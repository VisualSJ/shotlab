"""Optional display tones, independent of geometry and camera state."""
from pathlib import Path

def load(path):
    result={}
    for line,raw in enumerate(Path(path).read_text().splitlines(),1):
        text=raw.partition('#')[0].strip()
        if not text:continue
        try:
            cmd,target,a,b=text.split()
            front,side=float(a),float(b)
            if cmd!='tone' or target in result or not 35<=side<front<=255:
                raise ValueError('expected unique tone NAME FRONT SIDE, 35 <= SIDE < FRONT <= 255')
            result[target]=(front,side)
        except ValueError as error:
            raise ValueError(f'{path}:{line}: {error}') from error
    return result

def expand(tones,groups,names):
    by_name={}
    for group,pair in tones.items():
        if group in groups:
            for member in groups[group]:
                if member in by_name:raise ValueError(f'overlapping tone groups at {member}')
                by_name[member]=pair
    for name in names:
        if name in tones:by_name[name]=tones[name]
    return by_name
