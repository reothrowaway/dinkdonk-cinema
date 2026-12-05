"""Job 26 counter graphics and small props. Shapes and type remain editable in Blender."""
import math
import bpy
from mathutils import Vector
from xmas_geometry26 import Mesh, RIGHT, TAU, UP, gift, material


def hat(mesh,p,c,r,kind):
    c=Vector(c)
    dark=material('usher burgundy velvet',(.30,.007,.022),.82,0,.19,.4)
    velvet=dark if kind=='usher' else p['red']
    velvet=velvet.copy()
    velvet.name='Christmas | '+kind+' folded velvet'
    shader=velvet.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Sheen Weight'].default_value=.48
    shader.inputs['Sheen Roughness'].default_value=.57
    # Tilt the last cross sections down along the folded tip. Subtle radial pleats break the crown.
    rings=[]
    profile=[(0,.25,.95),(0,.48,.96),(.02,.84,.83),(.13,1.12,.66),
             (.37,1.28,.47),(.66,1.22,.33),(.91,1.03,.22),(1.04,.79,.095)]
    for k,(offset,z,rad) in enumerate(profile):
        x=RIGHT*math.cos(k*.15)+UP*math.sin(k*.15)
        y=Vector((-.707107,.707107,0))
        rings.append([c+r*(RIGHT*offset+UP*z+(x*math.cos(a)+y*math.sin(a)*.87)*
                      (rad*(1+.085*math.sin(5*a+k*.55)))) for a in [TAU*i/40 for i in range(40)]])
    mesh.rings(rings,velvet)
    for i in range(64):
        a=TAU*i/64
        edge=c+r*Vector((.85*math.cos(a),.83*math.sin(a),.24+.025*math.cos(a*3)))
        mesh.oval(edge,(r*.19,r*.19,r*.205),p['ivory'],10,6)
    if kind=='usher':
        pts=[c+r*Vector((.94*math.cos(TAU*i/48),.91*math.sin(TAU*i/48),.47)) for i in range(49)]
        mesh.line(pts,r*.036,p['gold'])
    pom=c+r*(RIGHT*1.04+UP*.68)
    mesh.oval(pom,(r*.27,)*3,p['ivory'],20,12)
    for i in range(30):
        a=TAU*i*.618
        z=1-2*(i+.5)/30
        off=Vector((math.cos(a)*(1-z*z)**.5,math.sin(a)*(1-z*z)**.5,z))
        mesh.oval(pom+off*r*.225,(r*.066,)*3,p['ivory'],8,4)


def cup(mesh,p,c):
    c=Vector(c)
    kraft=material('corrugated kraft sleeve',(.47,.245,.097),.86,0,.20,.44)
    cocoa=material('drinking chocolate',(.094,.030,.013),.26,0,.22)
    mesh.tube(c+UP*.002,c+UP*.174,.043,.066,p['red'],48)
    mesh.tube(c+UP*.047,c+UP*.112,.052,.061,kraft,48)
    pts=[c+Vector((.064*math.cos(TAU*i/48),.064*math.sin(TAU*i/48),.177)) for i in range(49)]
    mesh.line(pts,.0045,p['ivory'])
    mesh.tube(c+UP*.17,c+UP*.174,.061,.061,cocoa,48)
    for x,y in [(-.024,.012),(.021,.014),(.002,-.021)]:
        mesh.oval(c+Vector((x,y,.18)),(.013,.012,.008),p['ivory'])


def poster_hat(coll,p):
    mesh=Mesh()
    def poly(pts,depth,mat):
        mesh.add([(3.149+depth,-3.99+.66*x,1.075-.99*y) for x,y in pts],
                 [tuple(range(len(pts)))],mat)
    ink=material('printed cranberry',(.53,.012,.027),.74,0,.24)
    paper=material('printed hat ivory',(.93,.73,.47),.78,0,.20)
    poly([(.28,.296),(.30,.22),(.40,.145),(.52,.105),(.62,.117),(.72,.15),
          (.78,.197),(.75,.229),(.69,.202),(.64,.19),(.64,.265),(.57,.231),(.44,.232)],.0004,ink)
    poly([(.285,.286),(.37,.239),(.46,.22),(.56,.221),(.641,.249),(.662,.291),
          (.632,.310),(.55,.274),(.47,.269),(.384,.281),(.30,.323)],.0008,paper)
    poly([(.76+.040*math.cos(TAU*i/18),.219+.031*math.sin(TAU*i/18)) for i in range(18)],.001,paper)
    return mesh.finish('Dear Leader | printed felt cap and pom',coll)


def lettering(coll,name,body,location,width,height,mat):
    curve=bpy.data.curves.new(name,'FONT')
    curve.body=body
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
    opal=material('warm backlit opal acrylic',(.96,.81,.62),.48,0,1.20)
    rail=material('clear letter rail',(.58,.47,.35),.27,0,.45)
    ink=material('black clip-on lettering',(.012,.008,.009),.58)
    mesh.box((cx,-v-.025,cz),(w-.027,.011,h-.021),opal)
    for off in [-.073,.073]:
        mesh.box((cx,-v-.032,cz+off),(w-.046,.005,.004),rail)
    mesh.finish(key+' | case, opal and tracks',coll)
    for i,line in enumerate(lines):
        text=lettering(coll,key+' | '+line,line,(cx,-v-.037,cz), min(w-.11,len(line)*.078),.107,ink)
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
    flame=material('flame amber',(.97,.14,.006),.58,0,.98)
    core=material('yellow flame core',(1,.46,.045),.52,0,1.35)
    face([(0,0),(1,0),(1,1),(0,1)],black,0)
    brick=material('firebrick in shadow',(.042,.012,.007),.94,0,.33)
    for row in range(5):
        for col in range(-1,4):
            x=col*.315+row%2*.156
            a,b=max(.002,x+.007),min(.998,x+.307)
            if b>a:
                face([(a,row*.2+.009),(b,row*.2+.009),(b,row*.2+.193),(a,row*.2+.193)],brick,.0004)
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
    for x,h,w,drift in [(.24,.53,.12,-.07),(.42,.89,.105,.115),(.57,.53,.12,.10),(.72,.67,.085,-.105)]:
        tongue(x,h,w,drift,flame,.001)
        tongue(x,h*.75,w*.52,drift*.60,core,.0017)
    for x,y,xx,yy in [(.12,.19,.77,.32),(.30,.32,.90,.17)]:
        a,b=pt(x,y,.006),pt(xx,yy,.006)
        m.tube(a,b,.029,.026,bark,14)
        for j in range(4):
            pts=[a.lerp(b,.04+i*.076)+Vector((0,-.026,.009*(j-1.6)+.002*math.sin(i*1.7+j))) for i in range(13)]
            m.line(pts,.0019,ember if j==0 else black)
    for i in range(22):
        m.oval(pt(.12+.76*((i*.618)%1),.115+.07*((i*.347)%1),.013),(.008,.002,.004),ember,7,4)
    return m.finish('Yule log | oak, glowing coals and broadcast flames',coll)
