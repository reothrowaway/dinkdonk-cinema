"""Compose the job 25 placement keys around the complete fixed-camera render."""
from pathlib import Path
import math
import os

from PIL import Image, ImageDraw, ImageFont


KEY = {
    'lobby': [
        ('A', 'A · Bench end', '1.62 m tall · 36 × 128 px'),
        ('B', 'B · Ticket end', '1.36 m tall · 32 × 108 px'),
        ('life', 'Tree visits', 'Ring = stop · box = gift'),
        ('life', 'Snowball fight', 'Near walk, clear of buses'),
        ('snow', 'Snow settles', 'Roofs, caps, sills, curbs'),
        ('slush', 'Slush & wheel tracks', 'Dark traveling lanes'),
        ('dry', 'Keep dry', 'Room and covered walks'),
        ('bulbs', 'Garland & bulbs', 'Frames, counters, shops'),
        ('wreath', 'Fixed-frame wreaths', 'Doors and entrance returns'),
        ('former', 'Two former doors', 'Proposal only · west wall'),
        ('page', 'Page labels', 'Hats, signs, menu and TV'),
    ],
    'aud': [
        ('A', 'A · Stage right', '1.50 m tall · 38 × 88 px'),
        ('B', 'B · Corridor wall', '1.12 m tall · 22 × 64 px'),
        ('bulbs', 'Garland', 'Side wall and right return'),
        ('wreath', 'Wall wreaths', 'Between fixtures'),
        ('bulbs', 'Stage-edge bulbs', 'Below the keyed picture'),
        ('page', 'Staff hats', 'Usher and mop penguins'),
        ('page', 'Seated chatters', 'Cocoa and sing-along'),
        ('page', 'Pre-show slides', 'Inside the film surface'),
    ],
}
FOOT = {
    'lobby': ('Dashes trace Santa’s round trips and show tree B behind the booth. Rings mark stops and pink boxes mark gifts.',
              'Snow falls outdoors. The canopy and bus shelter catch flakes above the dry pavement.',
              'Window lights run across Café Luna, Video Rental, CABGE and the NOODLES corner bay.'),
    'aud': ('A stands beside the stage speaker. B sits between corridor posters, outside the runner.',
            'Both alternatives leave the film, the front-floor mop route and the seat aisles clear.'),
}


def lobby_guides(frame, colors):
    from build_blockout_xmas01 import make_plan, project
    draw = ImageDraw.Draw(frame)

    def dashed(a, b, color):
        length = math.dist(a,b)
        if length == 0:
            return
        for start in range(0,math.ceil(length),13):
            ends = (start/length,min(start+8,length)/length)
            points = [tuple(x+(y-x)*t for x,y in zip(a,b)) for t in ends]
            draw.line(points,fill='#273039',width=5)
            draw.line(points,fill=color,width=3)

    for name,key,kind,points,_ in make_plan('lobby')[0]:
        xy = [project('lobby',*p) for p in points]
        color = '#'+colors[key]
        if name == 'Tree B':
            base,tip = xy[:-1],xy[-1]
            for corner in [min(base),max(base)]:
                dashed(corner,tip,color)
            draw.line(base+[base[0]],fill=color,width=3)
        elif name.startswith('Santa /'):
            for a,b in zip(xy,xy[1:]):
                dashed(a,b,color)
        elif name.startswith('Gift '):
            draw.polygon(xy,fill=color,outline='#372b35',width=2)
        elif name.startswith('Chatter stop'):
            draw.line(xy+[xy[0]],fill=color,width=4)
        elif name.endswith('/ window bulbs'):
            draw.line(xy,fill=color,width=3)


def compose(room, raw, target, labels, colors):
    with Image.open(raw) as image:
        if image.size != (1920,1080):
            raise ValueError(f'Unexpected Workbench frame {image.size}')
        frame = image.convert('RGB')
    if room == 'lobby':
        lobby_guides(frame,colors)
    # Draw once on a 2x board, preserving the aspect ratio and every camera edge.
    board = Image.new('RGB',(2560,1440),'#13202b')
    board.paste(frame,(28,132))
    draw = ImageDraw.Draw(board)
    fonts = Path(os.environ['WINDIR'])/'Fonts'
    def font(n, bold=False):
        return ImageFont.truetype(str(fonts/('segoeuib.ttf' if bold else 'segoeui.ttf')),2*n)
    heading, item, sub, badge = font(27,True),font(19,True),font(16),font(16,True)
    white, muted = '#f6f7fa','#c6d2dc'
    title = 'Lobby' if room == 'lobby' else 'Auditorium'
    draw.text((28,20),title+'  /  Christmas blockout',font=heading,fill=white)
    draw.text((1982,34),'Placement key',font=item,fill=white)
    draw.rectangle((27,131,1949,1213),outline='#a0afbb',width=2)
    spacing = 103 if room=='lobby' else 133
    for i,(key,name,detail) in enumerate(KEY[room]):
        y = 132+spacing*i
        draw.rounded_rectangle((1984,y+11,2004,y+33),radius=4,fill='#'+colors[key])
        draw.text((2020,y-3),name,font=item,fill=white)
        draw.text((2020,y+45),detail,font=sub,fill=muted)
    pending = []
    for text,key,(sx,sy),(dx,dy) in labels:
        if room == 'lobby' and text in ('Cashiers','Marquee'):
            dx,dy = (-89,-19) if text == 'Cashiers' else (-41,-25)
        anchor = (round(28+sx),round(132+sy))
        w = round(draw.textlength(text,font=badge))+22
        # Place callouts away from their targets and from earlier labels.
        candidates = [(dx*2,dy*2),(dx*2,-dy*2),(0,-55),(0,55),(-80,0),(80,0)]
        candidates += [(x,y) for y in (-80,80,-125,125) for x in (-65,65,-125,125)]
        for ox,oy in candidates:
            left = max(29,min(1948-w,anchor[0]+ox-w//2))
            top = max(133,min(1169,anchor[1]+oy-22))
            rect = (left,top,left+w,top+42)
            if all(rect[2]+3 < box[0] or box[2]+3 < rect[0] or
                   rect[3]+3 < box[1] or box[3]+3 < rect[1] for _,_,_,box in pending):
                break
        pending.append((text,'#'+colors[key],anchor,rect))
    for _,color,(x,y),(l,t,r,b) in pending:
        draw.line((x,y,min(max(x,l),r),min(max(y,t),b)),fill=color,width=3)
        draw.ellipse((x-3,y-3,x+3,y+3),fill=color)
    for text,color,_,(l,t,r,b) in pending:
        draw.rounded_rectangle((l,t,r,b),radius=8,fill='#17232e',outline=color,width=3)
        draw.text(((l+r)/2,(t+b)/2-1),text,font=badge,fill=color,anchor='mm')
    for i,line in enumerate(FOOT[room]):
        draw.text((28,1240+i*59),line,font=sub,fill=white if i==0 else muted)
    size = (1280,720) if room=='lobby' else (1920,1080)
    board.resize(size,Image.Resampling.LANCZOS).save(target)
