"""Share two OptiX contexts on the 24 GiB production card and release them at process exit."""
import fcntl
import os
import time
from pathlib import Path

def acquire():
    folder=Path(__file__).resolve().parent/'gpu-lanes'
    folder.mkdir(exist_ok=True)
    pid=str(os.getpid())
    while True:
        with (folder/'lock').open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            for path in folder.glob('active-*'):
                if not Path('/proc',path.name.split('-')[1]).exists():path.unlink(missing_ok=True)
            active=folder/('active-'+pid)
            if active.exists():return
            if len(list(folder.glob('active-*')))<2:
                active.touch()
                return
        time.sleep(2)

if __name__=='__main__':acquire()
