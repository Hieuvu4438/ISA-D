"""Launch Visual Paradigm CE 18.0 with the isolated workspace and keep it alive."""
import subprocess
import time
from pathlib import Path
from pywinauto import Desktop
import pyautogui as p
import pyperclip

WORK = Path(r"D:\PROJECTS\ISA-D\tieuluan\automation\vp-v6-work")
WORKSPACE = r"D:\PROJECTS\ISA-D\tieuluan\automation\vp-workspace"
VP_EXE = r"D:\Visual Paradigm\Visual Paradigm CE 18.0\bin\Visual Paradigm.exe"

(WORK / "plugin-loaded.txt").unlink(missing_ok=True)
(WORK / "job.tsv").unlink(missing_ok=True)
(WORK / "done.txt").unlink(missing_ok=True)
(WORK / "error.txt").unlink(missing_ok=True)

proc = subprocess.Popen([VP_EXE])
print(f"Started Visual Paradigm PID={proc.pid}", flush=True)

for _ in range(30):
    time.sleep(1)
    ws = [w for w in Desktop(backend="win32").windows() if w.process_id() == proc.pid and w.rectangle().width() > 0]
    for w in ws:
        if w.window_text() == "Visual Paradigm CE":
            w.set_focus()
            p.press("enter")
            time.sleep(0.5)
    launchers = [w for w in ws if w.window_text() == "Workspace Launcher"]
    if launchers:
        d = launchers[0]
        d.set_focus()
        r = d.rectangle()
        p.click(r.left + 240, r.top + 138)
        p.hotkey("ctrl", "a")
        pyperclip.copy(WORKSPACE)
        p.hotkey("ctrl", "v")
        time.sleep(0.3)
        p.click(r.left + 282, r.top + 243)
        print("Confirmed Workspace Launcher", flush=True)
        break

for _ in range(45):
    if (WORK / "plugin-loaded.txt").exists():
        print("READY:", (WORK / "plugin-loaded.txt").read_text(encoding="utf-8").strip(), flush=True)
        break
    time.sleep(1)

proc.wait()
print(f"Visual Paradigm exited with code {proc.returncode}", flush=True)
