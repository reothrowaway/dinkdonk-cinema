"""Phone-readable review sheets made from one room exposure and the delivered sprites."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps

ART=Path(__file__).resolve().parent
OUT=ART/'xmas/rev09'
TARGET=Image.open(ART/'xmas/feedback/user-concept-6dec.png').convert('RGB')
OLD=Image.open(ART/'xmas/fixes08/lobby-fixes08.png').convert('RGB')
NEW=Image.open(OUT/'lobby09.png').convert('RGB')
FONT=Path('C:/Windows/Fonts')
def font(size,bold=False):return ImageFont.truetype(str(FONT/('segoeuib.ttf' if bold else 'segoeui.ttf')),size)
BOXES={
 'nutcracker':('Corridor nutcrackers',(687,193,910,392)),
 'train':('Tree train and parcels',(754,543,927,657)),
 'roof':('Rooftop sleigh party',(992,0,1241,150)),
 'snowman':('Street snowman',(300,468,457,639)),
 'icicle':('Window-ledge icicles',(24,171,221,324)),
 'globe':('Box-office snow globe',(499,349,591,418)),
 'stars':('Corridor stars and snowflakes',(673,147,1089,389)),
 'baubles':('Concession ornaments',(622,302,1004,494))}
def fit(im,w,h):return ImageOps.contain(im,(w,h),Image.Resampling.LANCZOS)
def card(key,title,box,render=NEW,suffix='09',show_atlas=True):
    big=key=='lobby'
    w=960;h=510 if big else 406;bar=55;top=122
    screen=Image.new('RGB',(w,top+3*(h+bar)+20),'#171b20')
    d=ImageDraw.Draw(screen);d.text((24,23),title,font=font(34,True),fill='#f4e3b9')
    ref=TARGET if big else TARGET.crop(tuple(round(a*(TARGET.width/1280 if i%2==0 else TARGET.height/720)) for i,a in enumerate(box)))
    ref=fit(ref,153,80);screen.paste(ref,(w-20-ref.width,9))
    d.text((w-178,89),'Viewer reference',font=font(16),fill='#e8dccb')
    concept=Image.open(OUT/('concept-'+key+'09.png')).convert('RGB')
    for i,(label,panel) in enumerate(zip(['1. Revision 08','2. ImageGen draft','3. Blender render'],[OLD.crop(box),concept,render.crop(box)])):
        y=top+i*(h+bar)
        d.text((26,y+6),label,font=font(29,True),fill='#ffefdb')
        if i==2 and show_atlas and key in ('train','snowman','roof','icicle'):
            # These are actual animation cells additional to the room crop.
            im=fit(panel,w-30,h-106)
            screen.paste(im,((w-im.width)//2,y+bar+(h-106-im.height)//2))
            import json
            data=json.loads((OUT/'sprite-contract.json').read_bytes())['files']
            ids={'train':[('train-engine-02',0),('train-coach-03',0),('train-caboose-04',0)],
                 'snowman':[('snowman-intact',0),('snowman-hit',5),('snowman-flat',0)],
                 'roof':[('reindeer',3),('santa-out',2),('santa-rummage',4)],
                 'icicle':[('icicle-1',0),('icicle-3',0),('shatter',4)]}[key]
            for j,(name,frame) in enumerate(ids):
                e=data[name];a=Image.open(OUT/e['file_2x']).convert('RGBA')
                cw,ch=2*e['w'],2*e['h'];col=frame%e.get('columns',1);row=frame//e.get('columns',1)
                tile=a.crop((cw*col,ch*row,cw*(col+1),ch*(row+1)));tile=tile.crop(tile.getchannel('A').getbbox())
                tile=fit(tile,190,92);screen.paste(tile,(w//2+(j-1)*180-tile.width//2,y+bar+h-99),tile)
        else:
            im=fit(panel,w-24,h-8);screen.paste(im,((w-im.width)//2,y+bar+(h-im.height)//2))
    dest=('compare-lobby' if big else 'compare-item-'+key)+suffix+'.jpg'
    screen.save(OUT/dest,quality=94,subsampling=0)
if __name__=='__main__':
    card('lobby','Christmas lobby',(0,0,1280,720))
    for k,(t,b) in BOXES.items():card(k,t,b)
