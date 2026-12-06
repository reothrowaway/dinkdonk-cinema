"""Sample local lighting and render aligned native 2x atlases and room-space holdouts."""
import json
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector

ART=Path(__file__).resolve().parent
sys.path.insert(0,str(ART))
from winter09_scene import OUT, HANG, make, screen, props
from winter_render26 import setup, capture

def cutouts(sc,tree_rect=(1152,666,245,325),depth_range=(17.,21.)):
    sc.render.film_transparent=True
    sc.render.image_settings.color_mode='RGBA'
    actual=[o for o in sc.objects if o.type in ('MESH','FONT','CURVE','SURFACE','META') and not o.hide_render and o.visible_camera]
    for o in actual:
        if o.get('cloud_group','').startswith('09_'):o.visible_camera=False
    rects={'corridor_standee_1':(1056,280,86,208),'corridor_standee_2':(1270,393,90,202),'xmas_tree':tree_rect}
    for g,rect in rects.items():
        for o in actual:o.is_holdout=o.get('cloud_group')!=g
        capture(sc,g,OUT,3840,40,rect)
    # Store plan depth for each first-visible tree or parcel pixel. Use the same
    # camera, crop and holdouts as the beauty. This lets a toy pass under a branch.
    layer=sc.view_layers[0]
    saved=(sc.view_settings.view_transform,sc.view_settings.look,sc.view_settings.exposure,sc.render.use_compositing)
    depth=bpy.data.materials.new('09 tree plan depth');depth.use_nodes=True
    nt=depth.node_tree
    dot=nt.nodes.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT'
    nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'],dot.inputs[0])
    dot.inputs[1].default_value=(1,-1,0)
    remap=nt.nodes.new('ShaderNodeMapRange');nt.links.new(dot.outputs['Value'],remap.inputs['Value'])
    remap.inputs['From Min'].default_value,remap.inputs['From Max'].default_value=depth_range
    emit=nt.nodes.new('ShaderNodeEmission');nt.links.new(remap.outputs[0],emit.inputs[0])
    nt.links.new(emit.outputs[0],nt.nodes['Material Output'].inputs[0])
    layer.material_override=depth
    sc.view_settings.view_transform='Raw';sc.view_settings.look='None';sc.view_settings.exposure=0
    sc.render.use_compositing=False;sc.render.dither_intensity=0
    capture(sc,'tree-plan-depth',OUT,3840,4,rects['xmas_tree'],denoise=False)
    layer.material_override=None
    sc.view_settings.view_transform,sc.view_settings.look,sc.view_settings.exposure,sc.render.use_compositing=saved
    for o in actual:o.is_holdout=False
    return rects

def rig(sc,room,at,exterior):
    # Incident colors and directions at the actual mark, converted to directional
    # sources so all atlas cells receive the same light throughout their animation.
    candidates=[]
    for o in room.objects:
        if o.type!='LIGHT' or o.hide_render or o.data.energy<=0:continue
        d=o.matrix_world.translation-Vector(at)
        if d.z<-.4 or d.length_squared<.02:continue
        intensity=o.data.energy/max(.35,d.length_squared)
        if o.data.type=='SUN':continue
        candidates.append((intensity,o.name,d.normalized(),tuple(o.data.color)))
    candidates.sort(key=lambda r:r[0],reverse=True)
    total=sum(r[0] for r in candidates[:6]) or 1
    for i,(_,name,vec,color) in enumerate(candidates[:6]):
        d=bpy.data.lights.new('Incident '+name,'SUN');d.color=color
        d.energy=(2.8 if exterior else 3.6)*candidates[i][0]/total;d.angle=.25
        o=bpy.data.objects.new('Incident '+name,d);sc.collection.objects.link(o)
        o.rotation_euler=(-vec).to_track_quat('-Z','Y').to_euler()
    world=bpy.data.worlds.new('09 atlas ambient');world.use_nodes=True
    bg=world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.48,.61,.90,1) if exterior else (.90,.63,.40,1)
    bg.inputs[1].default_value=.60;sc.world=world

def atlas(room,group,cell,anchor,entries,at,cold,scale=1,paints=None):
    w,h=cell
    if group.startswith(('santa','reindeer','snowman','shatter')):
        w+=32;h+=40;anchor=(anchor[0]+16,anchor[1]+20)
    cols=min(len(entries),8);rows=math.ceil(len(entries)/cols)
    sc=bpy.data.scenes.new('09 atlas '+group);bpy.context.window.scene=sc;setup(sc)
    sc.view_settings.view_transform=room.view_settings.view_transform
    sc.view_settings.look=room.view_settings.look;sc.view_settings.exposure=room.view_settings.exposure
    sc.render.use_compositing=False;sc.render.film_transparent=True;sc.render.image_settings.color_mode='RGBA'
    sc.cycles.samples=24;sc.cycles.use_denoising=True
    cam=room.camera.copy();cam.data=room.camera.data.copy();sc.collection.objects.link(cam);sc.camera=cam
    q=room.camera.matrix_world.to_quaternion();side=q@Vector((1,0,0));up=q@Vector((0,1,0));back=q@Vector((0,0,1))
    unit=room.camera.data.ortho_scale/1920
    cam.data.ortho_scale=max(w*cols,h*rows)*unit;cam.data.shift_x=cam.data.shift_y=0
    cam.location=back*24;cam.rotation_euler=q.to_euler();cam.data.clip_end=160
    p=props.finishes() if paints is None else paints
    rig(sc,room,at,cold)
    for i,(builder,angle) in enumerate(entries):
        x=(i%cols)*w+anchor[0]-w*cols/2;y=h*rows/2-(i//cols)*h-anchor[1]
        make(sc.collection,p,group+str(i),builder,side*(unit*x)+up*(unit*y),angle,scale=scale)
    sc.render.resolution_x=w*cols*2;sc.render.resolution_y=h*rows*2;sc.render.resolution_percentage=100
    sc.render.filepath=str(OUT/(group+'-atlas.png'));bpy.ops.render.render(write_still=True)
    bpy.context.window.scene=room
    bpy.data.scenes.remove(sc)
    return dict(name=group,w=w,h=h,anchor=anchor,cols=cols,frames=len(entries))

def main():
    room=bpy.context.scene;setup(room);rects=cutouts(room)
    items=[]
    def add(*args):items.append(atlas(room,*args))
    for car in ('engine','coach','caboose'):
        add('train-'+car,(46,36),(23,29),[(lambda m:props.train(m,car),-i*math.tau/16) for i in range(16)],(12.36,-6.85,.16),False)
    roof=screen(1170,120,3.52)
    for name,yaw,mode,count in [('santa-idle',1.13,'idle',1),('santa-out',-1.10,'walk',8),('santa-back',2.04,'walk',8),('santa-rummage',1.13,'rummage',8)]:
        add(name,(74,113),(37,105),[(lambda m,i=i:props.santa(m,math.tau*i/count,mode),yaw) for i in range(count)],roof,True,.91)
    add('reindeer',(100,111),(50,98),[(lambda m,i=i:props.deer(m,math.tau*i/12),-2.63) for i in range(12)],screen(1036,73,3.52),True,.87)
    for name,ts in [('snowman-intact',[0]),('snowman-hit',[i/9 for i in range(10)]),('snowman-flat',[1])]:
        add(name,(135,122),(67,91),[(lambda m,t=t:props.snowman(m,t),.31) for t in ts],(5.40,-11,.45),True,.94)
    for i,(_,_,l) in enumerate(HANG):
        add('icicle-'+str(i+1),(16,44),(8,3),[(lambda m:props.icicle(m,l),0)],screen(106,236,2.1),True)
    add('shatter',(68,48),(34,22),[(lambda m,i=i:props.icicle(m,.37,(i+1)/8),0) for i in range(8)],screen(106,338,0),True)
    (OUT/'atlas-layout.json').write_text(json.dumps({'atlases':items,'cutouts':rects},indent=2))

if __name__=='__main__':main()
