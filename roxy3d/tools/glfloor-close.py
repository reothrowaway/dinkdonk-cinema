import ctypes as c
from ctypes import wintypes as w
import sys
import os
profile = 'A37' if os.environ.get('A37') == '1' else 'A36' if os.environ.get('A36') == '1' else 'A35' if os.environ.get('A35') == '1' else 'A34'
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
        if cls.value.startswith('Qt') and 'OBS' in title.value and profile in title.value:
            windows.append(hwnd)
    return True
u.EnumWindows(inspect,0)
assert len(windows)==1, f'Expected one {profile} OBS window'
assert u.PostMessageW(windows[0],0x10,0,0)
