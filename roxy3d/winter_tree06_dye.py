"""Sample the approved concept's needle pigment, excluding lamps, ribbons and baubles."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter
ART=Path(__file__).resolve().parent
def prepare():
    im=np.asarray(Image.open(ART/'xmas/concept-lobby03.png').convert('RGB').resize((1920,1080)),dtype=float)
    y,x=np.indices((352,224));t=y/351
    sy=np.rint(716+204*t).astype(int);sx=np.rint(1285+(x/223-.5)*(9+129*t)).astype(int)
    patch=im[sy,sx];r,g,b=patch.transpose(2,0,1)
    weights=(g>.89*r)&(b<g*1.10)&(g>16)&(r<130)&(g<150)
    def blur(a):
        return np.asarray(Image.fromarray(np.uint8(a)).filter(ImageFilter.GaussianBlur(6)),dtype=float)
    w=blur(255*weights)/255
    blend=blur(patch*weights[:,:,None])/np.maximum(w[:,:,None],.01)
    blend=np.where(w[:,:,None]>.09,blend,[42,64,33])
    dye=np.where(weights[:,:,None],patch,blend)
    dye=np.clip(dye*[.79,1.04,.83]+[3,7,3],[9,21,10],[83,116,76]).astype('uint8')
    dest=ART/'xmas/tree06/spruce-dye.png';dest.parent.mkdir(exist_ok=True,parents=True);Image.fromarray(dye).save(dest)
if __name__=='__main__':prepare()
