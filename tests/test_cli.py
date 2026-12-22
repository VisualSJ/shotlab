import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest

import shotlab


class ShotTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.source = self.root / "demo.sl"
        self.scene = "scene set\nbox hero 0 1 0 1 2 1\nshot pan set\n"
        self.opening = "key 0 0 1 8 0 1 0 40 0\n"

    def test_interpolation_and_hold(self):
        self.source.write_text(self.scene + self.opening + "key 4 2 1 8 2 1 0 40 10\n")
        q = shotlab.load(self.source)[1]["pan"]
        self.assertEqual(shotlab.evaluate(q, 2, 8)[:6], [1, 1, 8, 1, 1, 0])
        self.assertEqual(shotlab.evaluate(q, 7, 8)[-1], 10)

    def test_bad_input(self):
        for text in ("", self.scene, self.scene + self.opening * 2,
                     self.scene + self.opening.replace("40", "nan"),
                     self.scene.replace("pan", "../pan") + self.opening):
            with self.subTest(text=text), self.assertRaises(ValueError):
                self.source.write_text(text)
                shotlab.load(self.source)

    def test_cli_render_and_frame_reuse(self):
        self.source.write_text(self.scene + self.opening)
        dest = self.root / "preview"
        subprocess.run([sys.executable, "shotlab.py", str(self.source), str(dest),
                        "--frames", "2"], check=True)
        meta = json.loads((dest / "meta.json").read_text())
        self.assertEqual(len(meta["pan"]["frames"]), 2)
        for ext, color in [(".png", 2), (".id.png", 0)]:
            data = (dest / ("pan_00" + ext)).read_bytes()
            self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
            self.assertEqual(struct.unpack(">IIBB", data[16:26]), (480, 270, 8, color))
            self.assertEqual(data, (dest / ("pan_01" + ext)).read_bytes())
