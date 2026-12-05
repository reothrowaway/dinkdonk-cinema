"""Job 25. Launch through regular Python: build_blockout_xmas01.py lobby|aud.

Claim the render slot in ../standby/WORKING-ON.md first. The launcher checks
the other reservations, disk and active Blender processes before each room.
Only the selected production scene is opened, and only the local copy saved.
"""
import csv
import hashlib
import json
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ART = Path(__file__).resolve().parent
LIVE = ART.parents[1] / 'standby'
INPUT = LIVE / 'roxy3d'
OUT = ART / 'xmas'
Z = 73.48469228349535
SOURCES = {'lobby': 'lobby104/bundle104/bundle/pipe/scene.blend',
           'aud': 'aud-moody/roxy_cinema_moody04.blend'}
COLORS = {'A': '44e4b7', 'B': 'ffab57', 'snow': 'a6e2ff', 'slush': '405471',
          'dry': '8b869e', 'bulbs': 'ffda72', 'wreath': 'ff799a',
          'life': 'dc99ff', 'page': 'f8f3e8', 'former': 'bda6ae'}
TREES = {'lobby': [(12.72, 6.65, .015, .42, 1.62), (3.58, 8.61, .015, .38, 1.36)],
         'aud': [(16.83, .48, 24/Z, .64, 1.50), (.61, 17.22, 0, .36, 1.12)]}
ROUTES = [[(9.50, 9.45), (10.015, 8.275), (12.19, 6.95)],
          [(9.50, 9.45), (8.985, 8.275), (6.945, 8.215), (4.10, 8.68)]]
LOOK = [(11.68, 7.18), (4.66, 8.63)]
SHOPS = [('Video rental', -4.69, -2.80, 8.82, .47),
         ('Cafe Luna', -7.37, -5.28, 7.49, .67),
         ('Corner / Noodles', -1.20, -.18, 8.93, .69),
         ('CABGE', -2.53, -1.80, 8.92, .70)]


def project(room, u, v, z):
    k, ox, oy = (1, 900, 350) if room == 'lobby' else (2**-.5, 890, 370)
    return ox + k*60*(u-v), oy + k*(30*(u+v)-z*Z)


def corners(u0, v0, u1, v1, z):
    return [(u0,v0,z), (u1,v0,z), (u1,v1,z), (u0,v1,z)]


def world(point):
    u, v, z = point
    return (u, -v, z)


def make_plan(room):
    """All vertices use room u/v metres and height in metres, including annotations."""
    pieces, labels = [], []

    def line(name, key, points, radius=.025, closed=False):
        pieces.append((name, key, 'line', points, (radius, closed)))

    def patch(name, key, bounds, z):
        pieces.append((name, key, 'face', corners(*bounds, z), ()))

    def ring(name, key, at, radius, wall=None):
        u, v, z = at
        pts = []
        for i in range(32):
            x = radius*math.cos(math.tau*i/32)
            y = radius*math.sin(math.tau*i/32)
            pts.append((u + (0 if wall == 'u' else x), v + (x if wall == 'u' else y if not wall else 0),
                        z + (y if wall else 0)))
        line(name, key, pts, .028, True)

    def mark(text, key, at, offset=(0, 0)):
        labels.append((text, key, project(room, *at), offset))

    for i, (u, v, z, diameter, height) in enumerate(TREES[room]):
        key = 'AB'[i]
        radius = diameter/2
        base = [(u+radius*math.cos(math.tau*j/16), v+radius*math.sin(math.tau*j/16), z) for j in range(16)]
        pieces.append(('Tree '+key, key, 'cone', base+[(u,v,z+height)], ()))
        line('Stand / '+key, key, corners(u-radius,v-radius,u+radius,v+radius,z+.012), .018, True)
        mark(key, key, (u,v,z+height), (12,-14))
        if room == 'lobby':
            gift_u = u + (-.16 if i == 0 else .13)
            footprint = corners(gift_u-.09,v+.02,gift_u+.09,v+.16,z+.01)
            pieces.append(('Gift '+key, 'wreath', 'box', footprint, (.14,)))
            line('Santa / out and back '+key, key, [(a,b,.055) for a,b in ROUTES[i]], .025)
            ring('Chatter stop '+key, 'life', (*LOOK[i],.055), .16)
    if room == 'lobby':
        # Exposed near sidewalk is split around the two overhead structures.
        for i,(lo,hi) in enumerate([(-9,-.17),(2.90,7.2),(11.8,20)]):
            patch('Exposed near walk '+str(i), 'snow', (lo,9.20,hi,10.48), .023)
        for lo,hi in [(-.17,2.9),(7.2,11.8)]:
            patch('Exposed curb strip '+str(lo), 'snow', (lo,10.23,hi,10.48), .023)
        patch('Far walk', 'snow', (-9,13.66,20,16.3), .023)
        for v in [10.50,13.55]:
            patch('Snowbank '+str(v),'snow',(-9,v,20,v+.13),.07)
        patch('Slushy carriageway','slush',(-9,10.64,20,13.5),.012)
        for v in [11,12.75]:
            for wheel in [-.29,.29]:
                line('Wheel track','dry',[(-9,v+wheel,.022),(20,v+wheel,.022)],.018)
        for name,bounds,h in [('Glass canopy',(7.2,9,11.8,10.2),3.055),
                              ('Shelter',(-.17,9.08,2.90,10.21),102/Z)]:
            patch(name+' / catch','snow',bounds,h+.012)
            line(name+' / no fall below','dry',corners(*bounds,.05),.04,True)
        for lo,hi,v,h in [(-4.82,-2.62,9.09,36/Z),(-7.45,-5.20,7.78,48/Z),(-2.57,-1.38,9.20,50/Z)]:
            line('Awning snow lip','snow',[(lo,v,h),(hi,v,h)],.035)
        ads = json.loads((ART/'out10t/manifest.json').read_bytes())['ad_surfaces']
        for ad in ads:
            if ad['name'] in ('wcat','eatfresh'):
                line(ad['name']+' top cap','snow',[(ad['offset'],v,(ad['z_px'][1]+2)/Z) for v in ad['along']],.035)
        for name,bounds,h in [('West roof',(-5,-1,-1.2,8.7),235/Z),
                              ('Billboard tower',(6,-5,16,-1),465/Z),
                              ('Annex',(15,.5,17.5,6.5),58/Z)]:
            line(name+' / exposed ledges','snow',corners(*bounds,h+.045),.065,True)
        for u in [-4.55,-3.7,-2.85,-2]:
            for z in [75,130,185]:
                line('Snow on sill','snow',[(u-.29,8.82,(z-2)/Z),(u+.29,8.82,(z-2)/Z)],.029)
        # A few representative fall lines distinguish airborne flakes from snow cover.
        for u,v in [(3.9,9.55),(5.4,11.7),(7.5,12.3),(2.4,14.4)]:
            for h in [.37,.83,1.29]:
                line('Falling snow / exposed air','snow',[(u-.05,v,h+.17),(u,v,h)],.016)
        line('Dry public carpet','dry',corners(3.2,3.55,12.95,8.87,.03),.025,True)
        for h in [2.08,3.075]:
            line('Canopy fascia / bulb run','bulbs',[(7.2,9,h),(7.2,10.22,h),(11.8,10.22,h),(11.8,9,h)],.035)
        line('Snack counter front','bulbs',[(5.6,4.63,.47),(8.6,4.63,.39),(11.6,4.63,.47)],.033)
        for v in [6,7.4]:
            line('Cashier transom','bulbs',[(4.42,v-.39,1.10),(4.42,v+.39,1.10)],.03)
        for u in [4.8,8.2,11.2]:
            line('Screen frame','bulbs',[(u-.80,.09,1.32),(u-.80,.09,2.035),(u+.80,.09,2.035),(u+.80,.09,1.32)],.028)
            ring('Screen wreath','wreath',(u,.10,2.235),.16,'v')
        for v in [4,6.4]:
            ring('Former door / proposal only','former',(.09,v,1.86),.19,'u')
        for u in [8.19,10.81]:
            ring('Entrance wreath on fixed return','wreath',(u,9.08,1.77),.17,'v')
        for name,lo,hi,v,z in SHOPS:
            line(name+' / window bulbs','bulbs',[(lo,v,z-.20),(lo,v,z),(hi,v,z),(hi,v,z-.20)],.025)
        line('Snowball playing area','life',corners(3.42,9.29,6.20,10.14,.055),.043,True)
        mark('Fight','life',(5.8,9.8,.04),(-5,17))
        mark('Flakes','snow',(5.4,11.7,.74),(-15,18))
        mark('Dry','dry',(7.65,5.75,.05),(0,-4))
        mark('Shops','bulbs',(-2.15,8.95,.72),(10,-18))
        mark('3 doors','wreath',(8.2,.10,2.235),(15,-13))
        mark('2 former','former',(.09,5.2,1.86),(-15,-18))
        labels.extend([('TV','page',(1026,573),(8,-18)),('J6','page',(797,330),(0,-14)),
                       ('Portrait','page',(869,509),(-27,-13)),('Marquee','page',(859,744),(-14,18))])
        for text,at,offset in [('Cashiers',(3.45,7.4,.68),(-20,17)),('Clerks',(8.2,3.75,.68),(16,19)),
                               ('Usher',(5.3,3.8,.68),(0,15)),('Menus',(9.8,3.05,1.26),(24,-11)),
                               ('Mop',(10.2,7,.55),(18,-10))]:
            mark(text,'page',at,offset)
    else:
        # The second side in this cutaway is the screen-wall return beyond the right curtain.
        for v0,v1 in [(1.9,5),(6.1,9.6),(10.6,13.2)]:
            line('Side-wall swag','bulbs',[(.23,v0,4.25),(.23,(v0+v1)/2,4.03),(.23,v1,4.25)],.042)
        line('Right return swag','bulbs',[(16.35,.17,4.25),(16.84,.17,4.07),(17.36,.17,4.25)],.042)
        for v in [3.42,7.85,11.9]:
            ring('Side-wall wreath','wreath',(.24,v,3.60),.32,'u')
        ring('Right return wreath','wreath',(16.84,.19,3.60),.30,'v')
        line('Stage edge bulbs','bulbs',[(2.82,.585,39/Z),(16.08,.585,39/Z)],.038)
        mark('Stage edge','bulbs',(8.2,.585,39/Z),(-28,-7))
        mark('Garland','bulbs',(.23,7.85,4.03),(-12,-20))
        for text,at,offset in [('Usher',(1.45,14.9,1.0),(-32,14)),('Mop penguins',(7.6,1.55,24/Z+.58),(26,16)),
                               ('Cocoa',(9.3,8.7,96/Z+.52),(45,12)),('Sing-along',(10.1,11.5,128/Z+.65),(-16,18)),
                               ('Pre-show slides',(9.4,0,275/Z),(0,-12))]:
            mark(text,'page',at,offset)
    return pieces, labels


def render(room, temp):
    import bpy
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector

    source = INPUT / SOURCES[room]
    original_hash = hashlib.sha256(source.read_bytes()).digest()
    bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False)
    sc = bpy.context.scene
    sc.frame_set(1)
    r = sc.render
    r.engine = 'BLENDER_WORKBENCH'
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1920,1080,100
    r.use_border = r.use_crop_to_border = r.use_compositing = r.use_sequencer = r.use_stamp = False
    r.film_transparent = False
    r.image_settings.file_format, r.image_settings.color_mode, r.image_settings.color_depth = 'PNG','RGB','8'
    sc.view_settings.view_transform, sc.view_settings.look = 'Standard','None'
    sc.view_settings.exposure, sc.view_settings.gamma = 0,1
    sh = sc.display.shading
    sh.light, sh.color_type = 'FLAT','OBJECT'
    sh.show_shadows = sh.show_specular_highlight = False
    sh.show_cavity, sh.cavity_type, sh.show_object_outline = True,'BOTH',True
    sc.display.render_aa = '16'
    sh.background_type = 'WORLD'
    sc.world.color = (.022,.031,.042)
    casters = set()
    if room == 'lobby':
        meta = json.loads((source.parent/'production.json').read_bytes())['brief104']
        casters.update(meta['marquee']['meshes'] + meta['leader']['meshes'])
    for ob in sc.objects:
        if ob.type not in {'MESH','CURVE','FONT','SURFACE','VOLUME'}:
            continue
        if ob.name in casters:
            ob.hide_render = False
        elif not ob.visible_camera or ob.name in {'P8 distant atmospheric volume','P8 enclosing indigo cloud sky','D3 thin steam plume'}:
            ob.hide_render = True
        ob.hide_viewport = ob.hide_render
        ob.is_holdout = False
        m = ob.active_material
        value = .07 + min(.24, sum(m.diffuse_color[:3])*.08) if m else .12
        transparent = 'glaz' in ob.name.lower() or 'glass' in ob.name.lower() or ob.name in casters
        ob.color = (value*.93,value,value*1.07,.23 if transparent else 1)
    coll = bpy.data.collections.new('Christmas layout 01')
    sc.collection.children.link(coll)
    pieces, labels = make_plan(room)
    for name,key,kind,pts,params in pieces:
        verts = [world(p) for p in pts]
        if kind == 'line':
            data = bpy.data.curves.new(name, 'CURVE')
            data.dimensions, data.bevel_depth, data.bevel_resolution = '3D',params[0],1
            spline = data.splines.new('POLY')
            spline.points.add(len(verts)-1)
            for point, co in zip(spline.points, verts):
                point.co = (*co,1)
            spline.use_cyclic_u = params[1]
        else:
            n = len(verts)
            faces = [tuple(reversed(range(n)))]
            if kind == 'cone':
                faces = [tuple(range(n-1))]+[(i,n-1,(i+1)%(n-1)) for i in range(n-1)]
            elif kind == 'box':
                verts += [(x,y,z+params[0]) for x,y,z in verts]
                faces += [tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
            data = bpy.data.meshes.new(name)
            data.from_pydata(verts,[],faces)
            data.update()
        ob = bpy.data.objects.new(name, data)
        coll.objects.link(ob)
        rgb = bytes.fromhex(COLORS[key])
        ob.color = tuple(((v/255+.055)/1.055)**2.4 for v in rgb)+(1,)
    for pt in [(0,0,0), (12,7,1.4), (2,14,0)]:
        uv = world_to_camera_view(sc,sc.camera,Vector(world(pt)))
        assert math.dist((1920*uv.x,1080*(1-uv.y)),project(room,*pt)) < .1, 'Camera registration changed'
    sc['christmas_label_anchors_1x'] = json.dumps(labels)
    sc['christmas_source'] = SOURCES[room]
    bpy.context.preferences.filepaths.save_version = 0
    r.filepath = '//blockout-workbench'
    blend = OUT / f'blockout_xmas_{room}01.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(blend), compress=True, relative_remap=True)
    r.filepath = str(temp/'camera.png')
    bpy.ops.render.render(write_still=True)
    assert hashlib.sha256(source.read_bytes()).digest() == original_hash


def launch(room):
    from annotate_blockout_xmas01 import compose
    claim = (LIVE/'WORKING-ON.md').read_text(encoding='utf-8-sig')
    if any(w in claim.lower() for w in ('timing','headless')):
        raise SystemExit('WAITING-GPU: shared timing or headless reservation')
    running = subprocess.check_output(['tasklist','/FI','IMAGENAME eq blender.exe','/FO','CSV','/NH'],text=True)
    if any(row and row[0].lower() == 'blender.exe' for row in csv.reader(running.splitlines())):
        raise SystemExit('WAITING-GPU: blender.exe active')
    if shutil.disk_usage(ART).free < 3*1024**3:
        raise SystemExit('BLOCKED disk')
    if not any('Astra job 25' in line and 'render' in line.lower() for line in claim.splitlines()):
        raise SystemExit('Mark job 25 render in the shared log first')
    OUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='dd-xmas25-') as name:
        temp = Path(name)
        exe = LIVE/'tools/blender-5.2.3-windows-x64/blender.exe'
        subprocess.run([str(exe),'-b','--factory-startup','--python-exit-code','1',
                        '--python',str(Path(__file__).resolve()),'--',room,name],check=True)
        compose(room,temp/'camera.png',OUT/f'blockout-xmas-{room}01.png',make_plan(room)[1],COLORS)


if __name__ == '__main__':
    if '--' in sys.argv:
        selected, folder = sys.argv[sys.argv.index('--')+1:]
        render(selected,Path(folder))
    elif sys.argv[1:] in (['lobby'],['aud']):
        launch(sys.argv[1])
    else:
        raise SystemExit('Usage: python build_blockout_xmas01.py lobby|aud')
