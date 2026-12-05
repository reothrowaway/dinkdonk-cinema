"""Store the neutral surface color of snow and slush under the moving exterior lights.

The signed, fixed-camera diffuse correction is shared by the independent lights-off
exposure and every animated RGB frame. Transparent objects have their own lighting.
"""
import json
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter

ART=Path(__file__).resolve().parent
WORK=ART/'xmas'/'canary'

def prepare(native=None):
    native=native or WORK/'benchmark/full-4k.png'
    size=(3840,2160)
    # Minimum RGB rejects saturated speculars and neon cores from the concept.
    reference=Image.open(ART/'xmas/concept-lobby03.png').convert('RGB').resize(size,Image.Resampling.LANCZOS)
    snow=np.asarray(reference).min(2).astype('float32')
    road=np.asarray(Image.open(native).convert('RGB'),dtype='float32')
    base=np.asarray(Image.fromarray(road.astype('uint8')).filter(ImageFilter.GaussianBlur(2.2)),dtype='float32')
    mask=np.asarray(Image.open(WORK/'live-receiver-mask.png').convert('L').resize(size,Image.Resampling.BILINEAR),dtype='float32')/255
    x=np.arange(size[0],dtype='float32')[None,:]/4
    y=np.arange(size[1],dtype='float32')[:,None]/4
    v=(y+50-.5*x)/30
    u=(2*x-900)/60+v
    mask*=np.clip((v-9.15)/.36,0,1)*np.clip((14.10-v)/.18,0,1)
    for left,right in ((.2,1.8),(7.4,7.9),(9.,10.)):
        clearance=(u>=left)&(u<=right)&(v>=10.05)&(v<=10.85)
        mask[clearance]=0
    # Only the amber/neutral fallback substrate under the original registered
    # receiver mask. Keep colored light and visible geometry in the actual capture.
    mask*=np.clip((base[:,:,0]-base[:,:,2]+2)/25,0,1)
    diffuse=np.minimum(np.asarray(reference,dtype='float32'),snow[:,:,None]*1.3+18)
    # Anchor the diffuse adjustment to a real unlit exposure. Actual phase-zero
    # spill and subsequent changes then remain in the physical signal.
    def small(path):
        return np.asarray(Image.open(path).convert('RGB').resize(size,Image.Resampling.BILINEAR),dtype='float32')
    local_light=small(WORK/'loop/phase-00.png')-small(WORK/'off/lights-off.png')
    base-=local_light
    bias=np.rint((diffuse-base)*mask[:,:,None]).clip(-127,127).astype('int8')
    path=WORK/'winter-receiver-bias.png'
    Image.fromarray((bias.astype('int16')+128).astype('uint8')).save(path)
    load_bias.cache_clear()
    return path

@lru_cache(maxsize=24)
def load_bias(size,rect):
    with Image.open(WORK/'winter-receiver-bias.png') as image:
        if rect:
            x,y,w,h=rect
            image=image.crop((2*x,2*y,2*(x+w),2*(y+h)))
        if image.size!=size:image=image.resize(size,Image.Resampling.BOX)
        return np.asarray(image,dtype='int16')-128

@lru_cache(maxsize=1)
def review05_bias():
    # Store only the two narrow signed corrections. Rebuild a shared camera-grid
    # plane in memory so an overlapping street or door slice gets identical values.
    plane=np.zeros((2160,3840,3),dtype=np.int16)
    with np.load(ART/'xmas/fixes05/receiver-deltas.npz') as data:
        for key,(x,y) in [('street',(0,488)),('tree',(1180,665))]:
            delta=data[key];h,w=delta.shape[:2]
            plane[y*2:y*2+h,x*2:x*2+w]=delta
    return plane

def corrected(im,rect=None,*,review05=False):
    raw=im.convert('RGB')
    bias=load_bias(raw.size,tuple(rect) if rect else None)
    arr=(np.asarray(raw,dtype='int16')+bias).clip(0,255)
    if review05:
        delta=review05_bias()
        if rect:
            x,y,w,h=rect
            delta=delta[2*y:2*(y+h),2*x:2*(x+w)]
        if delta.shape[:2]!=raw.size[::-1]:
            delta=np.stack([np.asarray(Image.fromarray(delta[:,:,i].astype('float32')).resize(
                raw.size,Image.Resampling.BOX)) for i in range(3)],axis=2).round().astype('int16')
        arr=(arr+delta).clip(0,255)
    return Image.fromarray(arr.astype('uint8'))

if __name__=='__main__':
    prepare()
    src=Image.open(WORK/'benchmark/full-4k.png')
    finished=corrected(src)
    finished.save(WORK/'benchmark/registered-4k.png')
    layers=json.loads((WORK/'new-layers.json').read_bytes())
    proof=finished.convert('RGBA')
    for layer in layers:
        dx,dy=layer.get('review_offset',(0,0))
        x=layer['x']+dx;y=layer['y']+dy
        proof.alpha_composite(Image.open(ART/'out10x'/layer['file_2x']).convert('RGBA'),(2*x,2*y))
    proof.resize((1280,720),Image.Resampling.LANCZOS).convert('RGB').save(WORK/'lobby-proposed-tree.jpg',quality=96,subsampling=0)
