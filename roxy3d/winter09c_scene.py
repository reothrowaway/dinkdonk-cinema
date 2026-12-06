"""Translate the approved fir and its practicals as a unit and lay the layout-A track."""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ART=Path(__file__).resolve().parent
sys.path.insert(0,str(ART))
from winter09_scene import OUT,make,props
from winter_render26 import setup,capture
from xmas_geometry26 import material

WORK=OUT/'layout09c'
FOOT=(10.00,6.08)
CENTER=(9.99,5.96)
RADIUS=1.05
GAP=.421
START=.53
CONSIST=("engine","coach","coach","caboose")


def track(m):
    # Sleepers retain the 09b gauge. The two metal rails have a visible foot and crown.
    for i in range(54):
        a=i*math.tau/54
        d=Vector((math.cos(a),math.sin(a),0))
        m.rod(d*(RADIUS-.092)+Vector((0,0,.013)),d*(RADIUS+.092)+Vector((0,0,.013)),.021,'wood',n=6)
    for j in range(192):
        angles=[math.tau*j/192,math.tau*(j+1)/192]
        m.add([(r*math.cos(a),r*math.sin(a),.002) for a in angles for r in (RADIUS-.073,RADIUS+.073)],
              [(0,1,3,2)],m.p['black'])
    for r in (RADIUS-.060,RADIUS+.060):
        pts=[(r*math.cos(i*math.tau/192),r*math.sin(i*math.tau/192),.028) for i in range(193)]
        m.wire(pts,.013,'gold')


def car_finishes():
    # Keep the 09 rolling-stock mesh and gauge. The toy's enamel and brass
    # should stay readable as it emerges from shadow into the lit shop window.
    p=props.finishes()
    p['black']=material('09c locomotive graphite',(.058,.072,.076),.32,.32,.14)
    p['green']=material('09c coach emerald enamel',(.015,.245,.080),.31,.15,.28)
    p['red']=material('09c caboose vermilion',(.65,.042,.016),.31,.20,.27)
    p['gold']=material('09c toy wheel brass',(.83,.46,.085),.29,.35,.40)
    p['lamp']=material('09c toy lit window',(1,.58,.17),.25,.04,4.0)
    return p


def train_objects(sc):
    return [sc.objects['09c | train '+str(i)+' '+name] for i,name in enumerate(CONSIST)]


def phase(cars,a0):
    for i,ob in enumerate(cars):
        a=a0+i*GAP/RADIUS
        ob.location=(CENTER[0]+RADIUS*math.cos(a),-CENTER[1]+RADIUS*math.sin(a),.039)
        ob.rotation_euler.z=a-math.pi/2

def build():
    sc=bpy.context.scene
    setup(sc)
    col=bpy.data.collections.new('09c | floor railway')
    sc.collection.children.link(col)
    counts={'mesh':0,'light':0}
    for ob in sc.objects:
        tree=ob.get('cloud_group')=='xmas_tree'
        practical=ob.type=='LIGHT' and (ob.name.startswith(('Fir 06 |','07 | amber light','07 | open pool','07 | 2500K','09b | warm-white tree display fill')) or ob.get('cloud_group')=='tree06_practical')
        if tree or practical:
            assert ob.parent is None,ob.name
            ob.location.x+=FOOT[0]-12.8
            ob.location.y-=FOOT[1]-6.52
            counts['light' if practical else 'mesh']+=1
    assert counts['light']>=10 and counts['mesh']>=15,counts
    sc.objects['09 | circular track and ties'].hide_render=True
    p=props.finishes()
    p['wood']=material('09c weathered oak railway ties',(.34,.18,.074),.74,0,.10)
    p['gold']=material('09c burnished rail',(.72,.48,.16),.31,.53,.23)
    make(col,p,'09c | circular track and ties',track,(CENTER[0],-CENTER[1],.008))
    # Tie back the tips at rolling-stock height. The skirt, trunk, crown diameter,
    # topper, parcels and all upper boughs keep their existing dimensions.
    bpy.context.view_layer.update()
    for part in sc.objects:
        if part.get('cloud_group')!='xmas_tree' or part.hide_render or part.type!='MESH':continue
        if not part.name.startswith(('07 | feathery','07 | hanging scalloped','07 | eight closed','Fir 06 | foreground needle','Fir 06 | blown ornaments')):continue
        mesh=part.data
        coords=np.empty(len(mesh.vertices)*3,np.float32)
        mesh.vertices.foreach_get('co',coords)
        coords=coords.reshape(-1,3)
        mw=np.array(part.matrix_world)
        world=coords@mw[:3,:3].T+mw[:3,3]
        reach=np.hypot(world[:,0]-CENTER[0],world[:,1]+CENTER[1])
        # Include the inner shoulders of long triangles so a drooping fan
        # cannot intersect a car between two individually clear vertices.
        weight=np.clip((reach-.62)/.19,0,1)
        lift=np.maximum(0,.37-world[:,2])*weight
        coords+=lift[:,None]*np.linalg.inv(mw[:3,:3])[:,2]
        mesh.vertices.foreach_set('co',coords.ravel())
        mesh.update()
    for name in set(CONSIST):
        sc.objects['09 | train '+name].hide_render=True
    paint=car_finishes()
    receivers=bpy.data.collections.get('09 | fir practical receivers')
    for i,name in enumerate(CONSIST):
        car=make(col,paint,'09c | train '+str(i)+' '+name,lambda m:props.train(m,name),(0,0,0),group='09_train')
        if receivers:receivers.objects.link(car)
    phase(train_objects(sc),START)
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'lobby09c.blend'),compress=True)
    capture(sc,'beauty09c',OUT,1280,128)
    print('MOVED',counts,flush=True)


if __name__=='__main__':build()
