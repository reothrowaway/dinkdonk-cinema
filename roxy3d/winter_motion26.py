"""Validate and encode the complete six-second canary, screen-door sheets and CRT cycle."""
import hashlib,json,math,subprocess
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageChops
from winter_receiver26 import corrected

ART=Path(__file__).resolve().parent
WORK=ART/'xmas'/'canary'
FFMPEG=ART.parents[1]/'standby/roxy3d/qa-night/page-filters-28nov/video-tools/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe'

def rgb(path):
    with Image.open(path) as im:return np.array(im.convert('RGB'))

def clip(path,frames,fps):
    frames=iter(frames);first=np.ascontiguousarray(next(frames),dtype=np.uint8);h,w=first.shape[:2]
    args=[str(FFMPEG),'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}',
          '-r',str(fps),'-i','-','-an','-vcodec','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p',
          '-vf','pad=ceil(iw/2)*2:ceil(ih/2)*2','-movflags','+faststart',str(path)]
    with subprocess.Popen(args,stdin=subprocess.PIPE) as proc:
        proc.stdin.write(first.tobytes())
        for frame in frames:proc.stdin.write(np.ascontiguousarray(frame,dtype='uint8').tobytes())
        proc.stdin.close()
        if proc.wait():raise RuntimeError('video encoder failed')

def flash(frames):
    data=np.asarray(frames,dtype=np.int16)
    d=np.diff(data,axis=0)
    return {'largest_whole_frame_brightness_step_8bit':float(np.max(np.abs(d.mean((1,2,3))))),
            'peak_fraction_with_channel_step_over_51':float(((abs(d).max(3)>51).mean((1,2))).max()),
            'identical_steps':int((abs(d).max((1,2,3))==0).sum())}

def assemble(output=WORK,remote=None):
    output.mkdir(exist_ok=True,parents=True)
    def files(mode):return remote if remote is not None else WORK/mode
    captures=files('loop')
    frames=np.array([np.array(corrected(Image.open(captures/f'phase-{i:02d}.png'))) for i in range(49)])
    tv=np.array([rgb(captures/f'tv-{i:02d}.png') for i in range(49)])
    off=np.array(corrected(Image.open(files('off')/'lights-off.png')))
    base=np.minimum(frames[:-1].min(0),off)
    add=frames[:-1]-base
    assert np.array_equal(base[None]+add,frames[:-1])
    assert np.array_equal(base+(off-base),off)
    Image.fromarray(base).save(output/'temporal-minimum.png')
    clip(output/'lobby-loop.mp4',(frames[i%48] for i in range(144)),24)
    clip(output/'tv-yule.mp4',(np.array(Image.fromarray(tv[i%48]).resize((136,180),Image.Resampling.NEAREST)) for i in range(144)),24)
    delta=frames[0].astype('int16')-off
    stats={'origin':'RunPod' if remote is not None else 'local RTX 3050 recovery','fps':24,'video_frames':144,'unique_phases':48,
           'minimum_includes_emission_off':True,
           'different_lobby_frames':len(set(hashlib.sha256(a).digest() for a in frames[:-1])),
           'different_tv_frames':len(set(hashlib.sha256(a).digest() for a in tv[:-1])),
           'max_lobby_seam':int(abs(frames[0].astype('int16')-frames[-1]).max()),
           'max_tv_seam':int(abs(tv[0].astype('int16')-tv[-1]).max()),
           'lobby_seam_RMS_8bit':float(np.sqrt(np.mean((frames[0].astype(float)-frames[-1])**2))),
           'lobby_seam_channels_over_2':int((abs(frames[0].astype('int16')-frames[-1])>2).sum()),
           'exact_minimum_plus_additive':True,'phase0_vs_off_pixels_over_4':int((abs(delta).max(2)>4).sum()),
           'lobby':flash(frames),'tv':flash(tv)}
    assert stats['different_lobby_frames']>24 and stats['different_tv_frames']>24 and stats['phase0_vs_off_pixels_over_4']>0
    # Keep the isolated maximum visible in the report. Compare an actual endpoint
    # against phase zero across the full crop; a single dither code is not motion.
    assert stats['lobby_seam_RMS_8bit']<.5 and stats['max_lobby_seam']<=4 and stats['max_tv_seam']<=2
    assert stats['lobby']['peak_fraction_with_channel_step_over_51']<.25
    m=json.loads((ART/'out10t/manifest.json').read_bytes())
    # Inspect all inherited additive sheets for a full original period, including the three six-second chases.
    inherited={};tiles=[]
    for e in m['prop_loops']:
        tex=rgb(ART/'out10t'/e['file']);w,h=e['frame_width'],e['frame_height']
        sheet=tex.reshape(e['rows'],h,e['columns'],w,3).transpose(0,2,1,3,4).reshape(-1,h,w,3)[:e['frames']]
        inherited[e['name']]={'frames':len(sheet),'fps':e['fps'],'unique':len({hashlib.sha256(a.tobytes()).digest() for a in sheet}),
                              'peak_8bit':int(sheet.max())}
        if e['frames']>1:tiles.append((e,sheet))
    stats['inherited_prop_sheets']=inherited
    def light_board(f):
        image=Image.new('RGB',(800,480),(18,18,24));draw=ImageDraw.Draw(image)
        for i,(e,sheet) in enumerate(tiles):
            x=(i%4)*200;y=(i//4)*160
            draw.text((x+4,y+2),e['name'],fill='white')
            tile=Image.fromarray(sheet[math.floor(f*e['fps']/24)%len(sheet)])
            tile.thumbnail((192,134));image.paste(tile,(x+4,y+21))
        return np.asarray(image)
    clip(output/'prop-chases.mp4',(light_board(f) for f in range(144)),24)
    doorlist=m['door_anims']+[m['restroom']['door_anim']]+[s['door_anim'] for s in m['restroom']['stalls']]
    stats['door_sheets']={}
    boards=[]
    for e in doorlist:
        rect=tuple(e[k] for k in ('x','y','w','h'))
        poses=[corrected(Image.open(files('doors')/(e['id']+'-%02d.png'%i)),rect) for i in range(6)]
        pixels=[np.array(p) for p in poses]
        order=[min(i,15-i,5) for i in range(16)]
        seq=[pixels[i] for i in order]
        stats['door_sheets'][e['id']]={'states':len(set(hashlib.sha256(a).digest() for a in pixels)),
                                  'frames':16,'fps':18,'closed_matches_return':np.array_equal(seq[0],seq[-1])}
        boards.append((e['id'],[poses[i] for i in order]))
    montages=[]
    for i in range(16):
        canvas=Image.new('RGB',(800,360),(24,24,28));draw=ImageDraw.Draw(canvas)
        for j,(name,poses) in enumerate(boards):
            im=poses[i].copy();im.thumbnail((150,140))
            origin=(j%5*160,j//5*180);canvas.paste(im,(origin[0],origin[1]+24));draw.text(origin,name,fill='white')
        montages.append(np.array(canvas))
    clip(output/'doors.mp4',montages,18)
    stats['street']={}
    for e in m['street_states']['overlays']:
        name=e['name'];rect=tuple(e[k] for k in ('x','y','w','h'))
        a=np.array(corrected(Image.open(files('street')/(name+'-base.png')),rect))
        b=np.array(corrected(Image.open(files('street')/(name+'.png')),rect))
        d=np.abs(a.astype('int16')-b).max(2)
        stats['street'][name]={'pixels_over_4':int((d>4).sum()),'max_delta':int(d.max())}
    (output/'motion.json').write_text(json.dumps(stats,indent=2))
    print(json.dumps({k:v for k,v in stats.items() if k not in ('inherited_prop_sheets','street','door_sheets')}))
if __name__=='__main__':
    import sys
    if sys.argv[1:]==['--replacement']:assemble(ART/'xmas/tree04/cloud',WORK/'result')
    elif not sys.argv[1:]:assemble()
    else:raise SystemExit('Use --replacement for the returned cloud exposures.')
