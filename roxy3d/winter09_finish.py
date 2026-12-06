"""Camera-registered winter grade and a single deterministic exterior weather exposure."""
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from winter_receiver26 import corrected

ART=Path(__file__).resolve().parent
OUT=ART/'xmas/rev09'
SIZE=(1280,720)
Y=np.array([.2126,.7152,.0722])
def polygon(points,blur=0):
    m=Image.new('L',SIZE);ImageDraw.Draw(m).polygon(points,fill=255)
    return np.asarray(m.filter(ImageFilter.GaussianBlur(blur)),dtype=float)/255
def mix(a,b,mask):
    return a+(b-a)*mask[:,:,None]
def grade(im,rect=(0,0,1920,1080),subject=False):
    a=np.asarray(im.convert('RGB'),dtype=float)
    y,x=np.indices(a.shape[:2]);r,g,b=a.transpose(2,0,1)
    x=(rect[0]+(x+.5)*rect[2]/im.width)/1.5
    y=(rect[1]+(y+.5)*rect[3]/im.height)/1.5
    room=polygon([(238,252),(602,70),(1279,399),(1279,504),(1034,557),(850,652),(758,679),(244,420)],2)
    snow=polygon([(457,419),(493,397),(530,386),(716,478),(720,499),(674,530),(470,444)],2)
    shelter=polygon([(190,358),(220,335),(244,335),(365,392),(326,421),(192,379)],2)
    room*=(1-snow)*(1-shelter)
    room=room[np.clip(y.astype(int),0,719),np.clip(x.astype(int),0,1279)]
    # Teal and violet spill in the legacy grade becomes tungsten illumination.
    # Mask by surface and chroma to preserve readable cyan on the sign above the roof.
    l=a@Y
    cool=np.clip(np.maximum(b-r*.89,b-g*.92)/32,0,1)
    amber=l[:,:,None]*np.array([1.32,1.015,.71])+np.array([4,1,0])
    a=mix(a,amber,room*cool*.78)
    lifted=255*(1-np.exp(-a*np.array([1.32,1.13,.91])/250))
    a=mix(a,lifted+np.clip(a-110,0,145)*.53,room*.63)
    # Match the viewer's darker red carpet and preserve cream-colored lamp cores.
    a=mix(a,255*np.power(np.clip(a/255,0,1),[1.32,1.20,1.06]),room*.90)
    if subject:return Image.fromarray(np.uint8(np.clip(a,0,255)))
    # Light spilling out of the three glass bays, brightest close to the facade.
    v=(1.5*y+100-.75*x)/60
    spread=np.exp(-((v-9.83)/.64)**2)*np.clip((x-280)/150,0,1)*np.clip((798-x)/100,0,1)
    a=mix(a,a*np.array([1.20,1.08,.88])+np.array([19,8,1]),spread*.89)
    road=np.clip((v-10.48)/.12,0,1)*np.clip((13.73-v)/.17,0,1)
    l=a@Y
    # Keep narrow amber pools directly beneath existing lamps. Neutralize other colored ruts.
    warm=np.clip((a[:,:,0]-a[:,:,2]-8)/38,0,1)*np.clip((a[:,:,1]-a[:,:,2])/28,0,1)
    pools=np.maximum.reduce([np.exp(-((x-c)/35)**2) for c in (38,390,592)])
    neutral=(l*.84+2)[:,:,None]*np.array([.93,.98,1.055])
    a=mix(a,neutral,road*(.92-.62*warm*pools))
    return Image.fromarray(np.uint8(np.clip(a,0,255)))
def flakes(im, light_image=None, t=1.625):
    # Sample the page's cell/hash equation at t=1.625. Limit the single review
    # exposure to outside air. Art layers and sprites never receive this pass.
    w,h=im.size
    yy,xx=np.indices((h,w),dtype=float);xx=(xx+.5)*1920/w;yy=(yy+.5)*1080/h
    def hash2(x,y):
        x=np.mod(x*123.34,1);y=np.mod(y*456.21,1)
        z=x*(x+45.32)+y*(y+45.32)
        return np.mod((x+z)*(y+z),1)
    out=np.zeros((h,w))
    for cs,speed,drift,size,prob,seed,weight,offset in [(9,175,.22,.95,.32,1,.55,0),(15,235,.28,1.35,.33,2,.8,3),(12,205,.25,1.1,.26,5,.65,7),(36,330,.34,2.5,.20,3,.95,0),(26,290,.30,2,.17,4,.85,11)]:
        px=xx+offset+t*speed*drift;py=yy+offset-t*speed
        cx=np.floor(px/cs)+seed;cy=np.floor(py/cs)+seed
        def noise(d):return hash2(cx+d,cy+d)
        phase=noise(3.9)*6.2832
        u=(.32+.36*noise(1.3))*cs+np.sin(t*(.7+.8*noise(5.1))+phase)*cs*.14
        v=(.32+.36*noise(2.7))*cs+np.cos(t*(.5+.6*noise(6.3))+phase)*cs*.05
        s=size*(.65+.7*noise(4.2));d=np.hypot(np.mod(px,cs)-u,np.mod(py,cs)-v)
        f=np.clip((s-d)/(.75*s),0,1)
        out+=(noise(0)<prob)*f*f*(3-2*f)*(.55+.45*noise(9))*weight
    dry=polygon([(235,250),(605,63),(1279,396),(1279,502),(1010,570),(760,677),(235,411)],1)
    if im.size!=SIZE:
        dry=np.asarray(Image.fromarray(dry.astype(np.float32)).resize(im.size,Image.Resampling.BOX))
    if light_image is None:
        light_image=Image.open(ART/'out10x/light.png')
    light=np.asarray(light_image.convert('RGB').resize(im.size),dtype=float)/255
    col=np.array([.78,.82,.90])*.34+light*1.6
    a=np.asarray(im,dtype=float)+np.clip(out*(1-dry),0,1)[:,:,None]*col*78
    return Image.fromarray(np.uint8(np.clip(a,0,255)))
def main():
    raw=Image.open(OUT/'beauty.png')
    matte=Image.open(OUT/'subjects.png').getchannel('A')
    clean=grade(corrected(raw,review08=True))
    # Soft near-contact footprints share the page actors' ground anchors.
    y,x=np.indices((720,1280))
    arr=np.array(clean,dtype=float)
    for cx,cy,sx,sy,gain in [(376,559.62,13,4.4,.34),(1036,73,11,3.8,.22),(1073,81,11,3.8,.22),(1170,120,7,3,.18),(1143,112,18,4,.16)]:
        arr*=1-gain*np.exp(-((x-cx)/sx)**2-((y-cy)/sy)**2)[:,:,None]
    clean=Image.composite(grade(raw,subject=True),Image.fromarray(np.uint8(arr)),matte)
    flakes(clean).save(OUT/'lobby09.png')
if __name__=='__main__':main()
