# Places the broken ceiling panels (PANELS in shared/three-dust.js): off the walked paths and clear of the furniture. Reads ras.json (dust-heights.js).
import json,math,random
random.seed(5)
d=json.load(open('ras.json'))
T={'lobby':[(.30,[(9.5,10),(9.5,9.3),(9.4,7.9),(8.6,7.4),(6.4,7.3),(5.1,6.9),(4.9,5.6),(4.5,4.8),(3.95,4.0),(3.85,2.8),(4.1,1.8),(5,1.25),(6.2,1.2),(8.3,1.3),(9.3,1.2)]),(.25,[(9.5,7.5),(11.2,7.2),(12.2,6.4),(12.3,5.7)]),(.25,[(4.1,1.6),(2.8,1.4),(1.7,1.5)]),(.2,[(8.3,1.2),(8.3,.2)]),(.2,[(9.3,1.2),(11.2,1.2),(11.2,.2)]),(.2,[(5,1.2),(5.3,.4)]),(.22,[(-.5,9.85),(13.3,10.05)])],
'hall':[(.3,[(.2,1.65),(1,1.95),(1.75,2.36),(3.2,2.42),(3.475,3),(3.475,14.2)]),(.3,[(1.65,4.15),(15.15,4.15),(15.15,14.2)])]}
def dist(p,l):
    m=9
    for a,b in zip(l,l[1:]):
        dx,dz=b[0]-a[0],b[1]-a[1];t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dz)/(dx*dx+dz*dz)));m=min(m,math.hypot(p[0]-a[0]-dx*t,p[1]-a[1]-dz*t))
    return m
def H(q,x,z):
    i=int((x-q['x0'])/.05);j=int((z-q['z0'])/.05)
    return q['d'][j*q['W']+i] if 0<=i<q['W'] and 0<=j<q['H'] else 99
areas={'lobby':[((3.2,12.95,.25,8.85),60,0),((.25,3,.25,2.8),8,0),((-.2,13.2,9.15,10.4),18,0),((5.6,12,2.75,4.7),9,1)],
 'hall':[((.3,17.2,.8,2.45),20,0),((.4,17.2,3.45,5.0),26,0),((.3,2.7,4.4,5.2),5,0)]}
for k,q in d.items():
    out=[]
    for (x0,x1,z0,z1),n,raised in areas[k]:
        tries=0;got=0
        while got<n and tries<40000:
            tries+=1
            r=random.choice([.42,.36,.30,.26,.22,.18,.15]) if not raised else random.choice([.16,.13,.11])
            x,z=random.uniform(x0,x1),random.uniform(z0,z1);h=H(q,x,z)
            if h<-.2 or h>1.5:continue
            if raised and h<.3 or not raised and k=='lobby' and h>.1 or k=='hall' and abs(h-.33)>.04:continue
            ok=all(abs(H(q,x+r*f*math.cos(a),z+r*f*math.sin(a))-h)<.045 for f in (.5,.95) for a in [i*.4 for i in range(16)])
            if not ok or any(dist((x,z),l)<w+r*.8 for w,l in T[k]):continue
            if k=='hall' and 3.05-r<z<4.05+r:continue
            if any(math.hypot(x-o[0],z-o[2])<(r+o[3])*.62 for o in out):continue
            if any(math.hypot(x-o[0],z-o[2])<(r+o[3])*.95 for o in out) and random.random()<.6:continue
            out.append([round(x,2),round(h,2),round(z,2),r]);got+=1
        print(k,(x0,x1,z0,z1),got,'of',n)
    print(json.dumps(out,separators=(',',':')))
