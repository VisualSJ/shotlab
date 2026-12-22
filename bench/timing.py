import subprocess,time,sys,json
from pathlib import Path
rows=[]
for n in range(5):
    for side in (['dsl','blender'] if n%2==0 else ['blender','dsl']):
        args=['shotlab.py','bench/dsl/shots.sl','out/dsl'] if side=='dsl' else ['bench/blender/run.py']
        start=time.perf_counter()
        log=subprocess.check_output([sys.executable,*args],stderr=subprocess.STDOUT,text=True)
        elapsed=time.perf_counter()-start
        line=next(x for x in log.splitlines() if x.startswith('prepare ')).split()
        row=dict(side=side,wall=elapsed,**dict(zip(line[::2],map(float,line[1::2]))))
        print(row,flush=True)
        rows.append(row)
Path('out/time.json').write_text(json.dumps(rows,indent=2))
