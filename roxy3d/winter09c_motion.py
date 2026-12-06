"""Check the headlight, rolling stock and near fixtures through one fixed-camera lap."""
import math
import sys
from pathlib import Path
import bpy
ART=Path(__file__).resolve().parent
sys.path.insert(0,str(ART))
from winter09c_scene import WORK,phase,train_objects
from winter_render26 import capture,setup

sc=bpy.context.scene
setup(sc)
test=WORK/'motion'
test.mkdir(exist_ok=True)
cars=train_objects(sc)
for k in range(12):
    phase(cars,k*math.tau/12)
    capture(sc,'phase-%02d'%k,test,1280,32,(1005,720,276,184))
