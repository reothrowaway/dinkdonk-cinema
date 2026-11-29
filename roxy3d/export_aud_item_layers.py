"""Assemble the two room-light exposures without producing a room still."""
import hashlib
import itertools
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.dont_write_bytecode=True
import build_items_d01 as art  # invoke with --assemble

pack=art.ROOT/'out10taud';pack.mkdir(exist_ok=True)
source=art.ROOT/'qa-night/items-d-production'
art.LAYERS=pack
masters={}
states=['lit','dark']
for state in states:
    master=Image.new('RGBA',(art.W*art.COLS*art.SS,art.H*art.ROWS*art.SS))
    for i,name in enumerate(art.NAMES[:-1]):
        with Image.open(source/state/(name+'.png')) as tile:
            assert tile.size==(art.W*art.SS,art.H*art.SS) and tile.getchannel('A').getbbox(),name
            master.paste(tile,(i%art.COLS*tile.width,i//art.COLS*tile.height))
    masters[state]=master
groups,_=art.build_layers(masters,phone_states=states)
for name,rect in [('port-body',[535,402,50,49]),('port-on',[535,402,50,49]),('beam',[535,138,958,477])]:
    w,h=rect[2:]
    groups[name]=dict(cell=[w,h],columns=1,rows=2,column_names=[name],row_names=states,rect=rect,
                      blend='source-over' if name=='port-body' else 'plus-lighter')
    for scale,suffix in [(1,''),(2,'@2x')]:
        sheet=Image.new('RGBA',(scale*w,scale*h*2))
        for row,state in enumerate(states):
            im=Image.open(source/state/(name+'.png')).convert('RGBA')
            assert im.size==(2*w,2*h)
            if name!='port-body':
                # Film RGB stays live. A neutral alpha mask stores the measured
                # emitted energy. Reserve headroom for the existing film cue.
                a=np.asarray(im).astype(float)
                energy=a[:,:,:3].mean(axis=2)*a[:,:,3]/255
                if name=='beam':
                    energy=np.maximum(energy-1,0)*.72
                    assert np.percentile(energy,99)>4 and energy[0,0]<1
                mask=Image.fromarray(np.uint8(np.clip(energy,0,255)))
                im=Image.new('RGBA',im.size,'white');im.putalpha(mask)
            sheet.paste(im.resize((scale*w,scale*h),Image.Resampling.LANCZOS),(0,row*scale*h))
        sheet.save(pack/(name+suffix+'.png'))

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def write(path,doc):
    path.write_bytes((json.dumps(doc,indent=2)+'\n').encode())

files={}
for name,spec in groups.items():
    for scale,key,suffix in [(1,'file',''),(2,'file_2x','@2x')]:
        filename=name+suffix+'.png';spec[key]=filename
        with Image.open(pack/filename) as im:
            w,h=spec['cell']
            assert im.size==(w*scale*spec['columns'],h*scale*spec['rows'])
            for row in range(spec['rows']):
                for col in range(spec['columns']):
                    box=(col*w*scale,row*h*scale,(col+1)*w*scale,(row+1)*h*scale)
                    assert im.crop(box).getchannel('A').getbbox(),(name,row,col)
        files[filename]=digest(pack/filename)
for k in (1,2):
    # The independent D02 review specified about half brightness for both
    # transmissive filters. Sample the interior, clear of the paper and rim.
    lenses = []
    for row in (0, 1):
        rgba = np.asarray(art.read_cell(groups, 'glasses', 0, row, k))
        lenses.append([np.median(rgba[12*k:18*k, x*k:(x+13)*k, channel])
                       for x, channel in [(10, 1), (47, 0)]])
    ratio = np.array(lenses[1]) / lenses[0]
    assert np.all((ratio > .44) & (ratio < .56)), (k, ratio)
    for row in (0,1):
        tiles=[art.read_cell(groups,'vendor',i,row,k) for i in range(7)]
        stocks={art.stack([tiles[0],*[tiles[i+1] for i,b in enumerate(bits) if b],tiles[6]]).tobytes()
                for bits in itertools.product([0,1],repeat=5)}
        assert len(stocks)==32
        tray,stock,lip=[art.read_cell(groups,'ices',i,row,k) for i in range(3)]
        assert art.stack([tray,stock,lip]).tobytes()!=art.stack([tray,lip]).tobytes()
write(pack/'manifest.json',dict(version=1,draft='15',stage=[1920,1080],states=['up04','down04'],sheets=groups,
     placements=dict(phone=dict(parent='walker body',screen_center=[14.5,16.2]),
                     glasses=dict(parent='emote',left=.17,top=.24,width=.66),
                     litter=dict(parent='world',anchor=[.5,.62],depth='depthZ(u,v,z)'),
                     vendor=dict(parent='walker body',stock_columns=[1,2,3,4,5]),
                     ices=dict(parent='walker body',stock_column=1,handoff=[29,22]),
                     serving=dict(parent='world',anchor=[19,29.3],depth='max(usher,guest)+1')),
     port=dict(uvz=[7.1,14.9,580],screen='cinema_layout_15.screen.corners_1920x1080',tint='live film RGB',beam_switch='beam')))
files['manifest.json']=digest(pack/'manifest.json')
write(pack/'checksums.json',files)
dest=Path(__file__).resolve().parent/'out10taud';dest.mkdir(exist_ok=True)
for filename in [*files,'checksums.json']:
    if dest.resolve() != pack.resolve():
        shutil.copyfile(pack/filename,dest/filename)
    expected = files.get(filename) or digest(pack/filename)
    assert digest(dest/filename) == digest(pack/filename) == expected, filename
print(len(groups),'pairs;',len(files),'SHA-256 entries;',digest(pack/'checksums.json'))
