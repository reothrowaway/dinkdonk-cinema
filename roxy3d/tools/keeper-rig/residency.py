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
                    entries={}
                    more=kernel.Process32FirstW(snapshot,ct.byref(entry))
                    while more:
                        if entry.exe.lower() in targets:
                            entries[entry.pid]=(entry.exe.lower(),entry.parent)
                        more=kernel.Process32NextW(snapshot,ct.byref(entry))
                    ids=set()
                    for label,exe in [('obs','obs64.exe'),('chat','msedge.exe'),('vlc','vlc.exe')]:
                        pid_file=args.output.parent/(label+'.pid')
                        if pid_file.is_file():
                            value=pid_file.read_text().strip()
                            if value.isdigit() and entries.get(int(value),('',0))[0]==exe:ids.add(int(value))
                    while True:
                        children={pid for pid,(name,parent) in entries.items() if parent in ids}
                        if children.issubset(ids):break
                        ids.update(children)
                    nonlocal_usage = {}
                    for pid in ids:
                        name=entries[pid][0]
                        handle = kernel.OpenProcess(0x0400, False, pid)
                        if handle:
                            try:
                                info = MemoryInfo(process=handle, adapter=adapter.adapter, group=0)
                                if gdi.D3DKMTQueryVideoMemoryInfo(ct.byref(info)) == 0:
                                    memory[f"{name[:-4]}/{pid}"] = info.usage / 1048576
                                info = MemoryInfo(process=handle, adapter=adapter.adapter, group=1)
                                if gdi.D3DKMTQueryVideoMemoryInfo(ct.byref(info)) == 0:
                                    nonlocal_usage[f"{name[:-4]}/{pid}"] = info.usage / 1048576
                            finally:
                                kernel.CloseHandle(handle)
                finally:
                    kernel.CloseHandle(snapshot)
                file.write(json.dumps({"wall": round(time.time()*1000), "MiB": memory, "nonlocalMiB": nonlocal_usage})+"\n")
                file.flush()
                if args.once:
                    break
                time.sleep(2)
    finally:
        gdi.D3DKMTCloseAdapter(ct.byref(wt.DWORD(adapter.adapter)))


if __name__ == "__main__":
    main()
