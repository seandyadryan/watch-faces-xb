"""Capture the Android companion on dedicated API 30+ Android Studio emulators."""
import argparse
import re
import subprocess
import time
from pathlib import Path
from xml.etree import ElementTree

COMPANION = "com.deploydulupulangnanti.xbwatchfaces"
ACTIVITY = f"{COMPANION}/{COMPANION}.companion.MainActivity"

PROFILES = {
    "phone": ("1080x1920", "440", ("volt", "ice", "ambient", "setup")),
    "fold-unfolded-square": ("1600x1600", "260", ("volt",)),
    "fold-unfolded-landscape": ("1920x1440", "300", ("ice",)),
    "fold-cover": ("1200x1920", "440", ("volt",)),
    "desktop": ("1920x1080", "240", ("volt", "ice", "ambient", "setup")),
    "tablet-7": ("1920x1080", "260", ("volt", "ember", "ambient", "setup")),
    "tablet-10": ("2560x1440", "260", ("volt", "mono", "ambient", "setup")),
}


def capture(adb, profile, output):
    def command(*args, binary=False):
        return subprocess.check_output([*adb, *args], text=not binary, encoding=None if binary else "utf-8")

    def screen():
        status = command("shell", "uiautomator", "dump", "/sdcard/xb-window.xml")
        if "UI hierchary dumped" not in status and "UI hierarchy dumped" not in status:
            return ElementTree.Element("unavailable")
        return ElementTree.fromstring(command("exec-out", "cat", "/sdcard/xb-window.xml"))

    def tap(label):
        for _ in range(4):
            tree = screen()
            candidates = [entry for entry in tree.iter("node")
                          if label in (entry.get("text"), entry.get("content-desc"))]
            node = max(candidates, key=lambda entry: (entry.get("content-desc") == label, entry.get("clickable") == "true"), default=None)
            if node is not None:
                x0, y0, x1, y1 = map(int, re.findall(r"\d+", node.get("bounds")))
                command("shell", "input", "tap", str((x0 + x1) // 2), str((y0 + y1) // 2))
                time.sleep(0.45)
                return
            command("shell", "input", "swipe", str(int(width) // 2), str(int(height) * 3 // 4),
                    str(int(width) // 2), str(int(height) // 3), "360")
        raise RuntimeError(f"Could not locate {label!r} on {profile}")

    size, density, scenes = PROFILES[profile]
    width, height = size.split("x")
    output.mkdir(parents=True, exist_ok=True)
    if profile.startswith("fold-"):
        posture = "fold" if profile == "fold-cover" else "unfold"
        response = command("emu", posture)
        if "KO:" in response:
            raise RuntimeError(f"Could not {posture} the device: {response.strip()}")
        time.sleep(1)
        print(f"{profile} posture: {command('shell', 'cmd', 'device_state', 'print-state').strip()}", flush=True)
    rotate_fold = profile == "fold-unfolded-landscape"
    command("shell", "wm", "user-rotation", "lock", "1" if rotate_fold else "0")
    command("shell", "wm", "size", f"{height}x{width}" if rotate_fold else size)
    command("shell", "wm", "density", density)
    command("shell", "input", "keyevent", "KEYCODE_WAKEUP")
    command("shell", "wm", "dismiss-keyguard")
    command("shell", "settings", "put", "global", "sysui_demo_allowed", "1")
    for category, options in (
        ("enter", ()),
        ("clock", ("--es", "hhmm", "1008")),
        ("battery", ("--es", "level", "72", "--es", "plugged", "false")),
        ("notifications", ("--es", "visible", "false")),
    ):
        command("shell", "am", "broadcast", "-a", "com.android.systemui.demo", "--es", "command", category, *options)

    command("shell", "am", "force-stop", COMPANION)
    result = command("shell", "am", "start", "-n", ACTIVITY)
    if "Error:" in result:
        raise RuntimeError(result)
    for _ in range(12):
        time.sleep(0.6)
        if any(node.get("text") == "Digital dial" for node in screen().iter("node")):
            break
    else:
        raise RuntimeError(f"The companion UI did not appear on {profile}")
    for scene in scenes:
        if scene == "setup":
            tap("Setup")
        elif scene == "ambient":
            tap("Always-on preview")
        elif scene != "volt":
            tap(scene.title())
        target = output / f"{profile}-{scene}.png"
        for _ in range(12):
            data = command("exec-out", "screencap", "-p", binary=True)
            if len(data) >= 40_000:
                break
            time.sleep(0.8)
        else:
            raise RuntimeError(f"{profile}-{scene} appears blank")
        target.write_bytes(data)
        print(target, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adb", default="adb")
    parser.add_argument("--serial", required=True)
    parser.add_argument("--output", type=Path, default=Path("captures"))
    parser.add_argument("profiles", nargs="+", choices=list(PROFILES))
    options = parser.parse_args()
    for name in options.profiles:
        capture([options.adb, "-s", options.serial], name, options.output)
