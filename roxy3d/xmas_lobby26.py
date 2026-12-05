"""Holiday dressing on a copy of the Brief 104 production scene."""
import json
import math
import re
import bpy
from mathutils import Vector
from build_blockout_xmas01 import ART, INPUT, SHOPS, Z
from xmas_geometry26 import Mesh, UP, garland, material, palette, tree, wreath
from xmas_items26 import fireplace, lettering, menu, poster_hat

GIFTS=[(12.62,6.98),(12.84,6.92),(12.48,7.06)]


def snow_material(mode):
    """Broken coverage in world metres. Thin wheel ruts expose the reflective original road."""
    m=material('settled snow | '+mode,(.30,.37,.48),.82,0,.13,.2)
    nt=m.node_tree
    shader=nt.nodes.get('Principled BSDF')
    def connect(value,target):
        if isinstance(value,(int,float)):
            target.default_value=value
        else:
            nt.links.new(value,target)
    def op(name,a,b=0):
        node=nt.nodes.new('ShaderNodeMath')
        node.operation=name
        connect(a,node.inputs[0])
        connect(b,node.inputs[1])
        return node.outputs[0]
    geo=nt.nodes.new('ShaderNodeNewGeometry').outputs['Position']
    sep=nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(geo,sep.inputs[0])
    x=sep.outputs['X']
    v=op('MULTIPLY',sep.outputs['Y'],-1)
    def noise(scale):
        n=nt.nodes.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value=scale
        n.inputs['Detail'].default_value=4.2
        nt.links.new(geo,n.inputs['Vector'])
        return n.outputs['Fac']
    coarse,fine=noise(1.7),noise(24)
    tint=nt.nodes.new('ShaderNodeValToRGB')
    colors={'roof':(.025,.038,.061),'cap':(.087,.132,.190),
            'road':(.074,.10,.138),'walk':(.124,.17,.22)}
    color=colors[mode]
    for el,factor,pos in zip(tint.color_ramp.elements,(.90,1.10),(.26,.72)):
        el.position=pos
        el.color=tuple(component*factor for component in color)+(1,)
    nt.links.new(fine,tint.inputs[0])
    for key in ['Base Color','Emission Color']:
        nt.links.new(tint.outputs[0],shader.inputs[key])
    shader.inputs['Emission Strength'].default_value={'roof':.235,'cap':.29,'road':.145,'walk':.16}[mode]
    if mode in ('roof','cap'):
        return m
    if mode=='road':
        # The four traveled strips are wet dielectric in the street surface.
        drift=op('MULTIPLY',op('SUBTRACT',coarse,.5),.135)
        vj=op('ADD',v,drift)
        dist=None
        for trace in [10.71,11.29,12.46,13.04]:
            d=op('ABSOLUTE',op('SUBTRACT',vj,trace))
            dist=d if dist is None else op('MINIMUM',dist,d)
        edge=op('SUBTRACT',dist,op('ADD',.144,op('MULTIPLY',fine,.050)))
        cover=op('MINIMUM',1,op('MULTIPLY',op('MAXIMUM',0,edge),11.0))
        cover=op('MULTIPLY',cover,op('ADD',.53,op('MULTIPLY',coarse,.61)))
        under=nt.nodes.new('ShaderNodeBsdfPrincipled')
        under.inputs['Base Color'].default_value=(.012,.013,.017,1)
        under.inputs['Roughness'].default_value=.15
        under.inputs['IOR'].default_value=1.36
        under.inputs['Coat Weight'].default_value=.29
        under.inputs['Coat Roughness'].default_value=.14
        bump=nt.nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value=.11
        bump.inputs['Distance'].default_value=.009
        nt.links.new(fine,bump.inputs['Height'])
        nt.links.new(bump.outputs[0],under.inputs['Normal'])
    else:
        under=nt.nodes.new('ShaderNodeBsdfTransparent')
        cover=op('MINIMUM',1,op('ADD',.14,op('MULTIPLY',coarse,1.25)))
        for lo,hi in [(-.17,2.90),(7.2,11.8)]:
            inside=op('MULTIPLY',op('GREATER_THAN',x,lo),op('LESS_THAN',x,hi))
            inside=op('MULTIPLY',inside,op('LESS_THAN',v,10.22))
            cover=op('MULTIPLY',cover,op('SUBTRACT',1,inside))
    mix=nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(cover,mix.inputs[0])
    nt.links.new(under.outputs[0],mix.inputs[1])
    nt.links.new(shader.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],nt.nodes.get('Material Output').inputs['Surface'])
    return m


def snow_surfaces(scene,coll):
    mats={k:snow_material(k) for k in ['cap','roof','walk','road']}
    accum={k:Mesh() for k in mats}
    for ob in list(scene.objects):
        n=ob.name.lower()
        if re.search('periodic wet micro impacts|edge drips and impact crowns|standing water|flowing (street|alley|multiplex|apartment)|shallow rainwater|rainwater pool|water bead|rain film|puddle ring|rain streak',n) or ob.get('cloud_group')=='weather':
            ob.hide_render=True
            continue
        if ob.type!='MESH' or ob.hide_render or not ob.visible_camera:
            continue
        mode=None
        if n=='wet street':
            mode='road'
        elif n.startswith(('wet paving slab','curb stone','p8 opposite curb','p8 opposite paved sidewalk','p8 right service alley','d6 broken heaved alley ground')):
            mode='walk'
        elif re.search('gravel roof|continuous .*roof|multiplex wet roof|cafe roof|roof access hut cap|roof hatch lid|roof sign weathered back',n):
            mode='roof'
        elif re.search('shelter deep steel roof|shop awning|cafe striped awning|cabge soaked awning|p8 window sill|storefront wet sill|roof billboard edge|rooftop ac case|hvac (cabinet|unit|duct|fan)|ac fan grille|mechanical fan guard|roof ventilator|roof vent cap|parapet cap|coping|m80 roof inset|m80 top .*lip',n):
            mode='cap'
        if not mode:
            continue
        mw=ob.matrix_world
        normal=mw.to_3x3().inverted_safe().transposed()
        evaluated=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        mesh=evaluated.data
        roof_mid=sum((mw@Vector(pt)).z for pt in evaluated.bound_box)/8
        for f in mesh.polygons:
            # Some legacy cubes have reversed winding. Select by elevation as well as slope.
            if abs((normal@f.normal).normalized().z)<.45 or (mw@f.center).z<roof_mid-.0001:
                continue
            pts=[mw@mesh.vertices[i].co+UP*.014 for i in f.vertices]
            accum[mode].add(pts,[tuple(range(len(pts)))],mats[mode])
    for k,mesh in accum.items():
        assert mesh.faces,k
        mesh.finish('snow caught on '+k,coll)
    ridges=Mesh()
    for v in [10.52,11.0,12.0,12.75,13.55]:
        for i in range(260):
            x=-10+i*.133
            y=-v+.022*math.sin(4.8*x)
            rad=(.098 if v in [10.52,13.55] else .060)*(.92+.26*math.sin(7*x)+.13*math.cos(3.43*x))
            ridges.oval((x,y,.019),(.12,rad,rad*.66),mats['cap'],9,4)
    ridges.finish('broken plow ridges at both curbs',coll)
    caps=Mesh()
    ads=json.loads((ART/'out10t/manifest.json').read_bytes())['ad_surfaces']
    for ad in ads:
        if ad['name'] in ['wcat','eatfresh']:
            lo,hi=ad['along']
            z=(ad['z_px'][1]+2.5)/Z
            caps.box((ad['offset'],-(lo+hi)/2,z),(.078,hi-lo,.030),mats['cap'])
    caps.finish('billboard top rails | caught snow',coll)


def reflected_practicals(coll):
    # Glossy-ray proxies of street-facing practicals for the wet tracks.
    for name,color,start,end,v,z in [
        ('magenta fascia',(.91,.028,.29),2.1,4.0,9.40,1.12),
        ('cyan sign',(.025,.51,.73),4.3,6.65,10.68,1.08),
        ('marquee tungsten',(1,.46,.095),6.5,9.3,10.22,1.14)]:
        mesh=Mesh()
        light=material('reflected '+name,color,.3,0,3.8)
        mesh.box(((start+end)/2,-v,z),(end-start,.025,.085),light)
        ob=mesh.finish('wet-track reflection | '+name,coll)
        for ray in ['camera','diffuse','transmission','volume_scatter','shadow']:
            setattr(ob,'visible_'+ray,False)


def decorate(scene):
    def collection(name):
        coll=bpy.data.collections.new('Christmas | '+name)
        scene.collection.children.link(coll)
        return coll
    meta=json.loads((INPUT/'lobby104/bundle104/bundle/pipe/production.json').read_bytes())['brief104']
    for label in ['leader','marquee']:
        for name in meta[label]['meshes']:
            scene.objects[name].visible_camera=True
    p=palette()
    coll=collection('street snow and plowed lanes')
    snow_surfaces(scene,coll)
    reflected_practicals(coll)
    tree(collection('bench-end fir'),p,(12.72,-6.65,.015),.78,3.12)
    coll=collection('marquee front and east return')
    for a,b,count in [((7.2,-10.25,2.10),(11.8,-10.25,2.10),6),
                      ((11.84,-10.22,2.10),(11.84,-9,2.10),2)]:
        a,b=Vector(a),Vector(b)
        for i in range(count):
            garland(coll,p,a.lerp(b,i/count),a.lerp(b,(i+1)/count),
                    .105,.098,'pine below lower marquee rail',False,bows=True)
    coll=collection('entrance, doors and concessions')
    for u in [4.8,8.2,11.2]:
        wreath(coll,p,(u,-.10,2.235),.16,(1,0,0))
        garland(coll,p,(u-.72,-.10,2.036),(u+.72,-.10,2.036),.09,.067,'door transom',bows=True)
    for u in [5.45,12.20]:
        wreath(coll,p,(u,-9.075,1.63),.17,(1,0,0))
    for lo,hi in [(5.6,7.6),(7.6,9.6),(9.6,11.6)]:
        garland(coll,p,(lo,-4.63,.47),(hi,-4.63,.47),.071,.041,'counter swag')
    for v in [6,7.4]:
        garland(coll,p,(4.42,-v-.39,1.10),(4.42,-v+.39,1.10),.038,.030,'ticket transom')
    coll=collection('painted shop-window C9 bulbs')
    bulbs=Mesh()
    colors=[material('C9 '+name,rgb,.25,0,4.8) for name,rgb in [
        ('ruby',(.92,.043,.023)),('amber',(1,.41,.035)),('green',(.05,.46,.14)),('blue',(.055,.31,.65))]]
    for name,lo,hi,v,z in SHOPS:
        front=-v-.18
        pts=[Vector((lo,front,z-.14*i)) for i in (3,2,1)]
        pts.extend(Vector((lo+(hi-lo)*i/7,front,z-.026*math.sin(math.pi*i/7))) for i in range(8))
        pts.extend(Vector((hi,front,z-.14*i)) for i in (1,2,3))
        bulbs.line(pts,.007,p['cord'])
        for i,pt in enumerate(pts):
            bulbs.tube(pt,pt-UP*.029,.009,.009,p['cord'])
            bulbs.oval(pt-UP*.050,(.030,.030,.046),colors[i%4])
    bulbs.finish('four window lamp strings',coll)
    poster_hat(collection('portrait'),p)
    with bpy.data.libraries.load(str(INPUT/'items-b/items_b03.blend'),link=False) as (available,parts):
        assert 'A04 j6' in available.collections
        parts.collections=['A04 j6']
    poster=parts.collections[0]
    scene.collection.children.link(poster)
    mount=next(ob for ob in poster.objects if ob.type=='EMPTY')
    label=Mesh()
    label.box((0,-.038,.132),(.47,.008,.085),p['red'])
    label.finish('J6 | cranberry paper sticker',poster).parent=mount
    title=lettering(poster,'J6 | holiday sticker','CHRISTMAS',(0,-.044,.132),.41,.054,p['ivory'])
    title.parent=mount
    fireplace(collection('CRT screen insert'))
    coll=collection('concession readerboards')
    menu(coll,p,'SODA',1181.5,594,105,['EGGNOG SLOP  $2.75','CODE DESTINY: 0% OFF'])
    menu(coll,p,'NACHOS',1298.5,652.5,109,['HOT COCOA  $3.25','NOTHINGBURGER STOCKING'])
    from xmas_snow26 import holiday_lobby
    holiday_lobby(scene,collection('Christmas | drifts and festive street'))
    scene['xmas.tree']=json.dumps({'tree':[12.72,6.65],'look':[11.68,7.18],'santa':[12.45,7.35],'gifts':GIFTS})
