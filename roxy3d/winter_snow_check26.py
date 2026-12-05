"""Exercise the QA page's snow fragment shader offscreen against the rendered winter maps."""
import hashlib,json,re,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from winter_motion26 import clip
from winter_receiver26 import corrected
ART=Path(__file__).resolve().parent
WORK=ART/'xmas'/'canary'
sys.path.insert(0,str(WORK/'gl-tools'))
import moderngl

def check():
    page=(ART.parent/'lobby-qa.html').read_text(encoding='utf-8')
    source=re.search(r'const SNOW2_FS = `(.*?)`;',page,re.S).group(1)
    frag='#version 330\nout vec4 result;\n'+source.replace('precision highp float;','').replace('texture2D(','texture(').replace('gl_FragColor','result')
    vert='#version 330\nin vec2 pos;void main(){gl_Position=vec4(pos,0,1);}'
    ctx=moderngl.create_standalone_context(require=330)
    prog=ctx.program(vertex_shader=vert,fragment_shader=frag)
    vao=ctx.simple_vertex_array(prog,ctx.buffer(np.float32([[-1,-1],[3,-1],[-1,3]]).tobytes()),'pos')
    size=(1920,1080)
    fb=ctx.simple_framebuffer(size,components=4);fb.use()
    maps=WORK/'mist'
    h=np.asarray(Image.open(maps/'height.png').convert('L'))
    catch=Image.open(maps/'catch.png').convert('L');light=Image.open(maps/'light.png').convert('RGB')
    def quarter(im):return np.asarray(im.resize((480,270)).filter(ImageFilter.GaussianBlur(18)),dtype=float)
    fill=Image.fromarray(np.uint8(np.clip(quarter(light)/np.maximum(quarter(catch)[:,:,None]/255,.04),0,255))).resize(size,Image.Resampling.BILINEAR)
    lit=Image.composite(light,fill,catch.point(lambda a:min(255,3*a)))
    def poly(uv):
        mask=Image.new('1',size)
        ImageDraw.Draw(mask).polygon([(round(900+60*(u-v)),round(350+30*(u+v)-z)) for u,v,z in uv],fill=1)
        return np.asarray(mask)
    wall=170
    room=poly([(0,9.05,wall),(0,0,wall),(13,0,wall),(13,9.05,wall)])
    side=poly([(13,-.6,wall),(15.6,-.6,wall),(15.6,-.6,0),(15.6,9.05,0),(13,9.05,0),(13,9.05,wall)])
    dry=(room&~side)|(side&(h<60));mask=np.full((1080,1920,3),255,np.uint8);mask[dry,0]=0
    textures=[]
    for i,(name,im) in enumerate([('uM',Image.fromarray(mask)),('uL',lit),('uV',Image.new('RGB',(1,1))),('uC',catch.convert('RGB'))]):
        if name not in prog:continue
        tex=ctx.texture(im.size,3,im.tobytes());tex.repeat_x=tex.repeat_y=False
        tex.filter=(moderngl.LINEAR,moderngl.LINEAR);tex.use(i);textures.append(tex);prog[name].value=i
    prog['uRes'].value=size;prog['uGain'].value=1.;prog['uVid'].value=0.
    weights=json.loads(re.search(r'downpour: (\[[^\]]+\])',page).group(1))
    prog['uW'].value=tuple(weights[:4])
    peaks=0;worst=0.;last=None;coverage=[];means=[];motion=[]
    previews=[]
    has_layers=(WORK/'new-layers.json').is_file()
    if has_layers:
        overlay=Image.new('RGBA',size)
        for row in json.loads((WORK/'new-layers.json').read_bytes()):
            tree=row['name']=='christmas_tree'
            dst=(row['x']+(74 if tree else 0),row['y']-(34 if tree else 0))
            overlay.alpha_composite(Image.open(ART/'out10x'/row['file']).convert('RGBA'),dst)
        overlay=overlay.resize((640,360),Image.Resampling.BOX)
        plates=[]
        for i in range(48):
            room=corrected(Image.open(WORK/'loop'/f'phase-{i:02d}.png')).convert('RGBA')
            room.alpha_composite(overlay);plates.append(np.array(room.convert('RGB'),dtype=np.uint16))
    for f in range(144):
        prog['uT'].value=f/24;prog['uS'].value=f/24*weights[4]
        vao.render();a=np.frombuffer(fb.read(components=4),np.uint8).reshape(1080,1920,4)[::-1]
        peaks=max(peaks,int(a[dry].max()));coverage.append(float((a[:,:,3][~dry]>3).mean()))
        sampled=a[::4,::4,:3].astype('int16');means.append(float(sampled.mean()))
        if has_layers:
            snow=np.asarray(Image.fromarray(a[:,:,:3]).resize((640,360),Image.Resampling.BOX))
            previews.append(np.minimum(255,plates[f%48]+snow).astype('uint8'))
        if last is not None:
            diff=np.abs(last-sampled);motion.append(float(diff.mean()));worst=max(worst,float((diff.max(2)>51).mean()))
        last=sampled
    data={'frames':144,'fps':24,'shader_sha256':hashlib.sha256(source.encode()).hexdigest(),'renderer':ctx.info['GL_RENDERER'],
          'dry_pixels':int(dry.sum()),'peak_in_dry_area':peaks,'wet_region_visible_fraction':[min(coverage),max(coverage)],
          'mean_step_range_8bit':[min(motion),max(motion)],'largest_mean_brightness_step':float(max(abs(np.diff(means)))),
          'max_fraction_above_51_step':worst}
    (WORK/'snow-check.json').write_text(json.dumps(data,indent=2));print(data)
    if peaks or min(coverage)<=0 or min(motion)<=0 or worst>=.25:raise ValueError('Snow motion or holdout failed')
    if previews:clip(WORK/'snow-proposed-tree.mp4',previews,24)
if __name__=='__main__':check()
