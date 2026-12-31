"""The projectionist's booth, 1990s (owner's pick N3 "The Cue Bench", 30 Dec 2026: standby/roxy3d/booth168/N3-Cue-Bench.png).
Put together here: room90 (shell, window, desk body, chair, light), console90 (panels and controls), pc90 (beige PC with the green
monitor), projector (after the owner's photo). Every object carries o['atlas'] (far, desk, console, controls, machine, reels) and
moving ones o['part'], with their pivot in PIVOTS (parts.frame). The 50s version is in git (71759ff8)."""
import bpy, math, random, importlib, importlib.util
from pathlib import Path
from mathutils import Matrix, Vector
from parts import *
import kit

F, D = 4.2, 4.76                                          # floor, desk top
X0, X1, Z0, Z1, TOP = 4.4, 14.4, 15.1, 20.4, 6.95         # the room
GX0, GX1, GY0, GY1 = 8.80, 10.42, 4.98, 6.62              # the viewing window over the desk
PX0, PX1, PY0, PY1 = 8.20, 8.70, 5.20, 5.72               # the projector's own port (the page puts it on the screen's middle)
EYE = (9.55, 5.75, 16.52)                                 # seated: 60 degrees high, pitch -0.48
XC = 9.55                                                 # middle of the console
H = math.pi / 2
PIVOTS = {}
STATIONS = 'shows ropes cues people queue tube print weather lenses breakers habits dressing switches stairs hall'.split()
SECOND = 'ropes dressing switches people queue print breakers habits'.split()        # their fixed parts go to the atlases wall5 to wall8


def materials():
    m = dict(
        crinkle=paint('charcoal crinkle', (.0165, .0145, .0135), .66, crinkle=.55, wear=.8, radius=.009, dirt=.5, grime=.4, metal=(.20, .15, .11)),
        sage=paint('sage hammer enamel', (.056, .064, .058), .50, crinkle=.35, wear=.95, radius=.0075, dirt=.60, grime=1, metal=(.50, .40, .28), chip=.08),
        beige=paint('putty enamel', (.265, .228, .180), .52, crinkle=.25, wear=.95, radius=.0075, dirt=.55, grime=.9, metal=(.20, .11, .06), chip=.08),
        blue=paint('dusty blue enamel', (.084, .132, .186), .50, crinkle=.30, wear=1.0, radius=.0095, dirt=.55, grime=1, metal=(.58, .46, .32), chip=.12),
        tape=plain('blue label tape', (.0085, .026, .190), .58, coat=0, vary=.2), raised=plain('raised white', (.72, .75, .80), .55),
        print=plain('white print', (.62, .62, .58), .6), black=paint('black enamel', (.0095, .0095, .0105), .45, crinkle=.4, wear=.4),
        plastic=plain('black plastic', (.0110, .0108, .0112), .38, vary=.3), key=plain('cream key', (.62, .52, .345), .36, coat=.25, vary=.22),
        lens=plain('milky lens', (.42, .39, .34), .32, coat=.3, vary=.1), glass=plain('dark window', (.0045, .0050, .0048), .12, coat=.6, vary=.1),
        redcap=plain('red cap', (.36, .012, .010), .26, coat=.5, vary=.25), greencap=plain('green cap', (.010, .150, .045), .26, coat=.5, vary=.25),
        yellow=plain('yellow pointer', (.62, .34, .012), .34, coat=.3, vary=.25), red=paint('red guard', (.36, .016, .012), .30, wear=.45, coat=.4),
        pc=plain('yellowed beige plastic', (.50, .42, .29), .46, vary=.20), pcdark=plain('beige slot', (.10, .083, .058), .6),
        gun=paint('gray machine enamel', (.085, .092, .092), .38, crinkle=.25, wear=.6), steel=metal('worn steel', (.54, .53, .51), .32, (.40, .385, .36), .12, .16),
        chrome=metal('plated steel', (.72, .71, .69), .16, (.40, .38, .35)), brass=metal('old brass', (.80, .56, .24), .24, (.33, .19, .07)),
        alu=metal('reel aluminium', (.60, .60, .585), .40, (.52, .51, .495), .15, .10), ink=plain('black legend', (.006, .005, .0045), .8),
        dark=plain('dark inside', (.004, .004, .004), .8), film=plain('film', (.040, .014, .006), .16, coat=.8), masking=plain('masking tape', (.60, .50, .30), .75, vary=.25),
        amber=glow('gate light', (1, .31, .045), 1.9))
    for k, v in (('crinkle', .22), ('sage', .30), ('beige', .30), ('blue', .30), ('black', .25), ('tape', .22), ('raised', .2)): m[k].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = v
    m['pale'] = m['print']; return m


def build():
    col = kit.begin('Booth'); random.seed(168); M = materials(); PIVOTS.clear()
    tag = lambda a: lambda o: (o.__setitem__('atlas', a), o)[1]
    have = lambda n: importlib.util.find_spec(n) is not None           # (the parts are built side by side)
    if have('room90'): import room90; room90.build(M, tag('far'), tag('desk'))
    if have('console90'): import console90; PIVOTS.update(console90.build(M))
    if have('pc90'): import pc90; PIVOTS.update(pc90.build(M, tag('desk')))
    for n in STATIONS:                                                  # the equipment along the walls (WALLS.md)
        if not have('st_' + n): continue
        old = set(kit.COL.objects); PIVOTS.update(importlib.import_module('st_' + n).build(M))
        for o in set(kit.COL.objects) - old:                            # two pictures per wall: sharper up close
            if n in SECOND and o.get('atlas') in ('wall1', 'wall2', 'wall3', 'wall4'): o['atlas'] = 'wall' + str(int(o['atlas'][4:]) + 4)
    import binoculars; PIVOTS.update(binoculars.build(M, tag('desk')))
    if have('projector70'):                                             # the white large-format machine (owner's photo, 31 Dec 2026)
        import projector70; PIVOTS.update(projector70.build(tag('machine'), M))
    else:
        import projector
        projector.build(tag('machine'), M, PIVOTS, M['film'], M['amber'], M['alu'])
        for o in kit.COL.objects:                                       # modelled at x 7.60: to the left end of the window
            if o.get('atlas') in ('machine', 'reels'): o.matrix_world = Matrix.Translation(P(.95, .05, 0)) @ o.matrix_world
        for k in ('Upper reel', 'Lower reel'): PIVOTS[k]['x'] += .95; PIVOTS[k]['z'] += .05
    return col
