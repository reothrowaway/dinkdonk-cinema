"""Separate native winter foregrounds at walker depth and route the corresponding light signal."""
from pathlib import Path
import math
import numpy as np
from PIL import Image,ImageFilter
from winter_pack26 import (ART,WORK,MAIN,MARQUEE,ITEMS,LEADER,RAW,LANCZOS,load,save,read,rect,box,
                           native_crop,crop_array,bounds,write_pair,pair_row)
from winter_final_frames26 import frames,frame,encode_cycle
from winter_receiver26 import corrected

MQ=(683,560,426,342)
SPILL=(520,500,880,580)
BRIDGE=(264,754,204,216)
THROUGH=(525,545,630,480)


def fitted(path,r):
    return np.asarray(corrected(native_crop(path,r),r,review08=True))


def opacity(mask):
    return np.asarray(Image.fromarray(np.uint8(mask)*255).filter(ImageFilter.MaxFilter(5)))>0


def rgba(rgb,alpha):
    out=np.dstack((rgb,alpha))
    out[alpha==0,:3]=0
    return out


def placed(r,local):
    x,y,w,h=local
    return (r[0]+x,r[1]+y,w,h)


def atlas_rects(mask,limit=2):
    """Split sparse depth bands at integer stage coordinates; keep every native pixel."""
    initial=bounds(mask)
    if initial is None:return []
    def visit(r,remaining):
        x,y,w,h=r
        if not remaining or w*h<10000:return [r]
        best_area=w*h;best=[]
        for vertical in (True,False):
            length=w if vertical else h
            for cut in {length//4,length//2,3*length//4}:
                if cut<1 or cut>=length:continue
                regions=((x,y,cut,h),(x+cut,y,w-cut,h)) if vertical else ((x,y,w,cut),(x,y+cut,w,h-cut))
                children=[]
                for region in regions:
                    b=bounds(crop_array(mask,region))
                    if b:children.append(placed(region,b))
                area=sum(c[2]*c[3] for c in children)
                if len(children)==2 and area<best_area:best_area=area;best=children
        if w*h-best_area<max(3000,.28*w*h):return [r]
        return [leaf for child in best for leaf in visit(child,remaining-1)]
    return visit(initial,limit)


def row(name,r,z,folder='slices',**fields):
    file=folder+'/'+name+'.png' if folder else name+'.png'
    return dict(name=name,file=file,file_2x=file[:-4]+'@2x.png',**dict(zip(('x','y','w','h'),r)),
                z_index=int(z),blend='source-over',**fields)


def sheet(folder,name,r,z,parent,signal,entries,extra=None,steady=False):
    """Each PNG cell has its own resampling border. Keep native sheets <= 4096 px wide."""
    x,y,w,h=r
    if w>256 or h>256:
        for dy in range(0,h,192):
            for dx in range(0,w,192):
                cut=(dx,dy,min(192,w-dx),min(192,h-dy))
                sheet(folder,f'{name}_{dx}_{dy}',placed(r,cut),z,parent,signal,entries,extra,steady)
        return
    # Crop empty borders before allocating the full sheet. Keep a single-cell steady response.
    peak=np.zeros((2*h,2*w),np.uint8)
    first=signal(0,r)
    changing=False
    for i in range(1 if steady else 48):
        cell=first if i==0 else signal(i,r)
        np.maximum(peak,cell.max(2),out=peak)
        changing |= not np.array_equal(cell,first)
    b=bounds(peak>1)
    if not b:return
    cw,ch=b[2:];fcount,cols,rows=(48,8,6) if changing else (1,1,1)
    big=Image.new('RGB',(2*cw*cols,2*ch*rows));small=Image.new('RGB',(cw*cols,ch*rows))
    for i in range(fcount):
        cell=Image.fromarray(np.ascontiguousarray(crop_array(first if i==0 else signal(i,r),b)))
        p=(i%cols*cw,i//cols*ch)
        big.paste(cell,(p[0]*2,p[1]*2));small.paste(cell.resize((cw,ch),LANCZOS),p)
    q=row(name,placed(r,b),z,'prop_loops',parent=parent)
    q.update(format='png-spritesheet',blend='plus-lighter',frames=fcount,columns=cols,rows=rows,fps=24,
             loop_seconds=fcount/24,frame_width=cw,frame_height=ch,frame_order='row-major',phase_offset=0,
             clock='existing-sign/master-6s')
    q.update(extra or {});write_pair(folder,q['file'],big,small);entries.append(q)


class Layers:
    def __init__(self,m):
        self.m=m
        self.ids=np.asarray(read(RAW/'depth-ids.png'))
        self.names=load(RAW/'depth-names.json')
        self.p=frames()
        self.mn=frame('minimum');self.hi=frame('maximum');self.running=frame('running-minimum')
        self.bg=self.mn.copy()
        self.lit=self.p[0].copy()
        self.empty=np.asarray(corrected(read(RAW/'background.png'),review08=True))
        self.through_ids=np.zeros_like(self.ids)
        crop_array(self.through_ids,THROUGH)[:]=native_crop(RAW/'through-ids.png',THROUGH)
        self.behind=self.mn.copy()
        through=fitted(RAW/'through-glass.png',THROUGH)
        crop_array(self.behind,THROUGH)[:]=np.uint8(np.clip(through.astype(np.int16)+crop_array(self.mn,THROUGH)-crop_array(self.p[0],THROUGH),0,255))
        self.under_canopy=self.p[0].copy()
        crop_array(self.under_canopy,MQ)[:]=fitted(RAW/'foreground/under-marquee.png',MQ)
        self.secondary=np.zeros(self.mn.shape[:2],bool)
        self.own=np.zeros(self.mn.shape[:2],np.uint16)
        self.groups=[]
        self.mq=load(ART/'out10tm/marquee.json')
        self.mq.update(asset_root='roxy3d/out10xm/',brief=26,date='5 Dec 2026',render_layers=[],prop_loops=[],
                       draw_notes=['Blank letterboards. Use the existing page text quads and the master clock.'])
        self.mq['parents']={}
        self.external=[]
        self.claw=[]
        self.spill=[]
        self.cores=[]

    def coverage(self,name,r,path=None):
        d=crop_array(self.ids,r)
        hit=(d[:,:,0]==self.names.index(name))
        if path and path.exists():
            a=np.asarray(native_crop(path,r,'RGBA').getchannel('A')).copy()
            if name!='marquee':a[~opacity(hit)]=0
        else:a=np.uint8(hit)*255
        return d,a

    def owner(self,q,a,folder,kind='normal'):
        if not np.any(a):return
        r=rect(q);self.groups.append((q,a,folder,kind))
        owner=crop_array(self.own,r);owner[a>0]=len(self.groups)

    def cut(self,r,a,under=None):
        # Put the true alternate view under opaque foregrounds. A two-code edge
        # keeps its measured composite color and alpha coverage without black fringes.
        mask=a>=253
        backdrop=crop_array(self.empty,r) if under is None else under
        crop_array(self.bg,r)[mask]=backdrop[mask]
        crop_array(self.lit,r)[mask]=backdrop[mask]

    def original(self,q):
        r=rect(q);name=q['name']
        path=RAW/'foreground'/(name+'.png')
        d,primary=self.coverage(name,r,path);d=d.copy()
        a=primary.copy();rgb=crop_array(self.mn,r).copy()
        second=crop_array(self.through_ids,r);back=crop_array(self.behind,r)
        first=d[:,:,0];mq=self.names.index('marquee')
        extra=np.zeros(a.shape,bool)
        if path.exists():
            isolated=np.asarray(native_crop(path,r,'RGBA').getchannel('A'))
            if name in ('glass_left','glass_right'):
                extra=(first==mq)&(isolated>0)
            else:
                front=np.isin(first,[mq,self.names.index('glass_left'),self.names.index('glass_right')])
                extra=front&(second[:,:,0]==self.names.index(name))&(isolated>0)
                d[extra]=second[extra]
            a[extra]=isolated[extra];rgb[extra]=back[extra]
            crop_array(self.secondary,r)[extra]=True
        self.cut(r,primary)
        if name in ('glass_left','glass_right'):
            # Recover straight glass color against the measured underlying room. The
            # page displays a whole parent and one depth slice at each covered pixel.
            target=crop_array(self.mn,r).copy()
            target[extra]=crop_array(self.under_canopy,r)[extra]
            alpha=a.astype(np.float32)[:,:,None]/255
            effective=1-(1-alpha)**2
            trans=1-effective
            # AgX transmission is not simple screen-space alpha. Keep the clean
            # exposure as close as possible while allowing an in-gamut straight color.
            denominator=np.maximum(.00001,trans)
            clean=np.clip(back,np.maximum(0,(target-255*effective)/denominator),np.minimum(255,target/denominator))
            clean=np.where(trans<.00001,back,clean)
            fg=(target-clean*trans)/np.maximum(.00001,effective)
            visible=a>0
            rgb[visible]=np.rint(fg[visible]).clip(0,255).astype(np.uint8)
            crop_array(self.bg,r)[visible]=np.rint(clean[visible]).clip(0,255).astype(np.uint8)
            crop_array(self.lit,r)[visible]=crop_array(self.bg,r)[visible]
        write_pair(MAIN,q['file'],rgba(rgb,a))
        parts=q['depth_slices']
        if not parts:
            self.owner(q,primary,MAIN);return
        # Match true camera-space depth to the existing tile-slice depths within each
        # authored crop. This preserves the page's special cases and registration.
        depth=1000+25*(d[:,:,1].astype(np.int32)-48)+13
        nearest=np.full(a.shape,-1,np.int16);distance=np.full(a.shape,1_000_000,np.int32)
        for i,s in enumerate(parts):
            sx,sy,sw,sh=rect(s)
            local=(max(0,sx-r[0]),max(0,sy-r[1]),min(r[0]+r[2],sx+sw)-max(r[0],sx),min(r[1]+r[3],sy+sh)-max(r[1],sy))
            if min(local[2:])<=0:continue
            val=np.abs(crop_array(depth,local)-s['z_index']);best=crop_array(distance,local);take=val<best
            crop_array(nearest,local)[take]=i;best[take]=val[take]
        self.owner(dict(q,z_index=min(s['z_index'] for s in parts)),np.where(nearest<0,primary,0).astype(np.uint8),MAIN)
        for i,s in enumerate(parts):
            rr=rect(s);full=np.zeros((rr[3]*2,rr[2]*2),np.uint8);front=full.copy();color=crop_array(self.mn,rr).copy()
            xx=max(r[0],rr[0]);yy=max(r[1],rr[1]);w=min(r[0]+r[2],rr[0]+rr[2])-xx;h=min(r[1]+r[3],rr[1]+rr[3])-yy
            if min(w,h)>0:
                l=(xx-r[0],yy-r[1],w,h)
                dest=(xx-rr[0],yy-rr[1],w,h)
                crop_array(full,dest)[:]=np.where(crop_array(nearest,l)==i,crop_array(a,l),0)
                crop_array(front,dest)[:]=np.where(crop_array(nearest,l)==i,crop_array(primary,l),0)
                crop_array(color,dest)[:]=crop_array(rgb,l)
            write_pair(MAIN,s['file'],rgba(color,full))
            self.owner(s,front,MAIN)

    def new_stack(self,name,r,d,a,folder,marquee=False):
        if not np.any(a):return
        g=d[:,:,1].astype(np.int32)
        # Border samples can pick the next first hit. Extend depth from the
        # registered geometry, clamped to its visible 1st/99th percentiles.
        samples=g[(a>200)&(d[:,:,0]==self.names.index(name))]
        if not samples.size:raise ValueError('Missing depth '+name)
        lo,hi=np.percentile(samples,[.2,99.8]);step=1 if marquee else 3
        bands=(g.clip(int(lo),int(hi))//step)*step
        stem='marquee_body' if marquee else 'winter_trim'
        children=[]
        for k in np.unique(bands[a>0]):
            alpha=np.where(bands==k,a,0).astype(np.uint8)
            cuts=[bounds(alpha>0)] if marquee else atlas_rects(alpha>0)
            z=int(1000+(k-48)*25+13)
            for index,b in enumerate(cuts):
                rr=placed(r,b)
                suffix='_'+str(index) if len(cuts)>1 else ''
                q=row(stem+'_'+str(z)+suffix,rr,z,parent=stem,depth_sort_key=z)
                piece=crop_array(alpha,b)
                write_pair(folder,q['file'],rgba(crop_array(self.mn,rr),piece))
                children.append(q);self.owner(q,piece,folder,'marquee' if marquee else 'normal')
        if not marquee:
            # First-hit classification partitions the trim exactly. A second full-screen
            # copy provides no additional coverage and costs another 32 MiB at 2x.
            self.m['occluders'].extend(children);self.m['render_layers'].extend(children)
            return
        parent=row(stem,r,min(s['z_index'] for s in children),'',depth_slices=children)
        parent.update(file='body.png',file_2x='body@2x.png',draw=False,depth_slices=[s['name'] for s in children])
        self.mq['parents']['body']=parent
        self.mq['render_layers']=children
        write_pair(folder,parent['file'],rgba(crop_array(self.mn,r),a))

    def stack(self):
        m=self.m
        for directory,pattern in ((MAIN,'winter_trim*.png'),(MAIN/'slices','winter_trim_*.png'),
                                  (MAIN/'prop_loops','winter_light_*.png'),(MAIN/'prop_loops','wet_entrance_neon*.png'),
                                  (MARQUEE/'slices','marquee_body_*.png'),(MARQUEE/'prop_loops','marquee_chase_*.png')):
            for old in directory.glob(pattern):old.unlink()
        m['prop_loops']=[q for q in m['prop_loops'] if q['name']!='wet_snack']
        for tag in ('','@2x'):(MAIN/'prop_loops'/('wet_snack'+tag+'.png')).unlink(missing_ok=True)
        for q in list(m['occluders']):self.original(q)
        d=self.ids
        hit=(d[:,:,0]==self.names.index('winter_trim'))&(d[:,:,2]>6)
        # Street state overlays and the far doors sit below walkers. Their signed native
        # footprint has to be in the background where those overlays can replace it.
        for patch in m['street_states']['overlays']:
            area=crop_array(hit,rect(patch));im=read(MAIN/patch['file_2x'],'RGBA')
            area[np.asarray(im.getchannel('A'))>0]=False
        for door in m['door_anims']:
            w,h=door['w']*2,door['h']*2
            alpha=read(MAIN/door['file_2x'],'RGBA').getchannel('A')
            open_core=np.asarray(alpha.crop((w,h,2*w,2*h)))>0
            crop_array(hit,rect(door))[open_core]=False
        b=bounds(hit)
        if b:
            a=np.uint8(crop_array(hit,b))*255
            self.cut(b,a);self.new_stack('winter_trim',b,crop_array(d,b),a,MAIN)
        d,a=self.coverage('marquee',MQ,RAW/'marquee-alpha.png')
        under=crop_array(self.under_canopy,MQ).copy()
        secondary=crop_array(self.secondary,MQ)
        under[secondary]=crop_array(self.behind,MQ)[secondary]
        self.cut(MQ,a,under)
        self.new_stack('marquee',MQ,d,a,MARQUEE,True)
        l=load(LEADER/'leader.json')['render_layers'][0];r=rect(l)
        leader=np.asarray(native_crop(RAW/'leader.png',r,'RGBA').getchannel('A'))
        self.cut(r,leader,fitted(RAW/'foreground/under-leader.png',r))
        # Menu paint is drawn by the items pack on top of the ticket-wall slice.
        for q in m['render_layers']:
            if q['name'] in ('christmas_tree','christmas_festoon'):m['occluders'].append(q.copy())
        self.bridge()
        for file in ('bg.png','lit_bg.png','lit_bg_dry.png'):write_pair(MAIN,file,self.lit)
        write_pair(MAIN,'base.png',self.bg)
        write_pair(MAIN,'lights_off.png',frame('off'))
        m['lights_off']={'file':'lights_off.png','file_2x':'lights_off@2x.png','composition':'independent full camera exposure, separate tree and festoon omitted'}
        return self

    def bridge(self):
        clear=fitted(RAW/'bridge-clear.png',BRIDGE)
        q=next(q for q in self.m['occluders'] if q['name']=='bridge_board')
        old=np.asarray(read(MAIN/q['file_2x'],'RGBA').getchannel('A'))
        mask=np.zeros(clear.shape[:2],np.uint8);crop_array(mask,(q['x']-BRIDGE[0],q['y']-BRIDGE[1],q['w'],q['h']))[:]=old
        # This region also contains the shelter. Preserve other drawable layers
        # in their own stack, with the shelter and street visible in the flat fallback.
        for name,src in [('base',self.bg),('lit_bg',self.lit),('lit_bg_dry',self.lit),('full',self.p[0])]:
            target=crop_array(src,BRIDGE).copy()
            sel=opacity(mask>0)
            target[sel]=clear[sel];write_pair(ITEMS,'bridge-'+name+'.png',target)

    def signals(self):
        props_dir=ART/self.m['brief104']['layer_packs']['props']
        if not props_dir.exists():props_dir=MAIN.parent/props_dir.name
        props=load(props_dir/'props.json')
        reserve_props=self.m.get('cloud_contract',{}).get('prop_emitters_in_base',True)
        for q in (props['render_layers'] if reserve_props else []):
            # The existing independent TV and jukebox controls add their own light.
            # Reserve their measured native range before encoding the ambient cycle.
            r=rect(q);src=np.asarray(read(props_dir/q['file_2x']))
            available=crop_array(self.hi,r)-crop_array(self.mn,r)
            self.external.append((r,np.minimum(src,available)))
        for i,q in enumerate(self.m['claw']['chase_layers']):
            r=rect(q);cells=[crop_array(self.p[j],r) for j in range(48)]
            on=np.mean([v for j,v in enumerate(cells) if (j//3)%4==i],axis=0)
            cold=np.mean([v for j,v in enumerate(cells) if (j//3)%4!=i],axis=0)
            orig=np.asarray(read(ART/'out10t'/q['file_2x']))
            add=np.uint8(np.rint(np.maximum(0,on-cold)).clip(0,255))
            add[orig.max(axis=2)<2]=0
            write_pair(MAIN,q['file'],add);q['peak']=int(add.max());self.claw.append((r,add))
        dark=fitted(RAW/'lights/marquee-off.png',SPILL).astype(np.int16)
        for i in range(4):
            one=fitted(RAW/'lights'/f'marquee-{i}.png',SPILL)
            self.spill.append(np.maximum(one.astype(np.int16)-dark,0).astype(np.uint8))
        # Restrict isolated colored spill to native receiver pixels. The rest of the
        # camera exposure, including indirect multi-source response, stays in the global delta.
        mask=(crop_array(self.own,SPILL)==0)
        self.spill=[a*mask[:,:,None] for a in self.spill]
        active=opacity(np.max(np.maximum.reduce(self.spill),2)>5)
        self.spill=[a*active[:,:,None] for a in self.spill]
        b=bounds(active)
        if b:
            r=placed(SPILL,b)
            sheet(MARQUEE,'marquee_chase_under',r,5,'marquee',
                  self.under,self.mq['prop_loops'],{'depth_owner':'ground'})
        for idx,(q,a,folder,kind) in enumerate(self.groups,1):
            r=rect(q);owned=crop_array(self.own,r)==idx
            if not np.any(owned):continue
            peak=(crop_array(self.hi,r)-crop_array(self.mn,r)).max(2)
            sel=owned&(peak>=4)
            b=bounds(sel)
            if not b:continue
            rr=placed(r,b)
            # Restore what an opaque foreground hides of the underlying brighter video.
            opacity_weight=crop_array(np.where(sel,a,0).astype(np.uint16),b)
            nm='marquee_chase_body_'+str(q['z_index']) if kind=='marquee' else ('wet_' if q['name'].startswith('entrance_neon') else 'winter_light_')+q['name']
            entries=self.mq['prop_loops'] if kind=='marquee' else self.m['prop_loops']
            def weight(sub):
                return crop_array(opacity_weight,(sub[0]-rr[0],sub[1]-rr[1],sub[2],sub[3]))[:,:,None]
            def steady_part(i,sub):
                base=crop_array(self.running,sub)-crop_array(self.mn,sub)
                # Independent claw/tube/TV controls need their reserved output in every phase.
                if any(not (sub[0]+sub[2]<=cr[0] or cr[0]+cr[2]<=sub[0] or sub[1]+sub[3]<=cr[1] or cr[1]+cr[3]<=sub[1]) for cr,cl in [*self.claw,*self.external]):
                    base=np.minimum.reduce([self.delta(k,sub) for k in range(12)]+[base])
                return np.uint8((base.astype(np.uint16)*weight(sub)+127)//255)
            steady=steady_part(0,rr)
            swing=(crop_array(self.hi,rr)-crop_array(self.running,rr)).max(2)
            neighbor=np.asarray(Image.fromarray(swing).filter(ImageFilter.BoxBlur(2)))
            varying=(swing>=8)|((swing>=3)&(neighbor>=3))
            def delta(i,sub):
                values=np.uint8((self.delta(i,sub).astype(np.uint16)*weight(sub)+127)//255)
                local=(sub[0]-rr[0],sub[1]-rr[1],sub[2],sub[3])
                return (values-np.minimum(values,crop_array(steady,local)))*crop_array(varying,local)[:,:,None]
            def constant(i,sub):
                return crop_array(steady,(sub[0]-rr[0],sub[1]-rr[1],sub[2],sub[3]))
            sheet(folder,nm+'_steady',rr,q['z_index']+1,q['name'],constant,entries,{'parent_slices':[q['name']]},True)
            # Tighten the animated sheet to pixels with measurable phase variation.
            dynamic=bounds(varying&(opacity_weight>0))
            if dynamic:sheet(folder,nm,placed(rr,dynamic),q['z_index']+1,q['name'],delta,entries,{'parent_slices':[q['name']]})
        self.mq['brief104']={
            'body':'Native revision 08 canopy, blank letterboards, straight-alpha body and first-hit depth slices.',
            'body_chase':'Unsigned native light above the phase minimum at the depth of its receiving canopy slice.',
            'receiver_chase':'Four individually isolated bulb circuits measured on the winter surfaces. Their ground contribution is separated from the background video.',
            'baked_shadow_and_steady_spill':True,
        }
        self.mq['depth_contract']['order_offsets']={'body':0,'chase':1}
        self.mq['depth_contract']['source']='Native first-hit position on the approved winter scene, u=X and v=-Y.'
        save(MARQUEE/'marquee.json',self.mq)
        return self

    def delta(self,i,r):
        delta=crop_array(self.p[i],r)-crop_array(self.mn,r)
        for cr,cl in [self.claw[(i//3)%4],*self.external]:
            x=max(cr[0],r[0]);y=max(cr[1],r[1]);w=min(cr[0]+cr[2],r[0]+r[2])-x;h=min(cr[1]+cr[3],r[1]+r[3])-y
            if w>0 and h>0:
                dst=crop_array(delta,(x-r[0],y-r[1],w,h))
                np.subtract(dst,np.minimum(dst,crop_array(cl,(x-cr[0],y-cr[1],w,h))),out=dst)
        return delta

    def under(self,i,r=SPILL):
        local=(r[0]-SPILL[0],r[1]-SPILL[1],r[2],r[3])
        native=self.delta(i,r)
        # The 0.35 floor travels with the switchable light. Limit a linear combination
        # of isolated exposures to the actual measured, display-transformed signal.
        weights=[.35+.65*(.5+.5*math.cos(math.tau*i/48-g*math.pi/2)) for g in range(4)]
        value=sum(crop_array(v,local)*np.float32(w) for v,w in zip(self.spill,weights))
        return np.minimum(np.uint8(np.rint(value).clip(0,255)),native)

    def video(self):
        marquee=np.uint16([i for i,g in enumerate(self.groups,1) if g[-1]=='marquee'])
        canopy=np.isin(self.own,marquee)
        def camera(i):
            d=self.delta(i,(0,0,1920,1080));d[canopy]=0
            crop_array(d,SPILL)[:]-=self.under(i)
            return d
        for key,size in [('light_loop_2x',(3840,2160)),('light_loop',(1920,1080))]:
            def seq():
                for i in range(48):
                    v=camera(i)
                    yield v if size[0]==3840 else np.asarray(Image.fromarray(v).resize(size,LANCZOS))
            encode_cycle(MAIN/self.m[key],seq(),size)
