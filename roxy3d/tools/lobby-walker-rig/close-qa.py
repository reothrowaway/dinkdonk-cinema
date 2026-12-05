import ctypes as c
from ctypes import wintypes as w
import sys, time
pid = int(sys.argv[1])
u = c.windll.user32
windows = []
@c.WINFUNCTYPE(w.BOOL,w.HWND,w.LPARAM)
def inspect(hwnd, lp):
    p = w.DWORD()
    u.GetWindowThreadProcessId(hwnd,c.byref(p))
    if p.value == pid:
        title, cls = c.create_unicode_buffer(512), c.create_unicode_buffer(128)
        u.GetWindowTextW(hwnd,title,512)
        u.GetClassNameW(hwnd,cls,128)
        if cls.value.startswith('Qt') and 'OBS' in title.value and ('A23A' in title.value or 'A23B' in title.value):
            windows.append(hwnd)
    return True
u.EnumWindows(inspect,0)
assert len(windows)==1, 'Expected one A23 OBS window'
assert u.PostMessageW(windows[0],0x10,0,0)
