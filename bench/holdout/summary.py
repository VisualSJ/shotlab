from pathlib import Path
import statistics as st
import json

root=Path('report/holdout')
out={}
for name in ['dsl-old','blender-old','dsl-new','blender-new']:
    scores=json.loads((root/(name+'-score.json')).read_text())
    paths=json.loads((root/(name+'.json')).read_text())
    assert set(scores)==set(paths) and len(scores)==12
    peaks=[]
    for data in paths.values():
        for xs in data['tracks'].values():
            for _ in range(3):xs=[b-a for a,b in zip(xs,xs[1:])]
            peaks.append(max(map(abs,xs)))
    out[name]=dict(passed=sum(r['passed'] for r in scores.values()),
        base=sum(r['base'] for r in scores.values()),
        delay_pass=sum(r['rhythm'] for r in scores.values()),
        delay_mae=st.mean(abs(r['delay']-24) for r in scores.values()),
        median_peak_third_difference=st.median(peaks),
        seconds=sum(p['seconds'] for p in paths.values()))
(root/'summary.json').write_text(json.dumps(out,indent=2))
