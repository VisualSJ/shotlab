"""Diagnostic only. Match wall median with Standard exposure, holding actor reflectance × exposure constant."""
import math,runpy
from pathlib import Path
apply=runpy.run_path(str(Path(__file__).with_name('final.py')))['style']
def style(scene):
    apply(scene)
    gain=((185/255+.055)/(151/255+.055))**2.4
    scene.view_settings.exposure+=math.log2(gain)
    for obj in scene.objects:
        if obj.name.startswith(('lead','actor')):
            obj.color=tuple(c/gain for c in obj.color[:3])+(1.,)
