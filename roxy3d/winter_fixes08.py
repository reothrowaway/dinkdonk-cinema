"""Job 26 revision 08. Reuse the shelter snow surface in the fixed lobby camera."""
import json,math,sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector,noise
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import winter_fix05 as old
import winter_fixes07 as previous
from winter_render26 import Circuits,capture,setup
from winter_probe07 import trace
from xmas_geometry26 import Mesh
ROOF=(690,572,406,307)
STREET=(0,488,692,592)
SHELTER=(311,496,244,154)
SKIRT=(1231,905,94,42)
DECK=3.05485
SNOW_NAME='08 | five drifts of shelter powder'

def donor_snow(sc):
    # Intersect the actual native shelter cap at the unobstructed center of its top.
    candidates=[o for o in sc.objects if o.type=='MESH' and o.name.startswith(('deep rounded caps |','snow caught on '))]
    hits=[]
    for o in candidates:
        inv=o.matrix_world.inverted()
        hit,p,normal,index=o.ray_cast(inv@Vector((1.63,-9.76,8)),inv.to_3x3()@Vector((0,0,-1)))
        if hit and not o.hide_render:
            height=(o.matrix_world@p).z
            if height>.65:hits.append((height,o,index))
    z,donor,face=max(hits,key=lambda it:it[0])
    mat=donor.data.materials[donor.data.polygons[face].material_index]
    if 'packed powder' not in mat.name:raise ValueError((donor.name,mat.name))
    return donor,mat

def register_shelter_patches(ob):
    path=HERE/'shelter-uv.npz'
    if not path.exists():path=HERE/'xmas/fixes08/shelter-uv.npz'
    with np.load(path) as archive:lookup=archive['coords']
    mesh=ob.data
    pos=np.empty(len(mesh.vertices)*3,np.float32)
    mesh.vertices.foreach_get('co',pos);x,y,z=pos.reshape(-1,3).T
    px=2*(900+60*(x+y)-ROOF[0]);py=2*(350+30*(x-y)-73.484692*z-ROOF[1])
    indices=np.empty(len(mesh.loops),dtype=np.int32);mesh.loops.foreach_get('vertex_index',indices)
    starts=np.empty(len(mesh.polygons),np.int32);mesh.polygons.foreach_get('loop_start',starts)
    count=np.diff(np.append(starts,len(indices)));ax=px[indices];ay=py[indices]
    cx=np.add.reduceat(ax,starts)/count;cy=np.add.reduceat(ay,starts)/count
    k=cy-.5*cx
    u=np.rint(cx+1+.9*(k-135)).astype(int).clip(0,lookup.shape[1]-1)
    v=np.rint(k+64).astype(int).clip(0,lookup.shape[0]-1)
    tile=lookup[v,u].astype(float)
    # Keep each small face on its own actual shelter texels. Interpolating between
    # islands would pull the transit sign lettering and colored hardware onto the roof.
    tx=np.repeat(tile[:,0],count)+.5+.13*(ax-np.repeat(cx,count))
    ty=np.repeat(tile[:,1],count)+.5+.13*(ay-np.repeat(cy,count))
    coords=np.stack([tx/3840,1-ty/2160],axis=1).astype(np.float32)
    mesh.uv_layers.new(name='Christmas paint').data.foreach_set('uv',coords.ravel())

def add_snow(sc):
    donor,mat=donor_snow(sc);source=donor.users_collection[0]
    for o in sc.objects:
        if o.name.startswith(('05 | rounded snow pillow','05 | melt tips','05 | blue sky on marquee','05 | inner magenta snow','05 | tungsten reflection')):
            o.hide_render=True
    # Five unequal accumulations share a continuous surface. A rounded peripheral ring
    # curls below the deck, then returns underneath, casting a real shadow above the bulbs.
    lobes=[(.08,.27,.192,.15,.38),(.29,.62,.227,.14,.31),(.49,.31,.206,.12,.40),
           (.69,.59,.236,.15,.35),(.92,.35,.195,.14,.42)]
    def mound(s,t):
        return sum(a*math.exp(-((s-u)/w)**2-((t-v)/d)**2) for u,v,a,w,d in lobes)
    def xy(s,t):
        # Rounded rectangle; only the outer corners inset. The straight fascia is retained.
        x=7.15+s*4.706;y=-10.259+t*1.319
        side=min(s*4.706,(1-s)*4.706);end=min(t*1.319,(1-t)*1.319);r=.105
        if side<r and end<r:
            a,b=r-side,r-end;length=math.hypot(a,b)
            if length>r:
                x+=math.copysign(a*(1-r/length),.5-s);y+=math.copysign(b*(1-r/length),.5-t)
        return x,y
    # The plump front lobes break the silhouette against the straight row of lenses.
    front_lobes=[(.044,.045),(.146,.051),(.255,.068),(.399,.053),(.482,.049),
                 (.598,.066),(.721,.047),(.809,.052),(.927,.061)]
    def chins(s):return sum(math.exp(-((s-u)/w)**2) for u,w in front_lobes)
    nx,ny=382,122;verts=[];faces=[]
    def vertex(s,t,shift=0,roll=0,z=None):
        h=mound(s,t);x,y=xy(s,t)
        apron=math.exp(-(t/.19)**2)
        y-=.104*apron*chins(s)
        grain=noise.fractal(Vector((x*5.1,y*5.1,1.77)),1.,2.,3)
        relief=.024*grain+.039*apron*chins(s)
        if shift:
            # Rounded convex section with a broad front edge; do not stretch its top texels down the wall.
            dx=0 if 0<s<1 else (1 if s==1 else -1);dy=0 if 0<t<1 else (1 if t==1 else -1)
            norm=math.hypot(dx,dy);x+=shift*dx/norm;y+=shift*dy/norm
        if z is None:z=.114+h
        z+=relief*(1-roll)
        verts.append((x,y,DECK+z))
        return len(verts)-1
    grid=[[vertex(i/nx,j/ny) for i in range(nx+1)] for j in range(ny+1)]
    for j in range(ny):
        for i in range(nx):faces.append((grid[j][i],grid[j][i+1],grid[j+1][i+1],grid[j+1][i]))
    boundary=([(i,0) for i in range(nx+1)]+[(nx,j) for j in range(1,ny+1)]+
              [(i,ny) for i in range(nx-1,-1,-1)]+[(0,j) for j in range(ny-1,0,-1)])
    ring=[grid[j][i] for i,j in boundary]
    for angle in (.19,.39,.61,.82,1.,1.24,1.48,1.7,2.0,2.35,2.7,3.04):
        next_ring=[]
        for i,j in boundary:
            s=i/nx;t=j/ny;h=mound(s,t)
            bulge=(.071+.018*math.cos(7*s+.9*t))*math.sin(angle)
            bottom=.018-.041*(1-t)*chins(s)+.006*math.cos(29*s-3*t)
            z=bottom+(.114+h-bottom)*(.5+.5*math.cos(angle))
            next_ring.append(vertex(s,t,bulge+(math.cos(angle)-1)*.025,angle/math.pi,z))
        for k in range(len(ring)):
            l=(k+1)%len(ring);faces.append((ring[l],ring[k],next_ring[k],next_ring[l]))
        ring=next_ring
    faces.append(tuple(reversed(ring)))
    me=bpy.data.meshes.new(SNOW_NAME);me.from_pydata(verts,[],faces);me.materials.append(mat);me.update()
    cap=bpy.data.objects.new(SNOW_NAME,me);source.objects.link(cap)
    cap['cloud_group']='marquee';me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    register_shelter_patches(cap)
    # Inherit the shelter object’s receiver membership even if a lamp links to an explicit object set.
    for light in list(sc.objects):
        if light.type!='LIGHT':continue
        col=light.light_linking.receiver_collection
        if col and donor.name in col.objects and cap.name not in col.objects:col.objects.link(cap)
    for o in donor.users_collection:
        if cap.name not in o.objects:o.objects.link(cap)
    # Transfer the shelter's local fixtures at the same height and offset above its receiver.
    # Shared world / distant lights are already in the scene. The copies illuminate this cap alone.
    local=bpy.data.collections.new('08 | shelter fixture receivers');local.objects.link(cap)
    steel=next(o for o in sc.objects if 'shelter deep steel roof' in o.name.lower())
    lo,hi=old.bounds(steel);offset=Vector((9.503-(lo[0]+hi[0])/2,-9.599-(lo[1]+hi[1])/2,DECK-hi[2]))
    fixtures=[]
    for o in list(sc.objects):
        if o.type!='LIGHT' or o.hide_render:continue
        if not ('shelter' in o.name.lower() or o.name=='Christmas window spill 1'):continue
        if abs(o.location.x-1.4)>3 or abs(o.location.y+9.6)>2.0:continue
        copy=o.copy();source.objects.link(copy);copy.name='08 | shelter fixture | '+o.name
        copy.location=o.location+offset;copy.light_linking.receiver_collection=local;fixtures.append(o.name)
    ice_source=next(o for o in sc.objects if o.name.startswith('irregular icicle fringe |') and o.data.materials)
    ice=Mesh()
    for i,(s,length) in enumerate([(.078,.066),(.256,.090),(.526,.046),(.767,.077),(.94,.054)]):
        x,y=xy(s,0);y-=.104*chins(s)
        ice.tube((x+.005,y-.052,DECK+.028),(x,y-.047,DECK-length),.014+.004*(i%2),.001,ice_source.data.materials[0],12)
    ice.finish('08 | five short melt tips',source)['cloud_group']='marquee'
    # Each small pool originates immediately above a working upper-row lens. Its receiver is only the roof.
    pts=[(x,-10.286,0,-1) for x in np.linspace(7.235,11.770,27)]
    pts.extend((11.879,y,1,0) for y in np.linspace(-10.163,-9.038,8))
    for k,(x,y,dx,dy) in enumerate(pts):
        span=(x-7.15)/4.706
        projection=.104*chins(span) if k<27 else 0
        light=old.lamp('08 | reflection from top socket '+str(k),(x+dx*.025,y+dy*(.022+projection),DECK-.036),(1,.45,.16),1.15,.011,source)
        light.light_linking.receiver_collection=local;light['winter_bulb_group']=k%4;light['winter_lamp_watts']=1.15
    sc['08 source']=json.dumps({'surface':donor.name,'same_material':mat.name,'fixtures':fixtures,'exposure':sc.view_settings.exposure,
                                'mounds':len(lobes),'icicles':5,'upper_lamps':len(pts)})
    return cap

def tree_asset(sc):
    for o in list(bpy.data.collections['Christmas | bench-end fir'].objects):bpy.data.objects.remove(o,do_unlink=True)
    name='Christmas | tree06 bench-end fir'
    with bpy.data.libraries.load(str(HERE/'fir07.blend'),link=False) as (_,parts):parts.collections=[name]
    col=parts.collections[0];sc.collection.children.link(col);previous.link_floor(sc,col);bpy.context.view_layer.update()
    return col

def smooth_skirt(col):
    ob=next(o for o in col.objects if 'floor-length circular velvet' in o.name)
    # Smooth the existing radial folds before subdividing the approved skirt mesh.
    mod=ob.modifiers.new('08 soften constrained velvet folds','SMOOTH');mod.factor=.62;mod.iterations=4
    sub=ob.modifiers.new('08 rounded velvet hem','SUBSURF');sub.levels=1;sub.render_levels=1
    return ob

def render():
    mode=sys.argv[-1];sc=bpy.context.scene
    meta=json.loads((HERE/'production.json').read_bytes())['brief104'];setup(sc);old.apply(sc,meta)
    previous.room_fixes(sc,add_snow);col=tree_asset(sc);circuits=Circuits(sc,meta);circuits.set(0)
    out=HERE/'result';times={}
    def frame(n,r,samples=176):times[n]=capture(sc,n,out,3840,samples,r)
    for o in sc.objects:
        if o.get('cloud_group')=='xmas_festoon':o.hide_render=True
    if mode=='exterior':
        for o in col.objects:
            if o.type=='MESH':o.visible_camera=False
        frame('marquee',ROOF);frame('shelter',SHELTER)
        circuits.set(0,True);frame('marquee-off',ROOF,104)
        sc.render.film_transparent=True;sc.render.image_settings.color_mode='RGBA'
        for o in sc.objects:
            if o.type in old.DRAW:o.is_holdout=o.name!=SNOW_NAME
        frame('roof-matte',ROOF,48)
        (out/'donor.json').write_text(sc['08 source'])
    else:
        for o in col.objects:
            if o.type=='MESH':o.visible_camera=False
        frame('street',STREET)
        hits={}
        for x,y in [(1152,1031),(1152,1061),(1152,1102),(1156,1121),(800,879),(930,950),(1100,1010)]:
            hits[str((x,y))]=trace(sc,x/2,488+y/2)[:3]
        (out/'street-hits.json').write_text(json.dumps(hits))
        sc.render.film_transparent=True;sc.render.image_settings.color_mode='RGBA'
        blockers={h[0] for xy,row in hits.items() if xy.startswith(('(1152','(1156')) for h in row
                  if any(word in h[0].lower() for word in ('post','bollard','globe','pole','lamp'))}
        for o in sc.objects:
            if o.type in old.DRAW:o.is_holdout=not(o.name.startswith('plowed curb bank') or o.name in blockers)
        # The old image projected long vertical marks onto the upright curb faces.
        # Only the crowns of the snow clumps survive the paving cleanup. Copy the
        # material slots on the review matte so the beauty and master stay untouched.
        shadow=bpy.data.materials.new('08 | curb side holdout')
        shadow.use_nodes=True
        nt=shadow.node_tree
        nt.links.new(nt.nodes.new('ShaderNodeHoldout').outputs[0],nt.nodes.get('Material Output').inputs[0])
        modified=[]
        for o in sc.objects:
            if o.type!='MESH' or not o.name.startswith('plowed curb bank'):continue
            original=o.data
            o.data=original.copy()
            modified.append((o,original))
            o.data.materials.append(shadow)
            transform=o.matrix_world.to_3x3().inverted().transposed()
            for face in o.data.polygons:
                if (transform@face.normal).normalized().z<.45:face.material_index=len(o.data.materials)-1
        frame('street-solids',STREET,48)
        for o,original in modified:o.data=original
        for o in sc.objects:
            if o.type in old.DRAW:
                o.is_holdout=o.get('cloud_group')!='xmas_tree'
                if o.get('cloud_group')=='xmas_tree':o.visible_camera=True
        frame('skirt-before',SKIRT,144)
        skirt=smooth_skirt(col);frame('skirt-after',SKIRT,144)
        for o in col.objects:
            if o.type=='MESH':o.is_holdout=o!=skirt
        frame('skirt-matte',SKIRT,48)
    (out/(mode+'-times.json')).write_text(json.dumps(times))
if __name__=='__main__':render()
