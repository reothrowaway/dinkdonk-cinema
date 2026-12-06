"""Verify independent state responses before releasing the only production pod."""
import json
from pathlib import Path
import bpy
import numpy as np
root=Path(__file__).resolve().parent/'result'
def pixels(path):
    im=bpy.data.images.load(str(path),check_existing=False)
    a=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(a);bpy.data.images.remove(im)
    return a
tests={}
for after,before in [('props/tv_glow','props/tv-off'),('props/tube_pink','props/tubes-off'),('props/tube_teal','props/tube_pink'),
                     ('poll/hold-1','poll/pose16-1'),('poll/pose01-1','poll/pose16-1'),('poll/beam2-1','poll/off-1')]:
    a=pixels(root/(after+'.png'));b=pixels(root/(before+'.png'));d=np.abs(a-b)
    tests[after]=float(d.max())
    assert d.max()>4/255 and np.count_nonzero(d>4/255)>=8,(after,tests)
for n in ('registered/xmas_tree','registered/corridor_standee_1','registered/corridor_standee_2','festoon'):
    a=pixels(root/(n+'.png')).reshape(-1,4)[:,3]
    assert a.max()>.9 and a.min()<.01,n
# Certify every moving screen pose before giving up access to the renderer.
screen={}
for scale in (1,2):
    prior=None
    for name in [f'pose{i:02}' for i in range(1,17)]+['hold']:
        px=pixels(root/'poll'/f'{name}-{scale}.png').reshape(288*scale,252*scale,4)
        alpha=px[:,:,3]
        assert alpha.max()>.9 and all(edge.max()==0 for edge in (alpha[0],alpha[-1],alpha[:,0],alpha[:,-1])),(name,scale)
        if prior is not None:assert np.max(np.abs(px-prior))>.003,(name,scale)
        prior=px
    screen[str(scale)]=17
tests['verified_screen_poses']=screen
(root/'native-state-check.json').write_text(json.dumps(tests,indent=2))
