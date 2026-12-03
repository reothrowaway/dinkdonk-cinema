"""Read the QA renderer's compositor CPU clock and process working sets by ID."""
import ctypes as c
from ctypes import wintypes as w
import json
import sys

kernel = c.WinDLL("kernel32", use_last_error=True)
psapi = c.WinDLL("psapi", use_last_error=True)
for f in (kernel.OpenThread, kernel.OpenProcess):
    f.argtypes = [w.DWORD, w.BOOL, w.DWORD]
    f.restype = w.HANDLE
kernel.CloseHandle.argtypes = [w.HANDLE]
kernel.GetThreadTimes.argtypes = [w.HANDLE] + [c.POINTER(w.FILETIME)] * 4

class Memory(c.Structure):
    _fields_ = [("cb", w.DWORD), ("faults", w.DWORD)] + [
        (name, c.c_size_t) for name in ("peak", "working", "a", "b", "c", "d", "e", "f")]

psapi.GetProcessMemoryInfo.argtypes = [w.HANDLE, c.POINTER(Memory), w.DWORD]
for line in sys.stdin:
    tid, pids = json.loads(line)
    handle = kernel.OpenThread(0x0800, False, tid)
    times = [w.FILETIME() for _ in range(4)]
    if not handle or not kernel.GetThreadTimes(handle, *map(c.byref, times)):
        raise c.WinError()
    kernel.CloseHandle(handle)
    cpu = sum((t.dwHighDateTime << 32) + t.dwLowDateTime for t in times[2:]) / 10000
    working = 0
    for pid in pids:
        handle = kernel.OpenProcess(0x1000 | 0x10, False, pid)
        mem = Memory()
        mem.cb = c.sizeof(mem)
        if not handle or not psapi.GetProcessMemoryInfo(handle, c.byref(mem), mem.cb):
            raise c.WinError()
        kernel.CloseHandle(handle)
        working += mem.working
    print(json.dumps([cpu, working]), flush=True)
