"""Sample Windows CPU clocks for named QA threads until the controller closes stdin."""
import ctypes
from ctypes import wintypes
import json
import pathlib
import sys
import threading
import time


kernel = ctypes.WinDLL("kernel32", use_last_error=True)
kernel.OpenThread.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
kernel.OpenThread.restype = wintypes.HANDLE
kernel.OpenProcess.argtypes = kernel.OpenThread.argtypes
kernel.OpenProcess.restype = wintypes.HANDLE
clock_args = [wintypes.HANDLE] + [ctypes.POINTER(wintypes.FILETIME)] * 4
kernel.GetThreadTimes.argtypes = clock_args
kernel.GetProcessTimes.argtypes = clock_args
kernel.CloseHandle.argtypes = [wintypes.HANDLE]


def cpu_ms(handle, clock):
    a, b, k, u = (wintypes.FILETIME() for _ in range(4))
    if clock(handle, *map(ctypes.byref, (a, b, k, u))):
        return sum((t.dwHighDateTime << 32) + t.dwLowDateTime for t in (k, u)) / 10000
    return None


def watch_input(stop):
    sys.stdin.buffer.read(1)
    stop.set()


if __name__ == "__main__":
    source, output = map(pathlib.Path, sys.argv[1:])
    names = json.loads(source.read_text(encoding="utf-8-sig"))
    handles = {}
    stop = threading.Event()
    threading.Thread(target=watch_input, args=(stop,), daemon=True).start()
    try:
        for key, name in names.items():
            if name not in ("CrGpuMain", "CrRendererMain", "Compositor", "VizCompositorThread", "libobs: graphics thread"):
                continue
            pid, tid = map(int, key.split("/"))
            h = kernel.OpenThread(0x0800, False, tid)
            if h:
                handles[key] = (h, kernel.GetThreadTimes)
            if name == "CrGpuMain":
                h = kernel.OpenProcess(0x1000, False, pid)
                if h:
                    handles[str(pid)] = (h, kernel.GetProcessTimes)
        with output.open("x", encoding="utf-8") as file:
            print("ready", flush=True)
            while not stop.is_set():
                start = time.time_ns() / 1e6
                clocks = {k: cpu_ms(h, f) for k, (h, f) in handles.items()}
                file.write(json.dumps([start, clocks], separators=(',', ':')) + "\n")
                file.flush()
                stop.wait(.015)
    finally:
        for h, _ in handles.values():
            kernel.CloseHandle(h)
