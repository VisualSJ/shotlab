import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from shotlab import load,evaluate
from takes import parse,sample

class Tests(unittest.TestCase):
    def setUp(self):
        self.shots=load('bench/dsl/shots.sl')[1]
        self.pose=evaluate(self.shots['M05'],0,24)

    def test_absolute_and_relative(self):
        for i in range(24):
            self.assertEqual(sample(self.pose,{'world_x':[-1.25,2.75]},i,24),
                             sample(self.pose,{'truck':[.75,4.75]},i,24))

    def test_reject_conflict(self):
        with TemporaryDirectory() as directory:
            path=Path(directory)/'invalid.sl'
            for commands in ['world_x 2 3\ntruck 0 1','zoom 1.2\nlocksize','range 3 24','dolly nan','range 4 4']:
                path.write_text('take M05\n'+commands)
                with self.assertRaises(ValueError): parse(path,self.shots,24)

    def test_random_access(self):
        for k,v in parse('bench/edit/dsl/revision.sl',self.shots,24).items():
            pose=evaluate(self.shots[k],0,24)
            f=lambda i:sample(pose,v,i,24)
            self.assertEqual([f(i) for i in range(24)],[f(i) for i in range(23,-1,-1)][::-1])
            self.assertEqual(pose,evaluate(self.shots[k],0,24))
            if k=='M01':self.assertEqual(f(17),f(23))
            if k=='M07':self.assertEqual(f(0),f(4))
