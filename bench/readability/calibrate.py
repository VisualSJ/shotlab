from PIL import Image
from pathlib import Path
import numpy as np
from statistics import median
root=Path('out/readability')
def calibration(tag,side):
    values=[]
    for p in sorted((root/side/tag).glob('*_???.png')):
        ids=np.asarray(Image.open(root/'dsl/base'/(p.stem+'.id.png')))
        a=np.asarray(Image.open(p).convert('L'))
        values.append(float(np.median(a[ids==2])))
    return median(values)
if __name__=='__main__':
    print(calibration('base','dsl'),calibration('base','blender'))
