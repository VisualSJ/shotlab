import json,sys
from pathlib import Path
from run import output,layouts
from bench.reveal.grade import evaluate

for label in sys.argv[1:]:
    inputs=json.loads((output/(label+'.json')).read_text())
    result={}
    for k,layout in layouts.items():
        try:
            tracks={k+v:xs for v,xs in inputs[k]['tracks'].items()}
            marks=evaluate(tracks,{k:layout})
            a,b=marks[k+'A'],marks[k+'B']
            valid=a['passed'] and b['passed']
            delay=b['half']-a['half']
            rhythm=abs(delay-24)<=1
            hit=all(abs(r['half']-r['expected']-8)<=1 for r in (a,b))
            result[k]=dict(base=valid,rhythm=rhythm,delay=delay,offset=hit,passed=valid and rhythm and hit,A=a,B=b)
            print(label,k,valid,delay,[r['half']-r['expected'] for r in (a,b)],result[k]['passed'],flush=True)
        except Exception as ex:
            result[k]=dict(base=False,rhythm=False,passed=False,error=inputs[k].get('error',str(ex)))
    (output/(label+'-score.json')).write_text(json.dumps(result,indent=2))
