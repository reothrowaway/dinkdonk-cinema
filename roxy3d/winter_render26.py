"""Local native crop proofs and the portable 48-phase Christmas canary worker."""
import argparse,json,math,sys,time
from pathlib import Path
import bpy
import numpy as np
from mathutils import Matrix,Vector

CROPS={'marquee':(698,602,388,275),'doors':(1120,340,524,404),'tree':(1180,743,208,215),'shopfronts':(0,320,359,237)}
def setup(sc):
    cp=bpy.context.preferences.addons['cycles'].preferences
    cp.compute_device_type='OPTIX';cp.refresh_devices()
    for dev in cp.devices:dev.use=dev.type=='OPTIX'
    enabled=[dev.name for dev in cp.devices if dev.use]
    if not enabled:raise RuntimeError('No OptiX GPU')
    sc.cycles.device='GPU';sc.render.engine='CYCLES';sc.cycles.seed=26
    sc.render.use_persistent_data=True
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
    return enabled

def capture(sc,name,folder,size,samples,rect=None,denoise=True):
    sc.render.resolution_x=size;sc.render.resolution_y=size*9//16;sc.render.resolution_percentage=100
    sc.render.use_border=sc.render.use_crop_to_border=rect is not None
    if rect:
        x,y,w,h=rect
        sc.render.border_min_x=x/1920;sc.render.border_max_x=(x+w)/1920
        sc.render.border_min_y=1-(y+h)/1080;sc.render.border_max_y=1-y/1080
    sc.cycles.samples=samples
    sc.cycles.adaptive_min_samples=min(samples,32)
    sc.cycles.use_denoising=denoise
    sc.render.filepath=str(folder/(name+'.png'))
    t=time.perf_counter();bpy.ops.render.render(write_still=True)
    secs=time.perf_counter()-t
    print('FRAME',name,round(secs,3),flush=True)
    return secs

class Circuits:
    def __init__(self,sc,metadata):
        self.sc=sc;self.meta=metadata
        self.tubes=[o for o in sc.objects if o.get('d6_tube_state')]
        self.unlit=next((m for m in bpy.data.materials if m.name.endswith(' | D6 unlit neon glass')),None) or bpy.data.materials['D6 unlit neon glass']
        self.on={}
        for o in self.tubes:
            n=o['d6_on_material']
            self.on[n]=next((m for m in bpy.data.materials if m.name.startswith('D10 wet ') and m.name.endswith(' | '+n)),None) or bpy.data.materials[n]
        self.fire=next(o for o in sc.objects if o.name.startswith('Yule log |'))
        self.flames=[]
        for poly in self.fire.data.polygons:
            mat=self.fire.data.materials[poly.material_index]
            if any(k in mat.name for k in ('flame envelope','flame amber','flame core')):
                self.flames.extend((i,self.fire.data.vertices[i].co.copy()) for i in poly.vertices)
    def set(self,f,off=False):
        phase=f%48; angle=math.tau*phase/48
        for o in self.tubes:
            active=o['d6_tube_state']==('A' if (phase//12)%2==0 else 'B')
            o.material_slots[0].material=self.on[o['d6_on_material']] if active and not off else self.unlit
        for g,part in self.meta['marquee']['groups'].items():
            level=0 if off else .35+.65*(.5+.5*math.cos(angle-int(g)*math.pi/2))
            nt=bpy.data.materials[part['material']].node_tree
            for key in part['level_nodes']:nt.nodes[key].inputs[1].default_value=level
            for name,power in part['lamps'].items():self.sc.objects[name].data.energy=power*level
            for ob in self.sc.objects:
                if ob.get('winter_bulb_group')==int(g):ob.data.energy=ob['winter_lamp_watts']*level
        for k,r in self.meta['chase'].items():
            level=r['emission_strength_on'] if not off and phase//3%4==int(k[-1]) else 0
            bpy.data.materials[r['material']].node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=level
        for i,p in self.flames:
            h=max(0,(p.z-.621)/.29)
            v=self.fire.data.vertices[i]
            v.co.x=p.x+.025*h*math.sin(2*angle+12*p.x)
            v.co.z=p.z+.035*h*math.sin(3*angle+18*p.x)
        self.fire.data.update()
        bpy.context.view_layer.update()

    def dark_room_controls(self,plan):
        # This exposure also extinguishes the independent page switches. It is separate
        # from the minimum of the continuously running roof and marquee cycle.
        for i in range(1,7):
            p=plan['window_'+str(i)]
            if p['in_the_base']=='lit':
                for n in [p['object'],*p.get('goes_dark_with_it',[])]:
                    self.sc.objects[n].material_slots[0].material=bpy.data.materials[p['material_other_state']]
        for n in plan['neon_pink']['objects']:
            self.sc.objects[n].material_slots[0].material=bpy.data.materials[plan['neon_pink']['material_off']]
        for n in plan['neon_pink']['lights_off']+plan['neon_video']['lights_off']+plan['neon_video']['hide']:
            self.sc.objects[n].hide_render=True
        for n in plan['neon_video']['emission_off']:
            mat=self.sc.objects[n].material_slots[0].material
            for node in mat.node_tree.nodes:
                if node.type in ('EMISSION','BSDF_PRINCIPLED'):
                    socket=node.inputs['Strength' if node.type=='EMISSION' else 'Emission Strength']
                    for link in list(socket.links):mat.node_tree.links.remove(link)
                    socket.default_value=0
        for ob in self.sc.objects:
            if ob.get('winter_switch')=='neon_video':
                ob.material_slots[0].material.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=0
        for cfg in [*self.meta['tubes']['pieces'].values(),*self.meta['tv']['pieces'].values()]:
            for n in cfg['lamps']:self.sc.objects[n].data.energy=0
            for n in cfg['materials']:
                bpy.data.materials[n].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=0
        self.fire.hide_render=True

def pose(group,t):
    for ob in group:
        p=Vector(ob['anim_pivot']);a=list(ob['closed_matrix'])
        closed=Matrix([a[i:i+4] for i in range(0,16,4)])
        ob.matrix_world=Matrix.Translation(p)@Matrix.Rotation(math.radians(ob['anim_angle'])*t,4,'Z')@Matrix.Translation(-p)@closed
    bpy.context.view_layer.update()

def run():
    ap=argparse.ArgumentParser()
    ap.add_argument('mode',choices=['crops','road','loop','off','doors','street','benchmark','festoon','tree','aud','items'])
    ap.add_argument('out',type=Path);ap.add_argument('--meta',type=Path,required=True)
    ap.add_argument('--manifest',type=Path);ap.add_argument('--start',type=int,default=0);ap.add_argument('--stop',type=int,default=48)
    ap.add_argument('--street-plan',type=Path)
    ap.add_argument('--state',default='up')
    ap.add_argument('--crop',choices=list(CROPS))
    ap.add_argument('--single',action='store_true',help='Capture the static native reference only.')
    ap.add_argument('--native-states',action='store_true',help='Render door and street poses at 3840 x 2160 source resolution.')
    ap.add_argument('--review05',action='store_true',help='Apply the reviewed corrections to the full-tree production master.')
    ap.add_argument('--tree06-asset',type=Path,help='Use the approved collection with its contact shadow and practicals in the base.')
    ap.add_argument('--fixes07',action='store_true',help='Use the revision 07 cornice, props and bench-end lighting.')
    ap.add_argument('--fixes08',action='store_true',help='Use the shelter-material cap, restored street and smoothed velvet.')
    args=ap.parse_args(sys.argv[sys.argv.index('--')+1:]);args.out=args.out.resolve();args.out.mkdir(parents=True,exist_ok=True)
    sc=bpy.context.scene
    state_width,state_samples=(3840,256) if args.native_states else (960,12)
    gpu=setup(sc);times={}
    if args.mode=='aud':
        sc.frame_set(1 if args.state=='up' else 2)
        times[args.state]=capture(sc,'aud-'+args.state,args.out,3840,256)
        door=json.loads(args.manifest.read_bytes())['page_layers']['entrance_door']
        geo=door['geometry']
        leaves={o:o.matrix_world.copy() for o in sc.objects if o.get('d12_leaf')}
        assert leaves
        rect=tuple(door[k] for k in ('x','y','frame_width','frame_height'))
        for i in range(1,6):
            step=.5-.5*math.cos(math.pi*i/5)
            for o,closed in leaves.items():
                side=int(o['door_side'])
                hinge=Vector((geo['hinges_u'][int(side>0)],-geo['plane_v'],0))
                turn=Matrix.Rotation(math.radians(-geo['open_degrees']*side)*step,4,'Z')
                o.matrix_world=Matrix.Translation(hinge)@turn@Matrix.Translation(-hinge)@closed
            bpy.context.view_layer.update()
            name='aud-'+args.state+'-pose'+str(i)
            times[name]=capture(sc,name,args.out,3840,256,rect)
    else:
        metadata=json.loads(args.meta.read_bytes())['brief104']
        if (args.fixes07 or args.fixes08) and not args.tree06_asset:ap.error('The reviewed room requires its tree collection')
        if args.review05 or args.tree06_asset:
            sys.path.insert(0,str(Path(__file__).resolve().parent))
            from winter_fix05 import apply
            apply(sc,metadata)
        if args.fixes08:
            from winter_fixes07 import room_fixes
            from winter_fixes08 import add_snow,smooth_skirt
            room_fixes(sc,add_snow)
        elif args.fixes07:
            from winter_fixes07 import room_fixes
            room_fixes(sc)
        if args.tree06_asset:
            for o in list(bpy.data.collections['Christmas | bench-end fir'].objects):bpy.data.objects.remove(o,do_unlink=True)
            name='Christmas | tree06 bench-end fir'
            with bpy.data.libraries.load(str(args.tree06_asset.resolve()),link=False) as (available,parts):
                if name not in available.collections:raise ValueError('Missing reviewed fir collection')
                parts.collections=[name]
            sc.collection.children.link(parts.collections[0])
            if args.fixes07 or args.fixes08:
                from winter_fixes07 import link_floor
                link_floor(sc,parts.collections[0])
            if args.fixes08:smooth_skirt(parts.collections[0])
            bpy.context.view_layer.update()
        circuits=Circuits(sc,metadata)
        circuits.set(0)
        if args.mode not in ('crops','tree'):
            for o in sc.objects:
                if o.get('cloud_group')=='xmas_tree':
                    if args.tree06_asset or args.native_states:o.visible_camera=False
                    else:o.hide_render=True
        if args.mode not in ('crops','festoon'):
            for o in sc.objects:
                if o.get('cloud_group')=='xmas_festoon':o.hide_render=True
        if args.mode=='crops':
            for key,rect in CROPS.items():
                if args.crop is None or args.crop==key:times[key]=capture(sc,key,args.out,3840,128,rect)
        elif args.mode=='road':
            times['road']=capture(sc,'road',args.out,3840,128,(0,735,925,345))
        elif args.mode=='benchmark':
            times['full-4k']=capture(sc,'full-4k',args.out,3840,256)
            if not args.single:
                circuits.set(12)
                times['warm-4k']=capture(sc,'warm-4k',args.out,3840,256)
                times['door-crop-4k']=capture(sc,'door-crop-4k',args.out,3840,256,CROPS['doors'])
        elif args.mode in ('festoon','tree'):
            group='xmas_'+args.mode
            for o in sc.objects:
                if o.type in ('MESH','CURVE','FONT','SURFACE','VOLUME') and o.get('cloud_group')!=group:
                    if args.mode=='festoon':
                        o.visible_camera=False
                        o.is_holdout=False
                    else:o.is_holdout=True
            sc.render.film_transparent=True
            sc.render.image_settings.color_mode='RGBA'
            area=(0,735,925,345) if args.mode=='festoon' else (1104,630,360,411) if args.tree06_asset else CROPS['tree']
            times[args.mode]=capture(sc,args.mode,args.out,3840,128,area)
        elif args.mode in ('loop','off'):
            for f in (range(args.start,args.stop) if args.mode=='loop' else [-1]):
                circuits.set(f,f==-1)
                if f==-1:circuits.dark_room_controls(json.loads(args.street_plan.read_bytes())['brief96']['items'])
                name='phase-%02d'%f if f>=0 else 'lights-off'
                times[name]=capture(sc,name,args.out,640,12)
                if f>=0:
                    times['tv-%02d'%f]=capture(sc,'tv-%02d'%f,args.out,1920,12,(1009,550,34,45))
        elif args.mode=='doors':
            m=json.loads(args.manifest.read_bytes())
            doors=m['door_anims']+[m['restroom']['door_anim']]+[s['door_anim'] for s in m['restroom']['stalls']]
            for e in doors:
                group=[o for o in sc.objects if o.get('anim_id')==e['id']]
                assert group,e['id']
                for i in range(6):
                    pose(group,.5-.5*math.cos(math.pi*i/5))
                    key=e['id']+'-%02d'%i
                    times[key]=capture(sc,key,args.out,state_width,state_samples,tuple(e[k] for k in ('x','y','w','h')))
                pose(group,0)
        elif args.mode=='items':
            sc.render.film_transparent=True;sc.render.image_settings.color_mode='RGBA'
            slots={o:(o.is_holdout,o.hide_render,o.visible_camera) for o in sc.objects
                   if o.type in ('MESH','CURVE','FONT','SURFACE','VOLUME')}
            for name,rect in [('leader',(839,455,59,112)),('soda',(1178,590,112,76)),
                              ('soda-alternate',(1178,590,112,76)),('nachos',(1295,648,116,78)),
                              ('nachos-alternate',(1295,648,116,78))]:
                base=name.split('-')[0].upper()
                for o,(hold,hidden,camera) in slots.items():
                    if name=='leader':
                        pick=o.get('b104_caster')=='leader' or any(c.name=='Christmas | portrait' for c in o.users_collection)
                    else:
                        pick=o.name.startswith(base+' |') and ('menu_state' not in o or o['menu_state']==int('alternate' in name))
                    o.visible_camera=bool(pick);o.hide_render=False if pick else hidden
                    if name!='leader' and o.name.startswith(base+' |') and not pick:o.hide_render=True
                    o.is_holdout=False
                times[name]=capture(sc,name,args.out,3840,256,rect)
        elif args.mode=='street':
            m=json.loads(args.manifest.read_bytes())
            plan=json.loads(args.street_plan.read_bytes())['brief96']['items']
            for e in m['street_states']['overlays']:
                name=e['name'];key=name.rsplit('_',1)[0]
                rect=tuple(e[k] for k in ('x','y','w','h'))
                times[name+'-base']=capture(sc,name+'-base',args.out,state_width,state_samples,rect)
                plan_key='snarkers' if name=='snarkers_glint' else key
                cfg=plan[plan_key];slots=[];hidden=[];sockets=[]
                def swap(n,material):
                    o=sc.objects[n];slots.append((o,o.material_slots[0].material))
                    o.material_slots[0].material=bpy.data.materials[material]
                def visible(n,enabled):
                    o=sc.objects[n];hidden.append((o,o.hide_render,o.visible_camera))
                    o.hide_render=not enabled;o.visible_camera=enabled
                if key.startswith('window_'):
                    for n in [cfg['object'],*cfg.get('goes_dark_with_it',[])]:swap(n,cfg['material_other_state'])
                for n in cfg.get('objects',[]):swap(n,cfg['material_off'])
                for n in cfg.get('lights_off',[])+cfg.get('hide',[]):visible(n,False)
                for n in cfg.get('show',[])+(cfg.get('glints',[]) if name=='snarkers_glint' else []):visible(n,True)
                for n in cfg.get('emission_off',[]):
                    mat=sc.objects[n].material_slots[0].material
                    for nd in mat.node_tree.nodes:
                        if nd.type not in ('EMISSION','BSDF_PRINCIPLED'):continue
                        socket=nd.inputs['Strength' if nd.type=='EMISSION' else 'Emission Strength']
                        sockets.append((socket,socket.default_value));socket.default_value=0
                for ob in sc.objects:
                    if ob.get('winter_switch')==key:
                        socket=ob.material_slots[0].material.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
                        sockets.append((socket,socket.default_value));socket.default_value=0
                times[name]=capture(sc,name,args.out,state_width,state_samples,rect)
                for o,mat in slots:o.material_slots[0].material=mat
                for o,h,v in hidden:o.hide_render=h;o.visible_camera=v
                for sock,val in sockets:sock.default_value=val
    (args.out/(args.mode+'-'+str(args.start)+'-'+args.state+'.json')).write_text(json.dumps({'gpu':gpu,'times':times},indent=2))

if __name__=='__main__':run()
