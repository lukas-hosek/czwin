#!/usr/bin/env python3
"""Compare src/symbols/czwin with CZWin.klc and with the stock US layout."""
import ctypes, os, pathlib, re, tempfile, unittest
ROOT = pathlib.Path(__file__).resolve().parent.parent
SYS = "/usr/share/X11/xkb"
X = ctypes.CDLL("libxkbcommon.so.0")
for f in "context_new keymap_new_from_names state_new".split():
    getattr(X, "xkb_" + f).restype = ctypes.c_void_p
X.xkb_context_new.argtypes = [ctypes.c_int]
X.xkb_context_include_path_append.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
X.xkb_keymap_new_from_names.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int]
X.xkb_state_new.argtypes = [ctypes.c_void_p]
X.xkb_state_update_key.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_int]
X.xkb_state_key_get_one_sym.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
X.xkb_keysym_to_utf32.argtypes = [ctypes.c_uint32]
X.xkb_keysym_to_utf32.restype = ctypes.c_uint32


class Names(ctypes.Structure):
    _fields_ = [(n, ctypes.c_char_p) for n in "rules model layout variant options".split()]


SHIFT, CAPS, ALTGR = 50, 66, 108  # evdev keycodes
DEAD = {0xFE51: "=@", 0xFE5A: "+@"}


class Layout:
    def __init__(self, name):
        self.tmp = tempfile.TemporaryDirectory()
        os.mkdir(self.tmp.name + "/symbols")
        os.symlink(ROOT / "src/symbols/czwin", self.tmp.name + "/symbols/czwin")
        ctx = X.xkb_context_new(1)
        for p in (self.tmp.name, SYS):
            assert X.xkb_context_include_path_append(ctx, p.encode())
        n = Names(b"evdev", b"pc105", name.encode(), b"", b"")
        self.map = X.xkb_keymap_new_from_names(ctx, ctypes.byref(n), 0)
        assert self.map, "layout does not compile"

    def char(self, key, *mods):
        st = X.xkb_state_new(self.map)
        for m in mods:
            X.xkb_state_update_key(st, m, 1)
            if m == CAPS: X.xkb_state_update_key(st, m, 0)
        s = X.xkb_state_key_get_one_sym(st, key)
        return DEAD.get(s) or (chr(X.xkb_keysym_to_utf32(s)) if s else "")


def klc():
    text = (ROOT / "CZWin.klc").read_text("utf-16")
    def ch(v):
        if v == "-1": return ""
        if len(v) == 1: return v
        return chr(int(v[:4], 16)) + v[4:]
    for m in re.finditer(r"^([0-9a-f]{2})\t+(\w+)\t+(\d)\t+(.*?)\t+//", text, re.M):
        cols = m[4].split()
        yield int(m[1], 16) + 8, m[2], [ch(c) for c in (cols[0], cols[1], cols[3], cols[4])]


class Test(unittest.TestCase):
    cz, us = Layout("czwin"), Layout("us")

    def test_every_key_matches_klc(self):
        n = 0
        for key, name, want in klc():
            if name == "DECIMAL": continue
            n += 1
            for mods, w in zip([(), (SHIFT,), (ALTGR,), (ALTGR, SHIFT)], want):
                with self.subTest(key=name, mods=mods):
                    got = self.cz.char(key, *mods)
                    if w == "" and ALTGR in mods:
                        # Unused on Windows. Linux ignores AltGr here, which is harmless.
                        self.assertIn(got, ("", self.cz.char(key), self.cz.char(key, SHIFT)))
                    else:
                        self.assertEqual(got, w)
        self.assertEqual(n, 49)

    def test_decimal(self):
        self.assertEqual(self.cz.char(91, 77), ".")  # with NumLock

    def test_caps(self):
        for key, name, (low, up, *_ ) in klc():
            if name == "DECIMAL" or low.endswith("@"): continue
            with self.subTest(key=name):
                self.assertEqual(self.cz.char(key, CAPS), low.upper())

    def test_us_punctuation_positions(self):
        diff = {}
        for key, name, _ in klc():
            for mods in ((), (SHIFT,)):
                a, b = self.us.char(key, *mods), self.cz.char(key, *mods)
                if a != b[:1]: diff[name, bool(mods)] = b
        self.assertEqual(diff, {**{(str(d), False): c for d, c in zip("234567890", "ěščřžýáíé")},
            ("OEM_4", False): "ú", ("OEM_6", False): "–", ("OEM_1", False): "ů", ("OEM_3", False): ";",
            ("OEM_102", False): "\\", ("OEM_102", True): "|"})


if __name__ == "__main__": unittest.main()
