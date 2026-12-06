"""Meshes for the viewer's Christmas concept. Local -Y is the front of a figure."""
import math
import random
from mathutils import Vector
from xmas_geometry26 import Mesh, material

TAU = math.tau
def finishes():
    colors = dict(red=(.52,.012,.014), gold=(.91,.46,.075), coat=(.21,.008,.017),
                  green=(.014,.125,.061), black=(.016,.014,.018), iron=(.055,.052,.061),
                  cream=(.92,.81,.62), skin=(.78,.41,.22), wood=(.22,.082,.026),
                  fur=(.35,.15,.043), ivory=(.91,.90,.80), snow=(.78,.88,1),
                  ice=(.46,.75,.91), lamp=(1,.65,.27), orange=(.98,.17,.011))
    return {k:material('09 '+k,v,.21 if k in ('gold','red','ice') else .49,
                       .65 if k in ('gold','iron') else .07,3 if k=='lamp' else .08)
            for k,v in colors.items()}

class Prop(Mesh):
    def __init__(self, finishes):
        super().__init__()
        self.p = finishes
    def egg(self,xyz,scale,c):
        self.oval(xyz,scale,self.p[c],20,12)
    def rod(self,a,b,r,c,tip=None,n=12):
        self.tube(a,b,r,r if tip is None else tip,self.p[c],n)
    def block(self,xyz,size,c):
        self.box(xyz,size,self.p[c])
    def disc(self,x,y,z,h,r,c,top=None):
        self.rod((x,y,z),(x,y,z+h),r,c,top,32)
    def wire(self,points,r,c):
        self.line(points,r,self.p[c],8)

def soldier(m):
    m.disc(0,0,0,.065,.285,'black');m.disc(0,0,.064,.03,.282,'gold')
    for s in (-1,1):
        x=.109*s
        m.egg((x,-.035,.16),(.087,.132,.065),'black')
        m.disc(x,0,.17,.38,.078,'black',.069);m.disc(x,0,.48,.045,.080,'gold')
        m.disc(x,0,.522,.32,.073,'coat',.086)
        m.rod((.203*s,0,1.31),(.237*s,-.027,.968),.074,'red',.061)
        m.egg((s*.193,0,1.315),(.112,.09,.055),'gold')
        m.disc(s*.235,-.027,.966,.06,.065,'gold')
        m.egg((s*.237,-.028,.938),(.06,.055,.068),'ivory')
    m.disc(0,0,.79,.55,.177,'red',.212);m.disc(0,0,.84,.061,.184,'black')
    m.block((0,-.183,.873),(.079,.027,.048),'gold')
    for z in (.999,1.095,1.19):
        m.wire([(-.128,-.177,z+.028),(0,-.218,z),(.125,-.177,z+.028)],.014,'gold')
        for s in (-1,1):m.egg((.13*s,-.153,z+.03),(.021,.017,.021),'gold')
    m.disc(0,0,1.335,.032,.145,'gold')
    m.egg((0,0,1.522),(.166,.147,.175),'skin')
    for s in (-1,1):
        m.egg((.153*s,.012,1.505),(.04,.053,.131),'ivory')
        m.egg((.068*s,-.136,1.56),(.019,.011,.024),'black')
        m.rod((.018*s,-.142,1.478),(.129*s,-.122,1.506),.029,'black',.007)
    m.egg((0,-.15,1.52),(.028,.039,.037),'skin')
    m.block((0,-.14,1.444),(.116,.024,.038),'ivory')
    for x in (-.032,0,.032):m.block((x,-.153,1.445),(.006,.006,.034),'black')
    m.disc(0,0,1.648,.31,.162,'black',.186)
    for z,r in [(1.638,.166),(1.922,.185),(1.961,.186)]:m.disc(0,0,z,.023,r,'gold')
    m.egg((0,-.177,1.808),(.047,.017,.06),'gold')

def train(m,kind):
    long=.32 if kind!='coach' else .37
    m.block((0,0,.058),(long,.134,.038),'red')
    for x in (-long*.31,long*.31):
        for s in (-1,1):
            m.rod((x,s*.059,.042),(x,s*.081,.042),.040,'black',n=20)
            m.rod((x,s*.081,.042),(x,s*.084,.042),.021,'gold',n=16)
    if kind=='engine':
        m.rod((-.048,0,.127),(.123,0,.127),.062,'black',n=24)
        for x in (0,.101):m.rod((x,0,.127),(x+.012,0,.127),.064,'gold',n=24)
        m.disc(.092,0,.165,.062,.025,'black',.035)
        m.egg((.012,0,.194),(.032,.032,.026),'gold')
        m.block((-.09,0,.137),(.104,.123,.119),'red')
        m.block((-.089,0,.197),(.134,.158,.019),'black')
        m.egg((.143,0,.153),(.011,.026,.026),'lamp')
    else:
        m.block((0,0,.121),(long*.89,.13,.118),'green' if kind=='coach' else 'red')
        m.block((0,0,.185),(long*.96,.157,.021),'black')
        if kind=='caboose':
            m.block((-.047,0,.206),(.102,.097,.045),'red')
            m.block((-.047,0,.234),(.117,.115,.013),'gold')
    for s in (-1,1):
        for x in ([-.091] if kind=='engine' else [-.10,-.034,.034,.1]):
            m.block((x,.066*s,.149),(.042,.006,.041),'lamp')
        m.block((0,s*.071,.092),(long*.87,.007,.009),'gold')

def santa(m,phase=0,mode='idle'):
    stride=.15*math.sin(phase) if mode=='walk' else 0
    reach=(.5+.5*math.cos(phase)) if mode=='rummage' else 0
    y=-.12*reach
    for s in (-1,1):
        m.rod((s*.106,0,.50),(s*.122,s*stride,.148),.093,'coat',.075)
        m.egg((s*.12,s*stride-.045,.11),(.092,.15,.085),'black')
    m.egg((0,y,.72),(.26,.205,.348),'red')
    m.egg((0,y,.507),(.249,.204,.059),'ivory')
    m.egg((0,y,.691),(.264,.21,.057),'black')
    m.block((0,y-.211,.69),(.089,.021,.063),'gold')
    for s in (-1,1):
        hand=(s*(.22+.04*reach),y-.135-.18*reach-s*stride,.65+.13*reach)
        m.rod((s*.205,y,.904),hand,.097,'red',.072)
        m.egg(hand,(.076,.077,.064),'ivory')
        m.egg((hand[0],hand[1]-.041,hand[2]-.03),(.066,.077,.065),'coat')
    m.egg((0,y-.035,1.085),(.165,.144,.186),'skin')
    m.egg((0,y-.119,1.007),(.157,.088,.153),'ivory')
    for s in (-1,1):m.egg((s*.06,y-.16,1.13),(.017,.014,.018),'black')
    m.egg((0,y-.184,1.091),(.039,.035,.037),'skin')
    m.disc(0,y-.024,1.218,.059,.168,'ivory')
    m.rod((0,y-.024,1.263),(.083,y,1.455),.151,'red',.056)
    m.rod((.083,y,1.455),(.178,y-.018,1.343),.056,'red',.022)
    m.egg((.182,y-.018,1.324),(.05,.05,.052),'ivory')

def deer(m,phase=0):
    bob=.046*math.sin(phase)
    m.egg((0,0,.65),(.39,.14,.208),'fur')
    for x in (-.243,.247):
        for s in (-1,1):
            lift=.105*max(0,math.cos(phase)-.25) if x>0 and s==-1 else 0
            knee=(x+.036,s*.097,.294+lift)
            m.rod((x,s*.091,.64),knee,.055,'fur',.035)
            m.rod(knee,(x-.034,s*.11,.068+lift),.036,'fur',.024)
            m.egg((x-.013,s*.11,.045+lift),(.049,.035,.035),'black')
    m.rod((.22,0,.715),(.396,0,1.003+bob),.132,'fur',.074)
    m.egg((.439,0,1.032+bob),(.136,.082,.095),'fur')
    m.egg((.548,0,1.006+bob),(.06,.062,.044),'black')
    m.egg((-.38,0,.723),(.075,.06,.049),'cream')
    for s in (-1,1):
        m.egg((.472,s*.075,1.065+bob),(.017,.013,.018),'black')
        m.rod((.39,s*.05,1.093+bob),(.315,s*(.155+.025*math.sin(phase*2)),1.145+bob),.044,'fur',.009)
        base=(.392,s*.047,1.09+bob)
        pts=[base,(.345,.094*s,1.221+bob),(.24,.145*s,1.304+bob),(.153,.18*s,1.37+bob)]
        m.wire(pts,.017,'wood')
        for x,y,z in pts[1:-1]:m.rod((x,y,z),(x+.06,y+s*.012,z+.09),.014,'wood',.002)
    m.rod((.17,0,.74),(.20,0,.79),.158,'coat')
    for s in (-1,1):m.egg((.18,s*.148,.754),(.023,.018,.024),'gold')

def sleigh(m):
    for s in (-1,1):
        m.wire([(-.53,.215*s,.075),(.32,.215*s,.075),(.48,.215*s,.112),(.535,.215*s,.19),(.515,.215*s,.235)],.025,'gold')
        for x in (-.31,.24):m.rod((x,.213*s,.09),(x+.06,.21*s,.252),.021,'gold')
        edge=[(-.39,.214*s,.26),(-.401,.214*s,.53),(-.33,.214*s,.63),(-.29,.214*s,.56),(-.09,.214*s,.38),(.29,.214*s,.36),(.398,.214*s,.48),(.375,.214*s,.535),(.30,.214*s,.45)]
        m.add(edge,[(0,i,i+1) for i in range(1,len(edge)-1)],m.p['red'])
        m.wire(edge[1:],.023,'gold')
    m.block((0,0,.257),(.78,.45,.075),'coat')
    m.block((-.25,0,.332),(.24,.39,.09),'red')
def sack(m):
    m.egg((0,0,.184),(.196,.177,.201),'coat')
    m.disc(0,0,.305,.09,.075,'red',.117);m.disc(0,0,.326,.022,.079,'gold')
    m.egg((0,0,.39),(.102,.081,.017),'black')
    m.block((.034,0,.404),(.085,.074,.069),'gold')

def snowman(m,t=0):
    for x,z,r in [(0,.255,.27),(0,.57,.201),(0,.845,.154)]:
        m.egg((x,0,z),(r,r,r*(1-.83*t)),'snow') if not t else m.egg((x+.1*t,0,z*(1-t)+.031),(r*(1+.44*t),r,r*(1-.92*t)),'snow')
    z=.84*(1-t)+.025
    if t<.95:
        for s in (-1,1):
            m.egg((.06*s,-.131,z+.023),(.016,.017,.017),'black')
            m.wire([(.136*s,0,.56*(1-t)),(.25*s,-.021,.64*(1-t)+.03),(.375*s,0,.725*(1-t)+.04)],.017,'wood')
            m.rod((.266*s,-.018,.648*(1-t)+.03),(.292*s,-.025,.741*(1-t)+.03),.012,'wood',.005)
    for i in range(3):m.egg((.045*t,-.19,.426*(1-t)+i*.081*(1-t)+.026),(.018,.017,.019),'black')
    m.egg((0,0,.713*(1-t)+.022),(.167,.165,.04),'red')
    m.block((.069,-.143,.646*(1-t)+.045),(.057,.036,.15*(1-t)+.025),'red')
    h=.978*(1-t)+.06*t+.58*math.sin(math.pi*t)
    m.disc(-.49*t,.06*t,h,.024,.181,'black');m.disc(-.49*t,.06*t,h+.02,.14,.118,'black');m.disc(-.49*t,.06*t,h+.04,.032,.12,'red')
    m.rod((.39*t,-.14,z+.26*math.sin(math.pi*t)),(.39*t+.01,-.278,z+.26*math.sin(math.pi*t)-.018),.034,'orange',.002)
    if t:
        rng=random.Random(310)
        for i in range(57):
            a=rng.uniform(0,TAU);r=rng.uniform(.09,.64)*t;rad=rng.uniform(.012,.065)
            m.egg((r*math.cos(a),r*math.sin(a),rad+rng.uniform(.08,.99)*math.sin(t*math.pi)),(rad,rad*.81,rad*.92),'snow')

def icicle(m,length=.37,t=0):
    if t:
        rng=random.Random(182)
        for i in range(17):
            a=rng.random()*TAU;r=rng.uniform(.04,.36)*t
            p=Vector((math.cos(a)*r,math.sin(a)*r,.015+.2*math.sin(t*math.pi)*rng.random()))
            m.rod(p,p+Vector((.03*math.cos(a),.03*math.sin(a),.01)),.017*(1-.5*t),'ice',.003,6)
    else:
        m.rod((0,0,0),(.003,0,-length*.24),length*.086,'ice',length*.064,9)
        m.rod((.003,0,-length*.24),(.012,-.003,-length),length*.064,'ice',.001,9)

def present(m,w,h,c):
    m.block((0,0,h/2),(w,w*.79,h),c)
    for size in [(w*.14,w*.80,h+.005),(w+.005,w*.12,h+.007)]:m.block((0,0,h/2),size,'gold')
    for s in (-1,1):m.wire([(0,0,h),(.075*s,.014,h+.045),(.081*s,.026,h+.064),(.038*s,.009,h+.057),(0,0,h+.012)],.012,'gold')

def globe(m):
    m.disc(0,0,0,.042,.177,'wood',.183);m.disc(0,0,.039,.024,.181,'gold')
    m.disc(0,0,.062,.022,.163,'snow')
    for r,z in [(.084,.083),(.072,.13),(.051,.184)]:m.rod((0,0,z),(0,0,z+.115),r,'green',.002)
    rng=random.Random(21)
    for i in range(22):
        a=rng.random()*TAU;r=rng.uniform(.055,.122);m.egg((r*math.cos(a),r*math.sin(a),rng.uniform(.10,.24)),(.006,)*3,'snow')
    glass=material('09 hand blown crystal',(.9,.95,1),.065,0)
    glass.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value=1
    m.oval((0,0,.198),(.173,.173,.172),glass,44,28)
