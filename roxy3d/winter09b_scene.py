"""Build the 09b lighting proof from lobby09.blend. Render with the room's own camera."""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ART = Path(__file__).resolve().parent
sys.path.insert(0, str(ART))
from winter09_scene import OUT, lamp, make, trim_faces
from winter09_props import finishes, present
from winter_render26 import setup, capture
from xmas_geometry26 import material
from xmas_lobby26 import snow_material
from winter09b_surfaces import roadway, architecture


def assign(obj, mat):
    for slot in obj.material_slots:
        slot.material = mat


def value(mat, socket, setting):
    for node in mat.node_tree.nodes:
        if node.type == 'BSDF_PRINCIPLED':
            pin = node.inputs[socket]
            for link in list(pin.links):
                mat.node_tree.links.remove(link)
            pin.default_value = setting


def granular(name, low, high, scale, roughness):
    mat = material(name, low, roughness)
    nt = mat.node_tree
    noise = nt.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = scale
    noise.inputs['Detail'].default_value = 4
    nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'], noise.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    for el, color, loc in zip(ramp.color_ramp.elements, (low, high), (.24, .76)):
        el.color = (*color, 1)
        el.position = loc
    nt.links.new(noise.outputs['Fac'], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color'])
    return mat


def street(sc):
    road = snow_material('road')
    for node in road.node_tree.nodes:
        if node.type == 'BSDF_PRINCIPLED' and node != road.node_tree.nodes['Principled BSDF']:
            node.inputs['Roughness'].default_value = .44
            node.inputs['Specular IOR Level'].default_value = .11
            node.inputs['Coat Weight'].default_value = .018
    for node in road.node_tree.nodes:
        if node.type=='MATH' and node.operation=='MULTIPLY' and abs(node.inputs[1].default_value-.135)<1e-5:
            node.inputs[1].default_value=.48
        if node.type == 'VALTORGB':
            for e, col in zip(node.color_ramp.elements, ((.012,.017,.024),(.068,.086,.11))):
                e.color = (*col,1)
    bank = granular('09b compacted curb snow',(.23,.29,.39),(.67,.75,.86),5.4,.84)
    salt = granular('09b road salt and churned ice',(.033,.043,.058),(.19,.21,.23),8.1,.72)
    walk = snow_material('walk')
    for o in sc.objects:
        if o.name == 'snow caught on road':
            assign(o,road)
        elif o.name.startswith(('plowed curb bank','broken plow ridges')):
            assign(o,bank)
        elif o.name.startswith('broken salted slush'):
            assign(o,salt)
        elif o.name == 'snow caught on walk':
            assign(o,walk)
        elif o.name.startswith('Headlight road beam'):
            o.hide_render = True


def interior(sc,coll):
    enamel = material('09b candy apple vitreous enamel',(.24,.018,.01),.39,.12)
    worktop = granular('09b honed walnut worktop',(.061,.030,.015),(.13,.072,.036),16,.64)
    metal = material('09b satin fountain stainless',(.22,.235,.22),.48,.54)
    glass = material('09b amber vestibule glass',(.41,.25,.085),.21,.04,.62)
    value(glass,'Emission Color',(1,.43,.075,1))
    nt = glass.node_tree
    mix = nt.nodes.new('ShaderNodeMixShader')
    mix.inputs[0].default_value = .22
    nt.links.new(nt.nodes.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[1])
    nt.links.new(nt.nodes['Principled BSDF'].outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],nt.nodes['Material Output'].inputs['Surface'])
    brass = material('09b fine amber edge',(.49,.24,.051),.33,.43,.72)
    corn = granular('09b gilded popped kernels',(.43,.16,.006),(.98,.60,.061),39,.63)
    golden = material('09b honey lit corn case',(.67,.31,.025),.26,.04,1.3)
    carpet = granular('09b merlot wool',(.053,.0025,.006),(.13,.008,.019),46,.97)
    value(carpet,'Specular IOR Level',.09)
    for o in sc.objects:
        n = o.name
        if o.type == 'LIGHT' and not o.hide_render:
            if n.startswith('Pass4 action pool snack'):
                o.data.energy = 0
            elif n.startswith('Pass4 action pool'):
                o.data.energy *= .045
            elif n.startswith('B104 menu board wash'):
                o.data.energy *= .04
            elif n.startswith('09 | tungsten practical'):
                o.data.color = (1,.56,.18)
                o.data.energy *= .71
            elif n.startswith(('Fir 06 | lower skirt warm spill','07 | amber light')):
                o.data.energy /= .64
            elif n.startswith('B104c claw showcase spill'):
                o.data.color = (.38,.51,1) if n.endswith('west') else (1,.24,.52)
            continue
        if n.startswith('P9 clear tinted storefront'):
            assign(o,glass)
        elif n in ('Back bar worktop','partition_right plaster'):
            assign(o,worktop)
        elif n.startswith(('Popper red crown','Nacho warmer lid')):
            assign(o,enamel)
        elif n.startswith('Popper warming lamp'):
            assign(o,golden)
        elif n == 'Soda fountain':
            assign(o,metal)
        elif n.startswith('Fresh popcorn'):
            assign(o,corn)
        elif n in ('Main lobby carpet','Left corridor carpet','Right corridor carpet','P10 corridor carpet runner'):
            assign(o,carpet)
        elif n.startswith(('Ticket desk cyan edging','Snack counter neon','Concession counter neon')):
            assign(o,brass)
    # Both state materials are resolved by name by the A/B neon circuit.
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        n = m.name.lower()
        if 'loop neon' in n and ('wall tube' in n or 'pink perimeter' in n):
            value(m,'Base Color',(.71,.32,.045,1))
            value(m,'Emission Color',(1,.48,.082,1))
            value(m,'Emission Strength',1.8)
        elif 'fir 06 lit glass' in n or 'fir 06 hot tungsten' in n or 'fir 06 star gold light' in n:
            value(m,'Emission Color',(1,.42,.056,1))
            value(m,'Emission Strength',5.3 if 'glass' in n else 13)
        elif 'fir 06 star folded gold' in n:
            value(m,'Emission Color',(1,.47,.065,1))
            value(m,'Emission Strength',4)
    for u in (3.85,5.75,7.70,10.6,12.2):
        lamp(coll,'09b | vestibule transom practical',(u,-8.84,1.17),58,(1,.50,.15),.53)


def dress(sc,coll):
    p = finishes()
    p['lamp'] = material('09b pendant amber filament',(1,.53,.092),.25,.04,5.5)
    p['red'] = material('09b ruby lacquer',(.43,.009,.012),.22,.42)
    for o in list(sc.objects):
        n = o.name
        if n.startswith('09 | suspended'):
            o.scale.x *= 1.52
            o.scale.z *= 1.52
            for slot in o.material_slots:
                if slot.material and '09 lamp' in slot.material.name:
                    slot.material = p['lamp']
        elif n.startswith('09 | static sill ice'):
            o.scale.z *= 1.75
            o.scale.x *= 1.3
        elif n.startswith(('09 | baubles and fairy','09 | wrapped parcel')):
            o.hide_render = True
        elif n.startswith(('scalloped fir, glass baubles','folded velvet loop','notched ribbon tail','rear fascia','individual warm miniature bulb lenses','individually mounted Christmas glass','pendant multicolor lamps')):
            if o.type == 'MESH' and not o.hide_render:
                trim_faces(o,lambda q: -.48<q.x<.42 and -9.1<q.y<-4.4 and 1.52<q.z<3.6)
    def swag(m):
        pts = []
        for i in range(91):
            u = 7.30*i/90
            z = -.16*abs(math.sin(u*math.pi/1.82))
            pts.append((u,0,z))
            if i%5:
                if i%2 == 0:
                    m.egg((u,-.013,z),(.021,.021,.024),'lamp')
                continue
            r = .127 if i%10 else .146
            m.rod((u,0,z),(u,0,z-.072),.012,'gold')
            m.disc(u,0,z-.093,.031,.033,'gold')
            m.egg((u,0,z-.088-r),(r,r,1.04*r),'red' if i%10==0 else 'gold')
        m.wire(pts,.017,'gold')
    make(coll,p,'09b | red and gold bauble swag',swag,(5.29,-3.85,1.91))
    # Locations ordered along the visible skirt. Different stocks and cross-tied bows.
    fabrics = {
        'ruby':(.47,.007,.012),'emerald':(.005,.36,.069),'gold paper':(.70,.40,.044),
        'wine':(.24,.012,.046),'ivory tape':(.94,.73,.32)
    }
    for k,color in fabrics.items():
        p[k] = material('09b '+k,color,.37,.09)
    parcels = [(12.83,5.58,.266,.245,'ruby','ivory tape'),(12.83,5.99,.23,.34,'emerald','ivory tape'),
               (12.82,6.41,.25,.23,'gold paper','wine'),(12.80,6.82,.245,.33,'wine','ivory tape'),
               (12.58,7.18,.228,.22,'emerald','gold paper')]
    for i,(u,v,w,h,body,ribbon) in enumerate(parcels):
        stock = dict(p,gold=p[ribbon])
        make(coll,stock,'09b | wrapped gift '+str(i+1),lambda m:present(m,w,h,body),
             (u,-v,.03),i*.27,'xmas_tree')


def roof_party(sc,coll):
    stocks = finishes()
    fur = stocks['fur']
    value(fur,'Base Color',(.165,.118,.089,1))
    value(fur,'Metallic',0)
    value(fur,'Roughness',.91)
    value(fur,'Emission Strength',0)
    old = sc.objects['09 | rooftop toy sack']
    old.hide_render=True
    canvas=material('09b oxblood toy sack',(.31,.011,.024),.90,0,0,.32)
    def sack(m):
        rows=[]
        for z,r,bend in [(0,.18,0),(.06,.27,-.015),(.29,.30,-.04),(.43,.245,-.03),
                         (.51,.115,.014),(.57,.083,.045),(.65,.144,.069),(.68,.153,.083)]:
            row=[]
            for j in range(32):
                a=j*math.tau/32
                fold=1+.088*math.cos(7*a+.7*z)+.045*math.cos(3*a)
                row.append((bend+r*fold*math.cos(a),r*.79*fold*math.sin(a),
                            z+(.029 if z>.6 else .008)*math.sin(5*a)))
            rows.append(row)
        m.rings(rows,canvas)
        m.disc(.04,0,.543,.028,.098,'gold')
        m.wire([(.06,-.078,.55),(.19,-.12,.50),(.20,-.13,.37)],.014,'gold')
        m.wire([(.06,-.078,.55),(-.012,-.12,.42),(.008,-.15,.38)],.012,'gold')
        m.egg((.083,0,.674),(.123,.091,.018),'black')
        m.block((.09,-.018,.691),(.117,.089,.092),'green')
        m.block((.09,-.018,.695),(.022,.094,.096),'gold')
    make(coll,stocks,'09b | gathered toy sack',sack,old.location,scale=1.13)

def main():
    sc = bpy.context.scene
    setup(sc)
    coll = bpy.data.collections.new('Revision 09b | warm cinema in winter')
    sc.collection.children.link(coll)
    street(sc)
    interior(sc,coll)
    dress(sc,coll)
    architecture(sc,coll,granular,assign)
    roadway(sc,coll)
    roof_party(sc,coll)
    lamp(coll,'09b | warm-white tree display fill',(13.78,-7.19,1.22),47,(1,.80,.52),.76)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'lobby09b.blend'),compress=True)
    capture(sc,'beauty09b',OUT,1280,128)


if __name__ == '__main__':
    main()
