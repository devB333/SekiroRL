"""Stop a training run or a runner from outside, the way Ctrl+C in its window would.

Usage (Windows Python, any shell):

    python tools\\stop_run.py <pid of the python process>

Sends Ctrl+C to the console the process is attached to, so the trainer saves
`last.zip`, writes its `end` row ("interrupted") and releases the inputs. The
game window stays in front. No memory of any process is touched.

Send it during a fight, not during a reset: a reset caught inside the idol
menu leaves the menu open, and backing out of it has never run on the game.
A new row in `resets.jsonl` (trainer) or a "Fight running" line (runner)
marks the start of a fight. Used on 2026-12-05 on a trainer started in a
PowerShell window and on a runner started from a bash shell.
"""
import ctypes
import sys
import time
from ctypes import wintypes as W

kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
kernel32.FreeConsole.restype = W.BOOL
kernel32.AttachConsole.argtypes = [W.DWORD]
kernel32.AttachConsole.restype = W.BOOL
kernel32.SetConsoleCtrlHandler.argtypes = [ctypes.c_void_p, W.BOOL]
kernel32.SetConsoleCtrlHandler.restype = W.BOOL
kernel32.GenerateConsoleCtrlEvent.argtypes = [W.DWORD, W.DWORD]
kernel32.GenerateConsoleCtrlEvent.restype = W.BOOL

pid = int(sys.argv[1])
kernel32.FreeConsole()
if not kernel32.AttachConsole(pid):
    sys.stdout.write(f"AttachConsole failed: error {ctypes.get_last_error()}\n")
    sys.exit(1)
kernel32.SetConsoleCtrlHandler(None, True)      # this helper ignores the Ctrl+C itself
sent = kernel32.GenerateConsoleCtrlEvent(0, 0)  # CTRL_C_EVENT to the whole console
error = ctypes.get_last_error()
time.sleep(1.0)
kernel32.FreeConsole()
sys.stdout.write("sent\n" if sent else f"GenerateConsoleCtrlEvent failed: error {error}\n")
sys.exit(0 if sent else 1)
