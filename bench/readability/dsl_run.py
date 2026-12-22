from pathlib import Path
import sys,subprocess,time
sys.path.insert(0,str(Path.cwd()))
import tones
from bench.reveal.layouts import stage,cases
tag=sys.argv[1]
out=Path('out/readability/dsl',tag)
out.mkdir(exist_ok=True,parents=True)
t=time.perf_counter()
names=list(stage(cases['east'],0)[1])
groups={k:[n for n in names if n.startswith(k)] for k in ('lead','actor')}
colors={} if tag=='base' else tones.expand(tones.load(Path(__file__).parent/'dsl'/(tag+'.sl')),groups,names)
with (out/'frames.txt').open('w') as f:
    for line in Path('out/reveal/dsl/frames.txt').read_text().splitlines():
        fields=line.split()
        if fields[0]=='frame':
            i=int(fields[1].split('_')[-1])
            keep=i%4==0 or i==143
        if not keep: continue
        if fields[0]=='box':print(line,*colors.get(names[int(fields[1])-1],()),file=f)
        else:print(line,file=f)
subprocess.run(['renderer/target/release/shotlab-renderer',out/'frames.txt',out,'--hd'],check=True)
print('elapsed',time.perf_counter()-t)
