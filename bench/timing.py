import subprocess,time,sys,json
from pathlib import Path
revision='--revision' in sys.argv
editing=revision or '--edits' in sys.argv
rows=[]
for n in range(5):
    for side in (['dsl','blender'] if n%2==0 else ['blender','dsl']):
        args=['shotlab.py','bench/dsl/shots.sl','out/dsl'] if side=='dsl' else ['bench/blender/run.py']
        if editing:
            if side=='dsl':
                args[2]='out/revision/dsl' if revision else 'out/edit/dsl'
                args.extend(['--edits','bench/edit/dsl/revision.sl' if revision else 'bench/edit/dsl/edits.sl'])
            else: args.append('--revision' if revision else '--edits')
        start=time.perf_counter()
        log=subprocess.check_output([sys.executable,*args],stderr=subprocess.STDOUT,text=True)
        elapsed=time.perf_counter()-start
        line=next(x for x in log.splitlines() if x.startswith('prepare ')).split()
        row=dict(side=side,wall=elapsed,**dict(zip(line[::2],map(float,line[1::2]))))
        print(row,flush=True)
        rows.append(row)
Path('out/revision/time.json' if revision else 'out/edit/time.json' if editing else 'out/time.json').write_text(json.dumps(rows,indent=2))
