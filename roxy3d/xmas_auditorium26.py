"""Holiday wall and stage dressings traced at the fixed camera and built on their mounts."""
import math
import bpy
from mathutils import Vector
from xmas_geometry26 import Mesh, UP, material
from xmas_projection26 import Paint


def decorate(scene,coll):
    paint=Paint(scene,'up')
    scene.view_settings.look='None'
    wall=(0,.32)
    stage=(1,-.60)
    # Continuous paired pine ropes, five separate physical spans and three wreaths.
    spans=[
        [(127,246),(139,228),(154,198)],
        [(154,198),(163,212),(178,222),(191,224),(205,218),(221,195),(233,166)],
        [(233,166),(243,183),(257,191),(272,190),(287,182),(302,168),(326,125)],
        [(326,125),(339,145),(350,153),(365,153),(380,142),(390,124),(400,106)],
        [(400,106),(418,111),(432,99),(450,78)]]
    for path in spans:
        for dy,width in [(6,4.1),(-1,4.8)]:
            paint.stroke(coll,'banked double balsam wall swag',[(x,y+dy) for x,y in path],
                         width,wall,bulbs=True)
    for x,y in [(154,198),(233,166),(326,125),(450,78)]:
        paint.bow(coll,(x,y),10,wall)
    paint.stroke(coll,'hanging pine at last wall bracket',[(450,81),(459,104),(463,136),(464,161)],
                 [6,6,5,3],(1,-.16),bulbs=True)
    for x,y in [(192,179),(273,145),(363,103)]:
        ring=[(x+13.8*math.cos(i*math.tau/36),y+15.0*math.sin(i*math.tau/36))
              for i in range(37)]
        paint.stroke(coll,'bauble wreath',ring,4.8,wall,bulbs=True)
        paint.bow(coll,(x+1,y+12),13,wall)
    for a,b in zip([(499,206),(542,224),(592,247),(642,269),(688,293)],
                   [(542,224),(592,247),(642,269),(688,293),(737,316)]):
        pts=[(a[0]+(b[0]-a[0])*i/20,a[1]+(b[1]-a[1])*i/20+9*math.sin(math.pi*i/20)) for i in range(21)]
        paint.stroke(coll,'stage apron pine and glass berries',pts,4.5,stage,bulbs=True)
        paint.bow(coll,a,6.8,stage)
    paint.bow(coll,(737,316),7,stage)
    # Brass flowerpots and three tiers of individually editable pointed bracts.
    brass=material('hammered brass planter',(.63,.31,.05),.28,.65)
    bract=material('poinsettia red bract',(.52,.018,.018),.65)
    for k,(x,y,r) in enumerate([(470,204,13),(485,211,9),(753,355,11),(765,362,7)]):
        pot=Mesh()
        base=paint.at(x,y,(2,.30))
        pot.tube(base,base+UP*.50,r*.014,r*.020,brass,24)
        paint.coat(pot.finish('hammered pot '+str(k+1),coll),'brass planter')
        leaves=Mesh()
        for tier in range(3):
            for i in range(11):
                a=math.tau*i/11+tier*.47
                d=Vector((math.cos(a),math.sin(a),0))
                side=d.cross(UP)
                l=(.040*r)*(1-tier*.21)*paint.rng.uniform(.77,1.10)
                c=base+UP*(.59+tier*.11)
                mid=c+d*l*.55
                leaves.add([c,mid+side*l*.30,mid+UP*.065,c+d*l-UP*.085,mid-side*l*.30],
                           [(0,1,2),(1,3,2),(2,3,4),(0,2,4)],bract)
        paint.coat(leaves.finish('poinsettia bracts '+str(k+1),coll),'poinsettia bracts')
    # Each head has a domed cluster of overlapping bracts above the leaf rosette.
    for x,y,r in [(470,178,14),(485,190,10),(753,342,12),(765,351,7)]:
        paint.stroke(coll,'dense scarlet flower head',[(x,y-r*.56),(x,y-r*.25),(x,y),(x,y+r*.48)],
                     [r*.27,r*.78,r,r*.44],(1,-.95),'poinsettia bracts')
    for ob in list(bpy.data.collections['Christmas | stage-right tree'].objects):
        if 'branch' in ob.name or 'ornament' in ob.name:
            paint.coat(ob,'fir and ornaments')
    # Real spill from warm house practicals; the house-down dimmer leaves the red exit light.
    for i,(x,y,z,watts) in enumerate([(1,-3,4.6,90),(1,-7,4.9,95),(1,-11,5.1,95),
                                      (1,-14,5.4,80),(5,-1.2,2.1,58),(11,-1.3,1.9,65),
                                      (16,-1.2,1.6,48),(9,-8,5.5,850)]):
        light=bpy.data.lights.new('Holiday practical spill '+str(i+1),'POINT')
        light.color=(1,.52,.19)
        light.shadow_soft_size=.9
        ob=bpy.data.objects.new(light.name,light)
        coll.objects.link(ob)
        ob.location=(x,y,z)
        for f,level in [(1,watts*1.35),(2,watts*.13)]:
            light.energy=level
            light.keyframe_insert(data_path='energy',frame=f)
    # Keep the original depth meshes. The textile dye on the wall uses a low-frequency
    # wash; holiday details belong to the separate wreaths and ropes in front of it.
    for ob in list(scene.objects):
        if ob.type!='MESH' or ob.hide_render or not ob.visible_camera:
            continue
        name=ob.name.lower()
        if ('acoustic fabric pleat' in name or 'screen flank fabric pleat' in name
            or 'restored acoustic pleat' in name or 'screen wall exact shell' in name or 'emergency wall shell' in name):
            kind='acoustic cloth wash'
        elif name.startswith(('stage within approved footprint','stage carpet top','stage recessed footlight lip')):
            kind='stage carpet'
        elif ('purple backs' in name or 'seat cushion' in name or 'front and cross aisle carpet' in name
              or 'tread carpet' in name or 'corridor carpet' in name or 'carpet top exact elevation' in name
              or name.startswith(('c88 corridor floor','c88 central runner','c88 far wall plum plaster'))):
            kind='seat and aisle fabric'
        else:
            continue
        if ob.data.users>1:
            ob.data=ob.data.copy()
        paint.coat(ob,kind)
    # Dark backing of the miniature: camera rays only, preserving the original world bounce.
    world=scene.world.node_tree
    output=next(n for n in world.nodes if n.type=='OUTPUT_WORLD' and n.is_active_output)
    original=output.inputs['Surface'].links[0].from_socket
    backing=world.nodes.new('ShaderNodeBackground')
    backing.inputs['Color'].default_value=(.0011,.0011,.0018,1)
    for frame,value in [(1,1.0),(2,.26)]:
        backing.inputs['Strength'].default_value=value
        backing.inputs['Strength'].keyframe_insert(data_path='default_value',frame=frame)
    mix=world.nodes.new('ShaderNodeMixShader')
    world.links.new(world.nodes.new('ShaderNodeLightPath').outputs['Is Camera Ray'],mix.inputs[0])
    world.links.new(original,mix.inputs[1])
    world.links.new(backing.outputs[0],mix.inputs[2])
    world.links.new(mix.outputs[0],output.inputs['Surface'])
    paint.end(coll)
