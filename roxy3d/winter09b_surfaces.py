"""World-space receivers and practicals for the winter street and foyer."""
import math
import random

import bpy

from xmas_geometry26 import Mesh, material


def pebbled(mat, scale, depth, stretch=(1,1,1)):
    nt = mat.node_tree
    position = nt.nodes.new('ShaderNodeNewGeometry').outputs['Position']
    vector = nt.nodes.new('ShaderNodeVectorMath')
    vector.operation = 'MULTIPLY'
    nt.links.new(position,vector.inputs[0])
    vector.inputs[1].default_value = stretch
    n = nt.nodes.new('ShaderNodeTexNoise')
    nt.links.new(vector.outputs[0],n.inputs['Vector'])
    n.inputs['Scale'].default_value = scale
    n.inputs['Detail'].default_value = 4.5
    bump = nt.nodes.new('ShaderNodeBump')
    nt.links.new(n.outputs['Fac'],bump.inputs['Height'])
    bump.inputs['Distance'].default_value = depth
    bump.inputs['Strength'].default_value = .43
    for s in nt.nodes:
        if s.type=='BSDF_PRINCIPLED':
            nt.links.new(bump.outputs['Normal'],s.inputs['Normal'])


def roadway(sc,coll):
    ground = [o for o in sc.objects if o.name.startswith(
        ('plowed curb bank','broken salted slush','broken plow ridges')) or o.name in ('Wet street','snow caught on road')]
    bank = bpy.data.materials['Christmas | 09b compacted curb snow']
    salt = bpy.data.materials['Christmas | 09b road salt and churned ice']
    road = sc.objects['snow caught on road'].material_slots[0].material
    for m,scale,dist,stretch in [(bank,7,.065,(1,1,1)),(salt,13,.033,(.7,1,1)),(road,12,.028,(.42,2,1))]:
        pebbled(m,scale,dist,stretch)
    # Loose snow displaced by the four tires, with broken edges and compacted drifts.
    grains = Mesh()
    rng = random.Random(261209)
    chalk = material('09b crushed snow crystals',(.16,.18,.22),.81)
    grit = material('09b icy granules',(.055,.070,.080),.66)
    for i in range(14500):
        u,v = rng.uniform(-5.3,16),rng.uniform(10.36,13.83)
        wander = .06*math.sin(1.7*u+.4*v)+.033*math.sin(4.5*u)
        rut = min(abs(v-track-wander) for track in (10.71,11.29,12.46,13.04))
        if rut < .116 or rng.random() > min(1,(rut-.116)*3.5): continue
        r = rng.uniform(.006,.036)*(1+.38*math.sin(u*3.1+v*5))
        length = r*rng.uniform(1,2.4)
        width = r*rng.uniform(.54,1.05)
        height = rng.uniform(.002,.012)
        rim = [(u+length*math.cos(j*math.tau/6),-v+width*math.sin(j*math.tau/6),.013) for j in range(6)]
        grains.add(rim+[(u+.19*length,-v+.15*width,.013+height)],
                   [(j,(j+1)%6,6) for j in range(6)],chalk if rng.random()<.54 else grit)
    grains.finish('09b | compacted snow between the four wheel tracks',coll)
    for o in ground:
        if o.name.startswith(('plowed curb bank','broken salted slush','broken plow ridges')):
            for face in o.data.polygons:
                face.use_smooth=True
    def practical(name, pos, color, energy, radius, kind):
        data = bpy.data.lights.new(name,kind)
        data.color = color
        data.energy = energy
        if kind=='AREA':
            data.shape = 'RECTANGLE'
            data.size = radius
            data.size_y = 2.45
            data.spread = math.radians(65)
        else:
            data.shadow_soft_size = radius
            data.use_custom_distance = True
            data.cutoff_distance = 1.8
        obj = bpy.data.objects.new(name,data)
        coll.objects.link(obj)
        obj.location = pos
    for u in (-2,4,10,16):
        practical('09b | diffuse winter sky', (u,-12.17,2.65),(.55,.64,.80),73,6.35,'AREA')
    for u in (-3.05,5.1,10.15):
        practical('09b | curb lantern',(u,-10.51,.91),(1,.57,.23),54,.21,'POINT')


def architecture(sc,coll,granular,assign):
    pine = material('09b balsam around corridor lights',(.017,.048,.017),.78)
    brick = granular('09b foyer glazed brick',(.09,.044,.022),(.19,.084,.043),4.3,.81)
    cream = material('09b opal sconce',(.96,.61,.20),.22,.02,3)
    copper = material('09b warm cinema trim',(.43,.21,.03),.36,.41,.42)
    # Select the actual parapet in metres. A shader junction across a long roof face
    # avoids assigning a whole triangle of the roof or billboard to the edge snow.
    original=sc.objects['deep rounded caps | roof'].material_slots[0].material
    edge=original.copy()
    edge.name='Christmas | 09b undressed restroom parapet'
    nt=edge.node_tree
    out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output)
    previous=out.inputs['Surface'].links[0].from_socket
    xyz=nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'],xyz.inputs[0])
    def op(name,a,b=0):
        m=nt.nodes.new('ShaderNodeMath')
        m.operation=name
        for pin,v in zip(m.inputs,(a,b)):
            if isinstance(v,(float,int)): pin.default_value=v
            else: nt.links.new(v,pin)
        return m.outputs[0]
    xedge=op('MINIMUM',1,op('MAXIMUM',0,op('MULTIPLY',op('ADD',xyz.outputs['X'],.23),8)))
    yedge=op('MINIMUM',1,op('MAXIMUM',0,op('MULTIPLY',op('SUBTRACT',-4.39,xyz.outputs['Y']),8)))
    xedge=op('MULTIPLY',xedge,op('MINIMUM',1,op('MAXIMUM',0,op('MULTIPLY',op('SUBTRACT',.51,xyz.outputs['X']),8))))
    yedge=op('MULTIPLY',yedge,op('MINIMUM',1,op('MAXIMUM',0,op('MULTIPLY',op('ADD',xyz.outputs['Y'],9.12),8))))
    bare=nt.nodes.new('ShaderNodeBsdfPrincipled')
    bare.inputs['Base Color'].default_value=(.24,.32,.49,1)
    bare.inputs['Roughness'].default_value=.84
    blend=nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(op('MULTIPLY',xedge,yedge),blend.inputs[0])
    nt.links.new(previous,blend.inputs[1]);nt.links.new(bare.outputs[0],blend.inputs[2])
    nt.links.new(blend.outputs[0],out.inputs['Surface'])
    caseglass=bpy.data.materials.new('09b | clear popper guard glass')
    caseglass.use_nodes=True
    g=caseglass.node_tree
    face=g.nodes['Principled BSDF']
    face.inputs['Base Color'].default_value=(.85,.79,.64,1)
    face.inputs['Metallic'].default_value=.32
    face.inputs['Roughness'].default_value=.22
    fres=g.nodes.new('ShaderNodeFresnel');fres.inputs['IOR'].default_value=1.36
    gm=g.nodes.new('ShaderNodeMixShader')
    attenuate=g.nodes.new('ShaderNodeMath')
    attenuate.operation='MULTIPLY'
    attenuate.inputs[1].default_value=.092
    g.links.new(fres.outputs[0],attenuate.inputs[0])
    g.links.new(attenuate.outputs[0],gm.inputs[0]);g.links.new(g.nodes.new('ShaderNodeBsdfTransparent').outputs[0],gm.inputs[1])
    g.links.new(face.outputs[0],gm.inputs[2]);g.links.new(gm.outputs[0],g.nodes['Material Output'].inputs['Surface'])
    for ob in sc.objects:
        if ob.type != 'MESH' or ob.hide_render: continue
        n = ob.name
        if n.startswith('Popper glass panel'):
            assign(ob,caseglass)
        elif n.startswith('rear fascia holiday mini lights'):
            for s in ob.material_slots:
                if s.material and 'camera paint' in s.material.name:
                    s.material = pine
        elif n.startswith('Plastered cinema wall.'):
            assign(ob,brick)
        elif n.startswith(('Wall sconce','D3 junction sconce diffuser','B104d opal')):
            for slot in ob.material_slots:
                if slot.material and any(k in slot.material.name.lower() for k in ('light','lamp','diffuser','cyan','emiss')):
                    slot.material=cream
        elif n.startswith(('Woven Memphis carpet flecks','P10 corridor carpet runner')):
            if n.startswith('Woven'): ob.hide_render=True
        elif n.startswith(('Lobby carpet piping','P10 insert piping')):
            assign(ob,copper)
        elif n == 'deep rounded caps | roof':
            for slot in ob.material_slots:
                if slot.material==original: slot.material=edge
    glass=bpy.data.materials['Christmas | 09b amber vestibule glass']
    nt=glass.node_tree
    geo=nt.nodes.new('ShaderNodeNewGeometry')
    sep=nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(geo.outputs['Position'],sep.inputs[0])
    height=nt.nodes.new('ShaderNodeMapRange')
    height.inputs['From Max'].default_value=2.1
    nt.links.new(sep.outputs['Z'],height.inputs['Value'])
    gradient=nt.nodes.new('ShaderNodeValToRGB')
    for e,z,a in zip(gradient.color_ramp.elements,(0,1),(.26,.24)):
        e.position=z
        e.color=(a,a,a,1)
    for z,a in [(.15,.16),(.45,.065),(.78,.145)]:
        gradient.color_ramp.elements.new(z).color=(a,a,a,1)
    nt.links.new(height.outputs['Result'],gradient.inputs['Fac'])
    nt.links.new(gradient.outputs[0],nt.nodes['Mix Shader'].inputs[0])
    # Put the glass sparkle into real interior highlights, including the concession cases.
    for u in (6.32,7.38):
        name='09b | corn warmer'
        data=bpy.data.lights.new(name,'POINT')
        data.energy=5
        data.color=(1,.61,.17)
        data.shadow_soft_size=.105
        ob=bpy.data.objects.new(name,data)
        coll.objects.link(ob)
        ob.location=(u,-3.31,.805)
