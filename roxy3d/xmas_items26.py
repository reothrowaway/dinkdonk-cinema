"""Job 26 counter graphics and small props. Shapes and type remain editable in Blender."""
import math
import bpy
from mathutils import Vector
from xmas_geometry26 import Mesh, RIGHT, TAU, UP, gift, material


def hat(mesh,p,c,r,kind):
    c=Vector(c)
    dark=material('usher burgundy velvet',(.155,.0068,.018),.82,0,.14,.4)
    velvet=dark if kind=='usher' else p['red']
    velvet=velvet.copy()
    velvet.name='Christmas | '+kind+' folded velvet'
    shader=velvet.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Sheen Weight'].default_value=.48
    shader.inputs['Sheen Roughness'].default_value=.57
    # Bend the crown around its curved centreline; its last rings face down toward the pom.
    back=Vector((-.707107,.707107,0))
    janny=kind=='janny'
    cuff=1.03 if janny else .54
    fur=material('janny ivory fur',(1,.90,.70),.83,0,1.52,.55) if janny else p['ivory']
    def circle(angle):
        return RIGHT*math.cos(angle)+back*(.84*math.sin(angle))
    rows=[]
    for z,rad in [(.02,.84),(.07,.98),(.18,1.035),(cuff-.10,1.04),(cuff,1.00),(cuff+.04,.91)]:
        row=[]
        for i in range(96):
            a=TAU*i/96
            grain=.013*math.sin(31*a+z*8)+.016*math.cos(23*a-z*11)
            row.append(c+r*(circle(a)*(rad+grain)+UP*(z-.11*math.sin(a)+.012*math.sin(17*a))))
        rows.append(row)
    mesh.rings(rows,fur)
    for i in range(75):
        a=TAU*i/75
        center=c+r*(circle(a)*1.012+UP*(cuff-.12-.11*math.sin(a)+.032*math.sin(13*a)))
        mesh.oval(center,(r*.068,r*.068,r*.10),fur,7,4)
    profile=[(0,cuff-.09,.94,0),(0,cuff+.14,.97,2),(.01,cuff+.37,.89,5),
             (.06,cuff+.56,.75,12),(.18,cuff+.72,.58,26),(.36,cuff+.80,.42,48),
             (.57,cuff+.81,.34,76),(.77,cuff+.76,.26,103),(.94,cuff+.63,.19,126),
             (1.05,cuff+.43,.13,146),(1.10,cuff+.23,.065,157)]
    crown=[]
    for k,(offset,z,rad,angle) in enumerate(profile):
        t=math.radians(angle)
        across=RIGHT*math.cos(t)-UP*math.sin(t)
        row=[]
        for i in range(64):
            a=TAU*i/64
            pleat=1+.07*math.sin(4*a+.40*k)+.027*math.cos(7*a+.23*k)
            row.append(c+r*(RIGHT*offset+UP*z+
                       (across*math.cos(a)+back*.86*math.sin(a))*rad*pleat))
        crown.append(row)
    mesh.rings(crown,velvet)
    if kind=='usher':
        mesh.line([c+r*(circle(TAU*i/80)*.978+UP*(cuff+.064-.09*math.sin(TAU*i/80)))
                   for i in range(81)],.031*r,p['gold'])
    pom=c+r*(RIGHT*(1.29 if janny else 1.15)+UP*(cuff+.17))
    puff=.75 if janny else .27
    mesh.oval(pom,(r*puff,)*3,fur,24,12)
    for i in range(50):
        a=TAU*i*.618
        z=1-2*(i+.5)/50
        off=Vector((math.cos(a)*(1-z*z)**.5,math.sin(a)*(1-z*z)**.5,z))
        mesh.oval(pom+off*r*puff*.87,(r*puff*.23,)*3,fur,8,4)


def cup(mesh,p,c):
    c=Vector(c)
    kraft=material('corrugated kraft sleeve',(.47,.245,.097),.86,0,.20,.44)
    cocoa=material('drinking chocolate',(.069,.023,.009),.105,0,.14)
    mesh.tube(c+UP*.002,c+UP*.170,.043,.066,p['red'],48)
    mesh.tube(c+UP*.047,c+UP*.112,.052,.061,kraft,48)
    pts=[c+Vector((.064*math.cos(TAU*i/48),.064*math.sin(TAU*i/48),.180)) for i in range(49)]
    mesh.line(pts,.0056,p['ivory'])
    mesh.tube(c+UP*.171,c+UP*.178,.062,.062,cocoa,48)
    for x,y in [(-.024,.012),(.021,.014),(.002,-.021)]:
        mesh.box(c+Vector((x,y,.187)),(.021,.022,.017),p['ivory'])


def poster_hat(coll,p):
    mesh=Mesh()
    def poly(pts,depth,mat):
        mesh.add([(3.149+depth,-3.99+.66*x,1.075-.99*(.30+.85*(y-.30))) for x,y in pts],
                 [tuple(range(len(pts)))],mat)
    ink=material('printed cranberry',(.32,.008,.017),.78,0,.15)
    paper=material('printed hat ivory',(.93,.73,.47),.78,0,.20)
    outline=[(.28,.296),(.30,.22),(.40,.145),(.52,.105),(.62,.117),(.72,.15),
             (.78,.197),(.75,.229),(.69,.202),(.64,.19),(.64,.265),(.57,.231),(.44,.232)]
    line=material('poster keyline',(.059,.017,.011),.82,0,.12)
    poly([(.53+1.05*(x-.53),.24+1.14*(y-.24)) for x,y in outline],.0001,line)
    poly(outline,.0004,ink)
    poly([(.285,.286),(.37,.239),(.46,.22),(.56,.221),(.641,.249),(.662,.291),
          (.632,.310),(.55,.274),(.47,.269),(.384,.281),(.30,.323)],.0008,paper)
    poly([(.76+.040*math.cos(TAU*i/18),.219+.031*math.sin(TAU*i/18)) for i in range(18)],.001,paper)
    return mesh.finish('Dear Leader | printed felt cap and pom',coll)


def lettering(coll,name,body,location,width,height,mat):
    curve=bpy.data.curves.new(name,'FONT')
    curve.body=body
    if name.startswith(('SODA |','NACHOS |')):
        font=bpy.data.fonts.load('C:/Windows/Fonts/DejaVuSansCondensed-Bold.ttf',check_existing=True)
        curve.font=font
    curve.align_x='CENTER'
    curve.align_y='CENTER'
    curve.extrude=.00015
    obj=bpy.data.objects.new(name,curve)
    coll.objects.link(obj)
    obj.location=location
    obj.rotation_euler.x=math.pi/2
    curve.materials.append(mat)
    bpy.context.view_layer.update()
    bb=list(zip(*obj.bound_box))
    obj.scale=(width/(max(bb[0])-min(bb[0])),height/(max(bb[1])-min(bb[1])),1)
    return obj


def menu(coll,p,key,left,top,width,lines):
    v=3.175
    u=(left-900)/60+v
    w,h=width/60,14.5/73.48469228
    z=(350+30*(u+v)-top)/73.48469228
    cx,cz=u+w/2,z-h/2
    mesh=Mesh()
    mesh.box((cx,-v-.006,cz),(w,.024,h),p['bark'])
    opal=material('warm backlit opal acrylic',(.94,.69,.41),.67,0,1.14)
    rail=material('clear letter rail',(.58,.47,.35),.27,0,.45)
    ink=material('black clip-on lettering',(.0024,.0015,.0012),.9)
    ink.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=.045
    mesh.box((cx,-v-.025,cz),(w-.027,.011,h-.021),opal)
    for off in [-.073,.073]:
        mesh.box((cx,-v-.032,cz+off),(w-.046,.005,.004),rail)
    mesh.finish(key+' | case, opal and tracks',coll)
    for i,line in enumerate(lines):
        text=lettering(coll,key+' | '+line,line,(cx,-v-.037,cz), min(w-.24,len(line)*.073),.113,ink)
        text['menu_state']=i
        text.hide_render=bool(i)
        text.hide_viewport=bool(i)


def fireplace(coll):
    m=Mesh()
    def pt(x,y,d=0):
        return Vector((5.401+.498*x,-3.556-d,.557+.355*y))
    def face(points,mat,d):
        m.add([pt(x,y,d) for x,y in points],[tuple(range(len(points)))],mat)
    black=material('CRT firing black',(.009,.002,.001),.46,0,.15)
    bark=material('charred split oak',(.095,.023,.009),.8,0,.38)
    ember=material('ember red',(.76,.044,.006),.58,0,1.25)
    flame=material('flame amber',(.94,.117,.002),.77,0,.90)
    core=material('yellow flame core',(1,.77,.24),.74,0,1.85)
    face([(0,0),(1,0),(1,1),(0,1)],black,0)
    brick=material('firebrick in shadow',(.094,.018,.006),.94,0,.60)
    basebrick=material('firelit lower bricks',(.24,.038,.006),.94,0,.74)
    tip=material('red flame envelope',(.67,.034,.002),.8,0,.85)
    for row in range(5):
        for col in range(-1,4):
            x=col*.315+row%2*.156
            a,b=max(.002,x+.007),min(.998,x+.307)
            if b>a:
                face([(a,row*.2+.009),(b,row*.2+.009),(b,row*.2+.193),(a,row*.2+.193)],basebrick if row<2 else brick,.0004)
    def tongue(x,h,width,sway,mat,d):
        left,right=[],[]
        for i in range(21):
            t=i/20
            center=x+sway*math.sin(1.65*math.pi*t)*t
            w=width*(1-t)**.70*(1+.19*math.sin(t*TAU))
            y=.18+(h-.18)*t
            left.append((center-w,y))
            right.append((center+w,y))
        face(left+right[-2::-1],mat,d)
    for x,h,w,drift in [(.24,.78,.105,-.077),(.48,.86,.130,.095),(.74,.80,.112,-.082)]:
        tongue(x,h,w,drift,tip,.001)
        tongue(x,h*.87,w*.87,drift,flame,.0017)
        tongue(x,h*.65,w*.52,drift*.64,core,.0024)
    for x,y,xx,yy in [(.12,.19,.77,.32),(.30,.32,.90,.17)]:
        a,b=pt(x,y,.006),pt(xx,yy,.006)
        m.tube(a,b,.029,.026,bark,14)
        for j in range(4):
            pts=[a.lerp(b,.04+i*.076)+Vector((0,-.026,.009*(j-1.6)+.002*math.sin(i*1.7+j))) for i in range(13)]
            m.line(pts,.0019,ember if j==0 else black)
    for i in range(22):
        m.oval(pt(.12+.76*((i*.618)%1),.115+.07*((i*.347)%1),.013),(.008,.002,.004),ember,7,4)
    return m.finish('Yule log | oak, glowing coals and broadcast flames',coll)
