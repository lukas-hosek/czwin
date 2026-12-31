#!/usr/bin/env python3
"""Type through the engine in a private IBus daemon; the live session is untouched."""
import atexit, os, pathlib, re, subprocess, sys, tempfile, time, unittest
ROOT = pathlib.Path(__file__).resolve().parent.parent

if "CZWIN_TEST" not in os.environ:
    with tempfile.TemporaryDirectory() as d:
        xml = (ROOT / "src/czwin.xml").read_text()
        os.mkdir(d + "/component"); os.mkdir(d + "/run", 0o700)
        pathlib.Path(d, "component/czwin.xml").write_text(
            xml.replace("/usr/libexec/czwin-engine", str(ROOT / "src/czwin-engine")))
        env = {k: v for k, v in os.environ.items() if not k.startswith(("IBUS_", "DBUS_"))}
        env |= dict(CZWIN_TEST="1", HOME=d, XDG_CONFIG_HOME=d + "/config", XDG_CACHE_HOME=d + "/cache",
                    XDG_RUNTIME_DIR=d + "/run", IBUS_COMPONENT_PATH=d + "/component",
                    GSETTINGS_BACKEND="memory", GIO_USE_VFS="local")
        sys.exit(subprocess.run(["dbus-run-session", "--", sys.executable, __file__], env=env, timeout=60).returncode)

import gi
gi.require_version("IBus", "1.0")
from gi.repository import GLib, IBus

daemon = subprocess.Popen(["ibus-daemon", "--panel=disable", "--config=disable",
    "--emoji-extension=disable"], stderr=subprocess.DEVNULL)
atexit.register(lambda: (daemon.terminate(), daemon.wait()))
busdir = pathlib.Path(os.environ["XDG_CONFIG_HOME"], "ibus/bus")
end = time.time() + 5
while not any("IBUS_ADDRESS=" in f.read_text() for f in busdir.glob("*")):
    assert time.time() < end, "ibus-daemon did not start"
    time.sleep(0.05)
IBus.init()
bus = IBus.Bus.new()
assert bus.is_connected()


def spin(ms=8):
    loop = GLib.MainLoop(); GLib.timeout_add(ms, loop.quit); loop.run()


ctx = bus.create_input_context("test")
ctx.set_capabilities(9)  # preedit text + focus
out, preedit = [], [""]
ctx.connect("commit-text", lambda c, t: out.append(t.get_text()))
ctx.connect("update-preedit-text", lambda c, t, p, v: preedit.__setitem__(0, t.get_text() if v else ""))
ctx.connect("hide-preedit-text", lambda c: preedit.__setitem__(0, ""))
ctx.focus_in()
assert bus.set_global_engine("czwin-ibus")
spin(300)
assert ctx.get_engine().get_name() == "czwin-ibus"


def typed(*keys):
    """What an application receives; [Key] is a key it gets to handle itself."""
    ctx.reset(); spin(); out.clear()
    for k in keys:
        *mods, name = k.split("+")
        state = sum({"Ctrl": 4, "Alt": 8, "Super": 64, "Caps": 2, "AltGr": 128}[m] for m in mods)
        v = IBus.keyval_from_name(name)
        used = ctx.process_key_event(v, 0, state); spin()
        if not used: out.append(f"[{k}]")
        ctx.process_key_event(v, 0, state | 1 << 30)
    return "".join(out)


D = {"=": "dead_acute", "+": "dead_caron"}


class Test(unittest.TestCase):
    def test_every_character(self):
        text = (ROOT / "CZWin.klc").read_text("utf-16")
        n = 0
        for m in re.finditer(r"^DEADKEY\s+(\w+)\s*\n(.*?)(?=^DEADKEY|^KEYNAME)", text, re.M | re.S):
            dead = chr(int(m[1], 16))
            table = {chr(int(a, 16)): chr(int(b, 16)) for a, b in re.findall(r"^(\w{4})\t(\w{4})", m[2], re.M)}
            n += len(table)
            for c in [chr(i) for i in range(32, 127)] + list("ěščřžýáíéúůĚŠČŘŽÝÁÍÉÚŮ–°ας"):
                with self.subTest(dead=dead, char=c):
                    name = IBus.keyval_name(IBus.unicode_to_keyval(c))
                    self.assertEqual(typed(D[dead], name), table.get(c, dead + c))
        self.assertEqual(n, 30)

    def test_dead_after_dead(self):
        a, c = D.values()
        for keys, want in {(a, a): "==", (c, a): "+=", (a, c): "=+", (c, c): "++",
                           (a, a, a, "a"): "==á", (a, a, a, a): "===="}.items():
            self.assertEqual(typed(*keys), want)

    def test_other_keys_still_work(self):
        for k in "Return KP_Enter Tab ISO_Left_Tab Left Right Up Down Home End Prior Next Delete Escape F5 Ctrl+s Alt+f Super+e".split():
            for d, name in D.items():
                self.assertEqual(typed(name, k), f"{d}[{k}]")

    def test_misc(self):
        a = D["="]
        self.assertEqual(typed(a, "BackSpace", "x"), "[x]")
        self.assertEqual(typed(a, "Shift_L", "E"), "[Shift_L]É")
        self.assertEqual(typed(a, "ISO_Level3_Shift", "AltGr+bracketleft"), "[ISO_Level3_Shift]=[")
        self.assertEqual(typed(a, "Caps+A"), "Á")
        self.assertEqual(typed(a, "KP_5"), "=5")
        self.assertEqual(typed("a", "Return", "Ctrl+c"), "[a][Return][Ctrl+c]")

    def test_waiting_character_is_shown_then_cleared(self):
        typed(D["="]); self.assertEqual(preedit[0], "=")
        typed(D["="], "a"); self.assertEqual(preedit[0], "")


unittest.main()
