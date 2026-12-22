"""Original B09 composition. Compare image contrast at shared crate edges."""
import numpy as np
from pathlib import Path
from PIL import Image
import json,sys
old,new,blender=map(Path,sys.argv[1:])
mask=np.asarray(Image.open(old/'B09_00.id.png'))
assert np.array_equal(mask,np.asarray(Image.open(new/'B09_00.id.png')))
rows={}
canvas=Image.new('RGB',(480,810))
for idx,(name,d) in enumerate([('v01',old),('v02',new),('Workbench',blender)]):
    im=Image.open(d/'B09_00.png').convert('RGB')
    canvas.paste(im,(0,idx*270))
    luma=np.asarray(im.convert('L'),float)
    vals=[]
    for top,bottom in [(4,3),(6,5),(7,6)]:
        y,x=np.where((mask[:-1]==top)&(mask[1:]==bottom))
        for a,b in zip(y,x):
            if np.all(mask[a-2:a+1,b]==top) and np.all(mask[a+1:a+4,b]==bottom):
                vals.append(float(np.ptp(luma[a-2:a+4,b])))
    rows[name]={'samples':len(vals),'median':float(np.median(vals)),'mean':float(np.mean(vals)),'ge8':float(np.mean(np.array(vals)>=8))}
print(rows)
Path('report/edit/seams.json').write_text(json.dumps(rows,indent=2))
canvas.save('report/edit/seams.png')
