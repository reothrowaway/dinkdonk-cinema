import gzip
import json
import re
import sys
from pathlib import Path
directory=Path(sys.argv[1])
def require(ok,message):
    if not ok:
        print(message)
        sys.exit(1)
windows=json.loads((directory/'windows.json').read_text())
require(len(windows)==9,'Incomplete window set')
for marker,w in windows.items():
    require(not w.get('dataLossOccurred') and 0<w['frames'] and w['ms']<1850,marker+' needs the shorter capture')
    names={end:re.compile(rb'"name"\s*:\s*"'+(marker+'-'+end).encode()+b'"') for end in ('begin','end')}
    seen=set()
    with gzip.open(directory/(marker+'.json.gz'),'rb') as f:
        tail=b''
        while chunk:=f.read(262144):
            material=tail+chunk
            seen.update(k for k,v in names.items() if v.search(material))
            tail=material[-256:]
    require(len(seen)==2, f'{marker}: missing trace markers {set(names)-seen}')
print('All nine complete trace windows verified in',directory.name)
