"""Fixed scenes for both camera authors. Y up, boxes use full dimensions."""
import json
from pathlib import Path

def figure(x,z,width):
    return [[x,1.67,z,.30,.34,.30],[x,1.17,z,width,.66,.30],
            [x-.112,.42,z,.175,.84,.22],[x+.112,.42,z,.175,.84,.22],
            [x-width/2-.058,1.13,z,.116,.67,.2],[x+width/2+.058,1.13,z,.116,.67,.2]]

def make(side,width,edge,depth,wall_z,target,end):
    return dict(start=-.45*side,end=end*side,F=target,
                wall=[side*(edge-4)/2,1.75,wall_z,4+edge,3.5,.24],
                actor=figure(0,-depth,width))

cases={'east':make(1,.40,.39,3.4,0,84,2.24),
       'west':make(-1,.48,.45,3.7,.35,76,2.35),
       'deep':make(1,.52,.5,4.6,-.45,92,2.4)}

def stage(layout,f):
    s=1 if layout['end']>0 else -1
    camera_z=8-2*f/143
    boxes={'floor':[0,-.1,0,8,.2,22],'wall':layout['wall'],
           'back':[0,1.75,-8,8,3.5,.2]}
    for side in [-1,1]:
        boxes[f'side{side}']=[side*4.1,1.75,0,.2,3.5,22]
        for i,z in enumerate(range(-7,8,3)):
            boxes[f'column{side}_{i}']=[side*3.92,1.75,z,.16,3.5,.28]
    for i,b in enumerate(figure(-.97*s,camera_z-4.6,.42)): boxes[f'lead{i}']=b
    for i,b in enumerate(layout['actor']): boxes[f'actor{i}']=b
    return camera_z,boxes
