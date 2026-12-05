"""Unwrap an unobstructed native patch of the approved bus-shelter powder along the marquee."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter
ART=Path(__file__).resolve().parent
def prepare():
    im=Image.open(ART/'xmas/canary/benchmark/registered-4k.png').convert('RGB')
    # The patch lies between the rear rail and the rolled front of the shelter, clear of the fare board.
    source=np.asarray(im,dtype=float);y,x=np.indices((320,1536))
    s=x/1535;t=y/319
    phase=s*4.33+.028*np.sin(9*s+2.7*t)+.018*np.sin(s*17-t)
    ping=1-np.abs(phase%2-1)
    sx=778+132*ping
    sy=1099+.475*(sx-800)+t*(90+4*np.sin(s*10)) + 3*np.sin(14*s+1.6*t)
    ix=sx.astype(int);iy=sy.astype(int);dx=(sx-ix)[:,:,None];dy=(sy-iy)[:,:,None]
    sample=(1-dy)*((1-dx)*source[iy,ix]+dx*source[iy,ix+1])+dy*((1-dx)*source[iy+1,ix]+dx*source[iy+1,ix+1])
    smooth=np.asarray(Image.fromarray(np.uint8(sample)).filter(ImageFilter.GaussianBlur(6)),dtype=float)
    # Keep real drift relief, without baking the shelter's physical amber bulbs onto the roof.
    lumin=(sample-np.median(sample,axis=(0,1)))@np.array([.30,.53,.17])
    relief=(sample-smooth)@np.array([.35,.49,.16])
    levels=np.clip(lumin*1.14+relief*.30,-54,45)
    out=np.array([173,151,178])+levels[:,:,None]*[1.02,1.00,1.06]
    Image.fromarray(np.uint8(out.clip(0,255))).save(ART/'xmas/fixes07/powder07.png')
if __name__=='__main__':prepare()
