"""Report concept and Cycles color/structure agreement on the 1920 x 1080 stage."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

OUT=Path(__file__).resolve().parent/'xmas'
SIZE=(1920,1080)
LOBBY={
    'roofs':[[(5,80),(175,173),(438,39),(428,4),(255,2),(155,55),(85,31)],
             [(584,3),(951,2),(951,229),(861,212),(858,140)]],
    'road':[[(2,293),(487,537),(331,537),(2,374)]],
    'sidewalks':[[(5,246),(574,525),(548,539),(4,279)],
                 [(4,378),(314,535),(273,537),(4,403)]],
    'marquee':[[(353,323),(395,303),(535,369),(535,417),(493,438),(353,369)]],
    'doors':[[(568,172),(614,194),(615,269),(568,245)],
             [(671,222),(718,244),(717,317),(671,295)],
             [(763,271),(809,291),(809,363),(763,342)]],
    'tree':[[(642,346),(654,369),(679,452),(660,470),(607,463),(604,451),(619,396)]],
    'windows':[[(0,128),(144,189),(144,277),(0,201)]],
}
AUD={
    'wall':[[(131,166),(445,11),(471,21),(471,167),(131,258)]],
    'wall swags':[[(130,227),(155,189),(191,212),(230,153),(271,180),(325,115),(361,143),
                   (405,91),(454,65),(470,80),(462,161),(450,161),(448,96),(399,131),(361,176),
                   (328,147),(272,207),(236,181),(193,244),(155,215),(131,257)]],
    'stage':[[(462,165),(741,303),(773,329),(777,375),(459,217)]],
    'stage tree':[[(792,280),(802,298),(818,362),(808,374),(775,372),(773,354)]],
}


def read(path,size):
    im=Image.open(path).convert('RGB').resize(size,Image.Resampling.LANCZOS)
    rgb=np.asarray(im,dtype=float)
    y=rgb@np.array([.2126,.7152,.0722])
    return rgb,y


def blur(a):
    # Separable Gaussian moments in floating point; radius is in stream-view pixels.
    k=np.exp(-.5*(np.arange(-5,6)/1.6)**2)
    k/=k.sum()
    for axis in (0,1):
        a=np.apply_along_axis(lambda line:np.convolve(np.pad(line,5,mode='edge'),k,'valid'),axis,a)
    return a


def compare(target,render,regions,size=SIZE):
    a,x=read(target,size)
    b,y=read(render,size)
    mx,my=blur(x),blur(y)
    vx,vy=blur(x*x)-mx*mx,blur(y*y)-my*my
    cov=blur(x*y)-mx*my
    ssim=((2*mx*my+6.5025)*(2*cov+58.5225))/((mx*mx+my*my+6.5025)*(vx+vy+58.5225))
    for name,polys in regions.items():
        mask=Image.new('1',size)
        for poly in polys:
            ImageDraw.Draw(mask).polygon([(round(px*size[0]/960),round(py*size[1]/540)) for px,py in poly],fill=1)
        m=np.asarray(mask)
        yield name,round(x[m].mean(),1),round(y[m].mean(),1),round(abs(a[m]-b[m]).mean(),1),round(ssim[m].mean(),3)


if __name__=='__main__':
    for state,regions in [('lobby',LOBBY),('up',AUD),('down',AUD)]:
        room='lobby' if state=='lobby' else 'aud-'+state
        print(state,'region | concept Y | Cycles Y | RGB MAE | luma SSIM')
        for row in compare(OUT/f'concept-{state}03.png',OUT/f'draft-{room}03.png',regions):
            print(*row,sep=' | ')
