"""Stream the native camera exposures through the reviewed receiver and light-loop checks."""
import hashlib
import json
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image

from winter_motion26 import FFMPEG, flash
from winter_pack26 import ART, WORK, RAW, MAIN, LANCZOS, load, read, save, write_pair
from winter_receiver26 import corrected

SHAPE=(2160,3840,3)
COUNT=49
CACHE=WORK/'native-cache'
NAMES=('minimum','running-minimum','maximum','off')
Y=np.array([.2126,.7152,.0722])


_resident=None

def load_native_rgb():
    # Keep one read-only series in RAM when there is limited staging disk.
    global _resident
    CACHE.mkdir(parents=True,exist_ok=True)
    data=np.empty((COUNT,*SHAPE),np.uint8)
    for i in range(COUNT):
        f=read(RAW/('phase-%02d.png'%i))
        if f.size!=(3840,2160):raise ValueError(f.size)
        data[i]=np.asarray(f)
    running=np.min(data[:48],axis=0);maximum=np.max(data[:48],axis=0);off=np.asarray(read(RAW/'lights-off.png'))
    for name,value in zip(NAMES,(np.minimum(running,off),running,maximum,off)):
        Image.fromarray(value).save(CACHE/(name+'.png'),compress_level=2)
    data.flags.writeable=False
    _resident=data

def frames(mode='r'):
    if _resident is not None:return _resident
    return np.memmap(CACHE/'phases.bin',mode=mode,dtype=np.uint8,shape=(COUNT,*SHAPE))


def frame(name):
    return np.asarray(read(CACHE/(name+'.png')))


def register():
    import shutil
    CACHE.mkdir(parents=True,exist_ok=True)
    file=CACHE/'phases.bin'
    if not file.exists() and shutil.disk_usage(WORK).free<11*1024**3+COUNT*np.prod(SHAPE)+420*1024**2:
        raise RuntimeError('Native cache would cross disk floor')
    data=frames('r+' if file.is_file() else 'w+')
    stamps=load(CACHE/'registered.json') if (CACHE/'registered.json').exists() else {}
    for i in range(COUNT):
        f=RAW/('phase-%02d.png'%i)
        if not f.is_file():continue
        digest=hashlib.sha256(f.read_bytes()).hexdigest()
        if stamps.get(str(i))==digest:continue
        im=corrected(read(f),review08=True)
        if im.size!=(3840,2160):raise ValueError((f,im.size))
        data[i]=np.asarray(im)
        data.flush();stamps[str(i)]=digest;save(CACHE/'registered.json',stamps)
    if len(stamps)!=COUNT:return False
    running=data[0].copy();maximum=running.copy()
    for i in range(1,48):
        np.minimum(running,data[i],out=running);np.maximum(maximum,data[i],out=maximum)
    off=np.asarray(corrected(read(RAW/'lights-off.png'),review08=True))
    for name,value in zip(NAMES,(np.minimum(running,off),running,maximum,off)):
        Image.fromarray(value).save(CACHE/(name+'.png'),compress_level=2)
    return True


def tv_contract(m):
    props=load(ART/'out10tps/props.json')
    quad=props['tv']['screen_quad']
    transform=tuple(2*v for i in (0,3,2,1) for v in quad[i])
    source=frames();cells=[]
    for frame_index in range(49):
        im=Image.fromarray(source[frame_index])
        cells.append(im.transform((64,48),Image.Transform.QUAD,transform,Image.Resampling.BICUBIC))
    for scale,w,h in [(2,64,48),(1,32,24)]:
        sheet=Image.new('RGB',(8*w,6*h))
        for i,cell in enumerate(cells[:48]):
            sheet.paste(cell if scale==2 else cell.resize((w,h),LANCZOS),((i%8)*w,(i//8)*h))
        suffix='@2x' if scale==2 else ''
        sheet.save(MAIN/('tv_yule'+suffix+'.png'))
    m['tv_yule']={'format':'png-spritesheet','file':'tv_yule.png','file_2x':'tv_yule@2x.png',
                  'frames':48,'columns':8,'rows':6,'fps':24,'frame_width':32,'frame_height':24,
                  'frame_order':'row-major','loop_seconds':2,'screen_quad':quad,
                  'screen_quad_order':['TL','TR','BR','BL'],'clock':'master-6s','phase_offset':0}
    return np.array([np.asarray(c) for c in cells])


def motion(tv):
    source=frames();mn=frame('minimum');off=frame('off')
    unique=set();small=[];large_steps=[];max_steps=[];replay=True
    previous=source[47]
    for i in range(48):
        rgb=source[i];unique.add(hashlib.sha256(rgb).digest())
        changes=np.abs(rgb.astype(np.int16)-previous)
        large_steps.append(float(np.mean(changes.max(axis=2)>51)))
        max_steps.append(float((rgb.astype(np.int16)-previous).mean((0,1))@Y))
        replay &= bool(np.all(rgb>=mn) and np.array_equal(mn+(rgb-mn),rgb))
        small.append(np.asarray(Image.fromarray(rgb).resize((160,90),Image.Resampling.BOX)))
        previous=rgb
    seam=np.abs(source[0].astype(np.int16)-source[48])
    tvseam=np.abs(tv[0].astype(np.int16)-tv[-1])
    stats={'native_unique_phases':len(unique),'tv_unique_phases':len({hashlib.sha256(i).digest() for i in tv[:-1]}),
           'minimum_plus_unsigned_delta_exact':replay,'off_reconstructs':bool(np.all(off>=mn) and np.array_equal(mn+(off-mn),off)),
           'emission_off_changed_pixels':int((abs(source[0].astype(np.int16)-off).max(2)>4).sum()),
           'native_seam_rms':float(np.sqrt(np.mean(np.square(seam,dtype=np.float32)))),
           'native_seam_max':int(seam.max()),'native_seam_p999':float(np.percentile(seam,99.9)),
           'native_large_step_fraction_peak':max(large_steps),'native_mean_luma_step_peak':max(map(abs,max_steps)),
           'tv_seam_max':int(tvseam.max()),'tv':flash(tv),'lobby':flash(np.array(small+[small[0]]))}
    if (len(unique)!=48 or stats['tv_unique_phases']!=48 or not replay or not stats['off_reconstructs'] or
            stats['native_seam_rms']>=.5 or stats['native_seam_max']>4 or stats['tv_seam_max']>2 or
            max(large_steps)>=.25 or stats['tv']['peak_fraction_with_channel_step_over_51']>=.25):
        save(WORK/'motion.json',stats);raise ValueError(stats)
    save(WORK/'motion.json',stats)
    return stats


def encode_cycle(path, sequence, size):
    width,height=size;single=WORK/(path.stem+'-cycle.webm')
    command=[str(FFMPEG),'-nostdin','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24',
             '-video_size',f'{width}x{height}','-framerate','24','-i','pipe:0','-an','-threads','4',
             '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709',
             '-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-c:v','libvpx-vp9',
             '-row-mt','1','-tile-columns','2','-deadline','realtime','-cpu-used','6','-b:v','0','-crf','9',
             '-g','48','-lag-in-frames','0',str(single)]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as proc:
        for value in sequence:proc.stdin.write(np.ascontiguousarray(value,dtype=np.uint8).tobytes())
        proc.stdin.close()
        if proc.wait():raise RuntimeError('VP9 encode failed')
    subprocess.run([str(FFMPEG),'-nostdin','-hide_banner','-loglevel','error','-y','-stream_loop','2','-i',str(single),
                    '-map','0:v:0','-frames:v','144','-c','copy',str(path)],check=True)
    single.unlink()


if __name__=='__main__':print('Native exposure series complete:',register())
