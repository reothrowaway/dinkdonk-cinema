"""Sample Windows local video-memory usage per process on the selected adapter."""
import argparse
import ctypes as ct
from ctypes import wintypes as wt
import json
import pathlib
import time


class OpenAdapter(ct.Structure):
    _fields_ = [("luid", ct.c_int64), ("adapter", wt.DWORD)]


class MemoryInfo(ct.Structure):
    _fields_ = [("process", wt.HANDLE), ("adapter", wt.DWORD), ("group", wt.DWORD),
                ("budget", ct.c_uint64), ("usage", ct.c_uint64), ("reservation", ct.c_uint64),
                ("available", ct.c_uint64), ("physical", wt.DWORD)]


class ProcessEntry(ct.Structure):
    _fields_ = [("size", wt.DWORD), ("usage", wt.DWORD), ("pid", wt.DWORD),
                ("heap", ct.c_size_t), ("module", wt.DWORD), ("threads", wt.DWORD),
                ("parent", wt.DWORD), ("priority", wt.LONG), ("flags", wt.DWORD),
                ("exe", wt.WCHAR * 260)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("luid", type=int)
    parser.add_argument("output", type=pathlib.Path)
    parser.add_argument("--once", action="store_true")
    args = parser.parse_args()
    kernel, gdi = ct.windll.kernel32, ct.windll.gdi32
    kernel.CreateToolhelp32Snapshot.restype = wt.HANDLE
    kernel.OpenProcess.restype = wt.HANDLE
    kernel.CloseHandle.argtypes = [wt.HANDLE]
    kernel.Process32FirstW.argtypes = kernel.Process32NextW.argtypes = [wt.HANDLE, ct.POINTER(ProcessEntry)]
    adapter = OpenAdapter(luid=args.luid)
    if gdi.D3DKMTOpenAdapterFromLuid(ct.byref(adapter)):
        raise OSError("Could not open RTX adapter")
    targets = {"obs64.exe", "obs-browser-page.exe", "vlc.exe", "msedge.exe"}
    try:
        with args.output.open("a", encoding="utf-8") as file:
            while True:
                snapshot = kernel.CreateToolhelp32Snapshot(2, 0)
                if snapshot == wt.HANDLE(-1).value:
                    raise ct.WinError()
                memory = {}
                try:
                    entry = ProcessEntry(size=ct.sizeof(ProcessEntry))
                    more = kernel.Process32FirstW(snapshot, ct.byref(entry))
                    while more:
                        if entry.exe.lower() in targets:
                            handle = kernel.OpenProcess(0x0400, False, entry.pid)
                            if handle:
                                try:
                                    info = MemoryInfo(process=handle, adapter=adapter.adapter, group=0)
                                    if gdi.D3DKMTQueryVideoMemoryInfo(ct.byref(info)) == 0:
                                        memory[f"{entry.exe[:-4]}/{entry.pid}"] = info.usage / 1048576
                                finally:
                                    kernel.CloseHandle(handle)
                        more = kernel.Process32NextW(snapshot, ct.byref(entry))
                finally:
                    kernel.CloseHandle(snapshot)
                file.write(json.dumps({"wall": round(time.time()*1000), "MiB": memory})+"\n")
                file.flush()
                if args.once:
                    break
                time.sleep(2)
    finally:
        gdi.D3DKMTCloseAdapter(ct.byref(wt.DWORD(adapter.adapter)))


if __name__ == "__main__":
    main()
