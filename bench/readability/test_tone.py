import tempfile, unittest
from pathlib import Path
import tones

class ToneTest(unittest.TestCase):
    def test_conflicting_groups(self):
        with self.assertRaises(ValueError):
            tones.expand({'x':(100,40),'y':(120,60)},{'x':['z'],'y':['z']},['z'])
    def test_override(self):
        self.assertEqual(tones.expand({'lead':(130,70),'head':(145,90)}, {'lead':['head','torso']},['head','torso']),{'head':(145,90),'torso':(130,70)})
    def test_range(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'s.sl'
            for bad in ['tone x 300 40','tone y nan 70','tone x 90 110','tone x 100 60\ntone x 100 60']:
                p.write_text(bad)
                with self.assertRaises(ValueError):tones.load(p)
