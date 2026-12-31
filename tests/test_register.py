#!/usr/bin/env python3
"""Register and unregister on copies of the system's layout lists."""
import pathlib, re, shutil, subprocess, tempfile, unittest
ROOT = pathlib.Path(__file__).resolve().parent.parent
FILES = "evdev.xml", "base.xml", "evdev.lst", "base.lst"


class Test(unittest.TestCase):
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            for f in FILES: shutil.copy("/usr/share/X11/xkb/rules/" + f, d)
            run = lambda c: subprocess.run([ROOT / "src/czwin-register", c, d], check=True)
            read = lambda: {f: (d / f).read_bytes() for f in FILES}
            run("remove"); clean = read()  # the package may be installed already
            run("add"); once = read()
            for f in FILES: self.assertEqual(once[f].count(b"CZ - Wintermute"), 1)
            run("add"); self.assertEqual(read(), once)
            run("remove"); self.assertEqual(read(), clean)
            self.assertEqual(sorted(p.name for p in d.iterdir()), sorted(FILES))

    def test_ids_differ(self):
        # Cinnamon's Add dialog hides an IBus engine whose id equals an XKB layout id
        engine = re.search(r"<engine>\s*<name>(.*?)</name>", (ROOT / "src/czwin.xml").read_text())[1]
        layout = re.search(r"<name>(.*?)</name>", (ROOT / "src/czwin-register").read_text())[1]
        self.assertNotEqual(engine, layout)
        self.assertIn(f'add_engine("{engine}"', (ROOT / "src/czwin-engine").read_text())


if __name__ == "__main__": unittest.main()
