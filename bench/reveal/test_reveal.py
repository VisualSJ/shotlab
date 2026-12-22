import unittest
from pathlib import Path
from bench.reveal.layouts import cases,stage
from reveal import track,compile_takes,crossing

class RevealTests(unittest.TestCase):
    def test_mirror(self):
        a=[[0,1,-4,.4,2,.4]]
        self.assertAlmostEqual(crossing(a,[-1,1,-2,2,3,.2],0,1),crossing(a,[1,1,-2,2,3,.2],0,-1))
    def test_reject_impossible(self):
        obj=[[0,1,-4,.4,2,.4]]
        wall=[-1,1,-2,2,3,.2]
        for args in [(1,2,[0]*144,40,(obj,wall,84)),(-2,2,[0]*144,40,(obj,wall,143)),(-2,2,[-3]*144,40,(obj,wall,84))]:
            with self.assertRaises(ValueError):track(*args)
    def test_independent_geometry(self):
        for scene in cases.values():
            zs=[stage(scene,i)[0] for i in range(144)]
            takes=compile_takes(Path(__file__).parent/'dsl/program.sl',scene,zs)
            for name,xs in takes.items():
                f=scene['F']+24*(name=='B')
                self.assertAlmostEqual(xs[0],scene['start'])
                self.assertAlmostEqual(xs[-1],scene['end'])
                # Direct ray interpolation through both wall faces.
                s=1 if xs[-1]>xs[0] else -1
                x,y,z,w,h,d=scene['wall']
                edge=x*s+w/2
                for i in (f-1,f):
                    clear=any(all(xs[i]*s+(cx*s+width/2-xs[i]*s)*(zs[i]-face)/(zs[i]-corner)>edge
                                  for face in (z-d/2,z+d/2))
                              for cx,_,cz,width,_,thick in scene['actor']
                              for corner in (cz-thick/2,cz+thick/2))
                    self.assertEqual(clear,i==f)
