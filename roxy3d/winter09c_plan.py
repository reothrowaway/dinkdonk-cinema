"""Print layout A in three registered floor views, keyed to move and standing IDs."""
import json
import math
from PIL import Image,ImageDraw
from winter09_sheets import OUT,font

def draw_plan():
    work=OUT/'layout09c'
    routes=json.loads((work/'routes.json').read_bytes())
    sweep=json.loads((work/'sweep.json').read_bytes())
    moves=routes['tree']['moves']
    im=Image.new('RGB',(1490,1680),'#101a23')
    d=ImageDraw.Draw(im)
    fg='#eaf2ef';muted='#a3babf';teal='#7de3ca';gold='#ffd77d';rose='#ffa6af'
    def text(x,y,s,size=17,color=fg,bold=False):
        d.text((x,y),s,font=font(size,bold),fill=color)
    text(32,14,'Christmas lobby  /  west-floor railway',36,fg,True)
    text(34,66,'LAYOUT A     •     Plan coordinates in metres     •     West at left, concessions at top',19,muted)
    panels=[
        ('Display and interactions',[
            ('T  Tree foot','(10.00, 6.08) · moved 2.80 m west'),
            ('R  Rail centre','(9.99, 5.96) · 1.05 m centreline radius'),
            ('L  Look     S  Santa','D1–D3 are page gift drops. The five red'),
            ('','boxes inside the rail are wrapped parcels.'),
            ('B  Bench seat     G1  Bench gnome','Both return. G2 and G3 use the floor.'),
            ('A1–A3  Claw way in','The blue path runs from the ticket area'),
            ('','around the ropes to the claw controls K.'),
            ('W  Wet-floor sign','Winter position, including its floor reserve.')]),
        ('Ticket and concession service',[
            ('E  Ticket queue entry','Q1–Q14 are the two ticket queue rows.'),
            ('','Standing IDs 11–24 follow Q1–Q14.'),
            ('V1 / V2  Ticket service','Cashiers stay behind the desk.'),
            ('F  Usher gate slot','Public arrivals use the adjusted gate point.'),
            ('A1–C3  Snack customers','Letters identify registers, numbers identify'),
            ('','service order. C1–C3 use the east aisle.'),
            ('','The rail sweep and all fixtures use the'),
            ('','same scale in each view.')]),
        ('Talk groups and lobby life',[
            ('25–36  Standing positions','Four positions surround each talk centre.'),
            ('H1 / H2 / H3  Hangouts','H1 and H2 use 0.42 m offsets. H3 uses'),
            ('','0.27 m to fit the south-west aisle.'),
            ('C1–C3  Cat     J1–J4  Janitor','Order matches the original room arrays.'),
            ('B  Bench     K  Claw control','G1 is the seated gnome. G2 and G3'),
            ('','remain accessible from the entrance.'),
            ('','Every point has its absolute UV target'),
            ('','in the layout contract or route receipt.')])]
    for n,(title,notes) in enumerate(panels):
        top=112+n*514
        d.rounded_rectangle((20,top,1470,top+497),15,fill='#1a2a35')
        text(38,top+9,title,24,fg,True)
        x0=57;y0=top+62;k=87
        def xy(p):return (x0+(p[0]-3.2)*k,y0+(p[1]-4.40)*k)
        def rect(p,color):
            x1,y1=xy(p[:2]);x2,y2=xy(p[2:])
            d.rectangle((x1,max(y1,y0),x2,min(y0+429,y2)),fill=color)
        for u in range(4,14):
            x,_=xy((u,0));d.line((x,y0,x,y0+429),fill='#2b414c');text(x-5,y0-20,str(u),13,muted)
        for v in range(5,10):
            _,y=xy((0,v));d.line((x0,y,x0+856,y),fill='#2b414c');text(x0-20,y-9,str(v),13,muted)
        for p in ([5.6,4.4,11.601,4.615],[11.2,6,12.6,6.4],[11.95,7.5,12.7,8.25],[5.795,6.895,9.305,7.105],[5.095,7.695,9.305,7.905],[10.81,8.21,11.11,8.51]):
            rect(p,'#526976')
        def circ(p,r,**style):
            x,y=xy(p);d.ellipse((x-r*k,y-r*k,x+r*k,y+r*k),**style)
        center=sweep['center']
        circ(center,sweep['sweep_radius'],outline='#998565',width=1)
        circ(center,sweep['radius'],outline=gold,width=3)
        for name,points in sweep['hulls'].items():
            d.polygon([xy(p) for p in points],fill='#30695b' if 'velvet' in name else '#ad5b55')
        marks=[]
        def mark(p,label,c):marks.append((p,label,c))
        if n==0:
            chain=[[5.2,6.6],next(m['to'] for m in moves if m['kind']=='clawLead'),*routes['claw']['way_in_uv'],[12.32,8.50]]
            d.line([xy(p) for p in chain],fill='#7eb7c6',width=2)
            for i,p in enumerate(routes['claw']['way_in_uv']):mark(p,'A'+str(i+1),teal)
            mark(chain[1],'Lead',teal);mark(chain[-1],'K',teal)
            mark(center,'R',gold)
            for kind,label in [('treeFoot','T'),('treeLook','L'),('santaDelivery','S'),('giftMark','D'),('wetFloorSign','W'),('bench','B'),('gnome','G')]:
                rows=[m for m in moves if m['kind']==kind]
                for i,m in enumerate(rows):mark(m['to'],label+(str(i+1) if len(rows)>1 else ''),rose if kind=='giftMark' else gold)
        if n==1:
            for i,p in enumerate(routes['queue']):mark(p,'Q'+str(i+1),gold)
            for i,line in enumerate(routes['snack']):
                for j,p in enumerate(line):mark(p,chr(65+i)+str(j+1),teal)
            for kind,label in [('queueEntry','E'),('gateSlot','F')]:
                mark(next(m['to'] for m in moves if m['kind']==kind),label,rose)
            for i,p in enumerate(([4.85,7.4],[4.85,6.0])):mark(p,'V'+str(i+1),rose)
        if n==2:
            for s in routes['standing'][24:]:mark(s['to'],str(s['id']),gold)
            for kind,label in [('hangout','H'),('cat','C'),('janny','J'),('gnome','G'),('bench','B')]:
                for i,m in enumerate(m for m in moves if m['kind']==kind):mark(m['to'],label+(str(i+1) if kind!='bench' else ''),teal if kind in ('cat','janny') else rose)
            mark([12.32,8.50],'K',teal)
        world=[xy(p) for p,name,c in marks]
        occupied=[(x-5,y-5,x+5,y+5) for x,y in world]
        def overlap(a,b):return max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))
        for (x,y),(_,label,c) in zip(world,marks):
            d.ellipse((x-3,y-3,x+3,y+3),fill=c)
            w=d.textlength(label,font=font(14,True))+8
            options=[]
            for r in (16,26,38,53):
                for i in range(8):
                    a=i*math.tau/8;cx=x+r*math.cos(a);cy=y+r*math.sin(a);b=(cx-w/2,cy-10,cx+w/2,cy+10)
                    options.append((sum(overlap(b,q) for q in occupied)*12+r,b,cx,cy))
            _,b,cx,cy=min(options,key=lambda o:o[0]);occupied.append(b)
            d.line((x,y,cx,cy),fill=c);d.rounded_rectangle(b,3,fill='#15232c')
            d.text((cx,cy),label,font=font(14,True),anchor='mm',fill=c)
        y=top+49
        for label,body in notes:
            if label:
                y+=7
                text(951,y,label,18,gold,True)
                y+=25
            if body:
                text(951,y,body,16,fg)
                y+=23
    im.save(OUT/'floor-plan09c.png')
if __name__=='__main__':draw_plan()
