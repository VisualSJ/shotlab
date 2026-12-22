"""Rebuild the original CLI and rerun the 10 fixed shots under identical load."""
import subprocess as sp
import tempfile,json,sys,time,statistics
from pathlib import Path
root=Path.cwd()
dest=root/'report/readability'
def run(*cmd,folder=root):
    return sp.check_output(cmd,cwd=folder,text=True,stderr=sp.STDOUT)
with tempfile.TemporaryDirectory() as tmp:
    temp=Path(tmp)
    old=temp/'old'
    old.mkdir()
    sp.run(['git','archive','e129733','shotlab.py','renderer','bench/dsl'],stdout=(temp/'old.tar').open('wb'),check=True)
    run('tar','xf',temp/'old.tar',folder=old)
    run('cargo','build','--release','--manifest-path','renderer/Cargo.toml',folder=old)
    (temp/'report').mkdir()
    (temp/'bench').mkdir()
    # Reuse the original Blender source and also cache static poses on its side.
    import shutil
    shutil.copytree('bench/blender',temp/'bench/blender')
    driver=temp/'bench/blender/run.py'
    driver.write_text(driver.read_text().replace('if editing and matrix in seen:', 'if matrix in seen:'))
    samples=[]
    for r in range(6):
        for label in (['old','dsl','blender'] if r%2==0 else ['blender','dsl','old']):
            start=time.perf_counter()
            if label=='blender':run(sys.executable,'bench/blender/run.py',folder=temp)
            else:run(sys.executable,'shotlab.py','bench/dsl/shots.sl',str(temp/'out'/label),folder=old if label=='old' else root)
            elapsed=time.perf_counter()-start
            if r:samples.append(dict(side=label,wall=elapsed))
    assert (temp/'out/old/meta.json').read_bytes()==(temp/'out/dsl/meta.json').read_bytes()
    (temp/'report/time.json').write_text(json.dumps(samples,indent=2))
    print(run(sys.executable,str(root/'bench/score.py'),folder=temp))
    for filename in ['time','score']:
        shutil.copyfile(temp/f'report/{filename}.json',dest/f'replay-{filename}.json')
    print({k:statistics.median(row['wall'] for row in samples if row['side']==k) for k in ['old','dsl','blender']})
