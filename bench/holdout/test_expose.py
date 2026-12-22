import json,unittest,tempfile
from pathlib import Path
from stage import load_stage
from reveal import track

root=Path(__file__).parent
class Exposure(unittest.TestCase):
    def test_stage(self):
        depth,tracks,at=load_stage(root/'example.json',root/'dsl/program.sl',144)
        self.assertEqual(len(tracks['A']),144)
        self.assertEqual(at(143)['actor0'],at(0)['actor0'])
        self.assertAlmostEqual(at(143)['lead0'][2]-at(0)['lead0'][2],-2)
        for xs in tracks.values():
            self.assertTrue(all(0<=b-a<=.12 for a,b in zip(xs,xs[1:])))
    def test_reject_unsupported_motion(self):
        doc=json.loads((root/'example.json').read_text())
        doc['translate']['wall']=[1,0,0]
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'moving.json'
            path.write_text(json.dumps(doc))
            with self.assertRaisesRegex(ValueError,'moving target'):
                load_stage(path,root/'dsl/program.sl',144)
    def test_exposure_validation(self):
        for args in [(0,8),(.5,0),(.5,100),(.5,7.2)]:
            with self.assertRaises(ValueError):
                track(-1,2,[8]*144,40,([[0,1,-4,.4,2,.4]],[-1,1,0,2,3,.2],80),args)
