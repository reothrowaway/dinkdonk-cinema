import * as T from 'three';
import {retryAsset} from './three-materials.js';
import {houseScreen} from './three-preshow.js';
import {hallQuake,hallShader} from './three-cataclysm.js';

// A and B now identify camera spans, never additional room models.
// The two resident rooms are already registered in the production world.
const cut=1100,end=1600,clamp=x=>T.MathUtils.clamp(x,1,end);
// Owner, 20 Dec 2026: the lobby and the auditorium are one place. The auditorium already stands behind screen door 1
// (its entrance corridor starts in that doorway), so the flight walks from one room into the other without the dark
// hand-off: both rooms show around the doorway, the exposure eases instead of dipping to black, and the end of the
// auditorium's corridor that pokes into the lobby is trimmed while the lobby shows. ?flyjoin=0 = the old hand-off.
const join=new URLSearchParams(location.search).get('flyjoin')!=='0';
// Rows that show both rooms, and the world z of the back of the lobby's door 1 reveal (doors-24-solid reaches -0.74).
const bothFrom=1000,bothTo=1150,reveal=-.75;
// Exposure in the hallway, in stops. The auditorium's own view runs at 0.
const HALL=.15;

// Keep z <= limit (mesh space) on an indexed, non-interleaved geometry. The trimmed copy shares the original vertex
// buffers (no second copy of the big hall meshes) with a new index. Triangles cut by the plane go to a small patch.
function clipAt(g,limit){
  const p=g.attributes.position,idx=g.index;
  if(!idx||Object.values(g.attributes).some(a=>a.isInterleavedBufferAttribute))return null;
  // Side of the plane once per vertex: most triangles lie fully on one side (perf 22 Dec 2026, was a 170 ms stop as the
  // first flight took off).
  const near=new Uint8Array(p.count);
  for(let i=0;i<p.count;i++)near[i]=p.getZ(i)<=limit?1:0;
  const names=Object.keys(g.attributes),patch={},keep=[];
  for(const n of names)patch[n]=[];
  let cut=false;
  const copy=(a,b,t)=>{
    for(const n of names){
      const at=g.attributes[n],w=at.itemSize;
      for(let k=0;k<w;k++){const va=at.array[a*w+k];patch[n].push(va+(at.array[b*w+k]-va)*t);}
    }
  };
  for(let i=0;i<idx.count;i+=3){
    const a=idx.getX(i),b=idx.getX(i+1),c=idx.getX(i+2),n=near[a]+near[b]+near[c];
    if(n===3){keep.push(a,b,c);continue;}
    cut=true;
    if(!n)continue;
    const v=[a,b,c],z=v.map(j=>p.getZ(j)),inside=z.map(x=>x<=limit);
    // One-plane polygon clip in winding order; fan the 3 or 4 corners.
    const corners=[];
    for(let k=0;k<3;k++){
      const a=v[k],b=v[(k+1)%3],l=(k+1)%3;
      if(inside[k])corners.push([a,a,0]);
      if(inside[k]!==inside[l])corners.push([a,b,(limit-z[k])/(z[l]-z[k])]);
    }
    for(let k=1;k+1<corners.length;k++)for(const c of [corners[0],corners[k],corners[k+1]])copy(...c);
  }
  if(!cut)return null;
  const trimmed=new T.BufferGeometry();
  for(const n of names)trimmed.setAttribute(n,g.attributes[n]);
  trimmed.setIndex(keep);
  trimmed.computeBoundingBox();trimmed.computeBoundingSphere();
  let extra=null;
  if(patch.position.length){
    extra=new T.BufferGeometry();
    for(const n of names){
      const at=g.attributes[n];
      extra.setAttribute(n,new T.BufferAttribute(new at.array.constructor(patch[n]),at.itemSize,at.normalized));
    }
    extra.computeBoundingBox();extra.computeBoundingSphere();
  }
  return {trimmed,extra};
}

// The hall's entrance corridor runs on into the lobby (to world z +2.25) for the walkers' entrance route. Trim it at
// the lobby's door reveal while the lobby is drawn; the auditorium's own camera keeps the whole corridor.
async function stubTrim(root,worldZ){
  root.updateMatrixWorld(true);
  const list=[],meshes=[];
  root.traverse(o=>{
    const e=o.matrixWorld.elements;
    if(!o.isMesh||e[0]!==1||e[5]!==1||e[10]!==1||e[4]||e[8]||e[1]||e[9]||e[2]||e[6])return;
    meshes.push([o,worldZ-e[14]]);
  });
  let from=performance.now();
  for(const [o,limit] of meshes){
    // a few milliseconds per page frame: this runs while the lobby is on screen
    if(performance.now()-from>6){await new Promise(r=>requestAnimationFrame(r));from=performance.now();}
    const full=o.userData.fullGeometry||o.geometry;   // (three-cut.js may have its shorter copy mounted)
    const clip=clipAt(full,limit);
    if(!clip)continue;
    let patch=null;
    if(clip.extra){
      patch=new T.Mesh(clip.extra,o.material);
      patch.name='Corridor trim';
      patch.visible=false;
      o.add(patch);
    }
    list.push([o,full,clip.trimmed,patch]);
  }
  let on=false;
  const set=value=>{
    if(value===on)return;
    on=value;
    for(const [o,full,trimmed,patch] of list){
      o.geometry=on?trimmed:full;o.userData.trimmed=on;   // (three-hall-quake.js leaves it alone meanwhile)
      if(patch)patch.visible=on;
    }
  };
  set.parts=list;
  return set;
}

// The auditorium's cutaway leaves one side, the ceiling and the back of
// the jamb open. Restore just those twelve flat F97 panels during entry.
function lining(root,panels,down){
  const lining=new T.Group();
  lining.name='Corridor lining';
  const surface=new T.ShaderMaterial({
    uniforms:{...hallQuake,down},side:T.DoubleSide,
    vertexShader:`varying vec3 site;
      void main(){
        site=position;
        gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
      }`,
    fragmentShader:hallShader+`varying vec3 site;
      uniform float down;
      void main(){
        // The room side of the hallway is open in the auditorium's own view, so these walls only exist for the flight. They
        // continue the real left wall (gold over deep green, thin gold rail) and take the light of its two lamps
        // (owner, 22 Dec 2026, queue 132: "make the transition hallway look like the auditorium one").
        vec3 p=site;
        float cap=step(.88,p.y)*(1.-step(.9,p.y)),upper=step(.9,p.y);
        vec3 base=mix(vec3(.011,.052,.040),vec3(.205,.118,.036),upper);
        base=mix(base,vec3(.30,.20,.06),cap);
        if(p.y<.1)base=vec3(.012,.030,.027);
        if(p.y>2.59)base=vec3(.045,.040,.022);   // a hair under the ceiling itself: exactly 2.6 flickered
        float lamp=0.;
        for(int i=0;i<2;i++){
          vec3 d=p-vec3(.44,1.83,17.2+2.1*float(i));
          lamp+=1./(.55+dot(d,d));
        }
        float corner=clamp(min(p.z-14.94,2.55-p.x)*5.,0.,1.);
        float edge=min(p.y,2.6-p.y);
        float grain=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))));
        vec3 light=vec3(.055,.058,.050)*(1.-.7*down)+lamp*vec3(1.,.80,.50)*mix(.62,.20,down);
        gl_FragColor=vec4(base*light*(.94+.12*grain)*(.72+.28*corner)*(.55+.45*smoothstep(0.,.22,edge)),1.);
        if(quake>0.)gl_FragColor.rgb=hallLight(gl_FragColor.rgb,mix(base,vec3(.20,.040,.045),upper),site);
      }`
  });
  for(const [x,y,z,X,Y,Z] of panels){
    const geometry=new T.BoxGeometry(X-x,Y-y,Z-z);
    geometry.translate((X+x)/2,(Y+y)/2,(Z+z)/2);
    lining.add(new T.Mesh(geometry,surface));
  }
  // Three open risers between the stepped underside panels otherwise
  // reveal the seats overhead when looking up the tunnel from the jamb.
  const fascia=new T.MeshBasicMaterial({color:0x240e15});
  for(let i=0;i<3;i++){
    const strip=new T.Mesh(new T.BoxGeometry(2.65,.226,.025),fascia);
    strip.position.set(1.485,1.46+i*.2177,10.815+1.4*i);
    lining.add(strip);
  }
  lining.visible=false;
  root.add(lining);
  return lining;
}

function rigDoors(lobby,hall,split,treeFade,joined){
  // The hall export batches the lintel, both jambs and the upholstery
  // on the left slab into DoorR. Keep the hardware on its physical leaf.
  const left=hall.getObjectByName('DoorL'),right=hall.getObjectByName('DoorR');
  right.traverse(o=>{
    if(!o.isMesh)return;
    split(o,hall,'Fixed jamb',(x,y)=>x<.86||x>2.04||y>1.8);
    split(o,left,'Left upholstery',x=>x<1.45);
  });
  const seal=new T.Mesh(new T.BoxGeometry(.045,1.755,.012),new T.MeshBasicMaterial({color:0x1d0c10}));
  seal.position.set(1.45,.906,14.835);
  left.add(seal);
  const swing=new T.Matrix4(),origin=new T.Matrix4();
  function rotate(o,x,angle){
    o.matrixAutoUpdate=false;
    o.matrix.makeTranslation(x,0,14.868).multiply(swing.makeRotationY(angle))
      .multiply(origin.makeTranslation(-x,0,-14.868));
    o.matrixWorldNeedsUpdate=true;
  }
  // The real curtain is one batch across all three screens. Part only
  // the first opening. Fold 10 sits just behind the last fold on the left.
  const folds=[new T.Group(),new T.Group()];
  lobby.add(...folds);
  lobby.getObjectByName('Curtains').traverse(o=>{
    if(!o.isMesh||o.geometry.boundingBox?.max.z>0)return;
    split(o,folds[0],'Left velvet',(x,y,z)=>x>4.3&&x<(z>-.62?4.803:4.77)&&z>-.69&&z<-.56);
    split(o,folds[1],'Right velvet',(x,y,z)=>x>4.79&&x<5.33&&z>-.69&&z<-.56);
  });
  // A light trap beyond the parted folds prevents the open back of the
  // cutaway model from showing sky through the entrance before blackout.
  // Joined rooms: the trimmed hall corridor itself lies beyond the folds, so no trap.
  const trap=new T.Mesh(new T.BoxGeometry(1.4,1.9,1.1),
    new T.MeshBasicMaterial({color:0x030204,side:T.BackSide}));
  trap.position.set(4.8,.89,-.82);
  if(!joined)lobby.add(trap);
  // The dark board that closes door 1 behind the folds (z -0.68 to -0.74). It stays for the lobby's own camera and
  // lifts while the flight shows both rooms, so the lens sees down the hall's corridor.
  const backing=new T.Group();
  backing.name='Door 1 backing';
  if(joined){
    lobby.getObjectByName('Static').traverse(o=>{
      if(o.isMesh&&o.material.name==='doors-24-solid')
        split(o,backing,'Backing',(x,y,z)=>x>4.2&&x<5.4&&y<1.56&&z>-.745&&z<-.675);
    });
    lobby.add(backing);
  }
  // With that board lifted, the hall's walls showed in slits past the outer edges of the parted folds. Two dark boards close them.
  const slits=new T.Group();
  slits.name='Corridor boards';slits.visible=false;
  if(joined){
    const black=new T.MeshBasicMaterial({color:0x030204});
    for(const [x,X] of [[3.45,4.25],[5.35,6.15]]){
      const board=new T.Mesh(new T.BoxGeometry(X-x,2.3,.012),black);
      board.name='Corridor board';
      board.position.set((x+X)/2,1.15,-.72);
      slits.add(board);
    }
    lobby.add(slits);
  }
  // The nearly parallel opening camera starts outside the 150-unit
  // sky shell. The post pass supplies its own night background.
  const shell=new T.Group();
  shell.name='Cloud shell';
  lobby.getObjectByName('Static').traverse(o=>{
    if(o.isMesh&&/^doors-[3-8]-solid$/.test(o.material.name))
      split(o,shell,'Sky',(x,y,z)=>x*x+y*y+z*z>140*140);
  });
  lobby.add(shell);
  const tree=lobby.getObjectByName('Tree');
  const winter=[];
  lobby.traverse(o=>{
    if(/ \| (street snowman|reindeer |rooftop Santa)/.test(o.userData.source))winter.push(o);
  });
  return (row,tracks,guest=0)=>{
    const partA=row>0&&row<=cut,partB=row>cut;
    // Joined: the folds stay parted until the lens has passed them (it reaches them a few rows into part B).
    const spread=partA?tracks.approach[row-1][6]:joined&&partB&&row<bothTo?tracks.approach[cut-1][6]:0;
    folds[0].position.x=-spread;folds[1].position.x=spread;
    trap.visible=partA&&row>1019;
    backing.visible=!(row>bothFrom&&row<bothTo);
    slits.visible=!backing.visible;
    shell.visible=!partA;
    for(const prop of winter)prop.visible=partA&&!lobby.userData.wrecked;   // (the snowman fell in, Santa has left)
    // Ease the fir and its glows out at the lens, before the camera
    // passes inside the branches. Bring it back only once behind us.
    treeFade.value=1-T.MathUtils.smoothstep(row,716,744)+T.MathUtils.smoothstep(row,806,820);
    tree.visible=treeFade.value>0;
    // The flight's own opening, or wider while a guest pushes through, so nobody walks through closed leaves.
    const angle=Math.max(partB?tracks.entry[row-cut-1]:0,guest);
    rotate(left,.883026,angle);rotate(right,2.016974,-angle);
  };
}

// Reframe the existing camera samples once. Travel, doors, exposure and
// timing still index the same row in either direction.
function frameStreet(frames){
  const view=new T.Matrix4(),pose=new T.Matrix4(),angles=new T.Euler(0,0,0,'YXZ');
  const focus=new T.Vector3(),position=new T.Vector3(),forward=new T.Vector3();
  const ease=(row,a,b)=>T.MathUtils.smoothstep(row,a,b);
  for(let row=2;row<630;row++){
    const i=48*(row-1);
    view.fromArray(frames,i+7);
    pose.copy(view).invert();
    position.setFromMatrixPosition(pose);
    forward.setFromMatrixColumn(pose,2);
    // Push into the facade instead of pulling past the west end of the road.
    // Aim at the cafe and follow the curb down to the bus shelter.
    if(row<351){
      const pan=ease(row,10,290),push=ease(row,5,275);
      const blend=ease(row,1,80)*(1-ease(row,267,351));
      focus.set(6-10.18*pan,1.9-.33*pan,5+5.25*pan);
      const distance=(position.y-focus.y)/forward.y;
      const span=22.63-15.72*push;
      // Preserve the clipping range of the near-parallel opening lens.
      const dolly=ease(row,92,181);
      const reach=T.MathUtils.lerp(distance,span*frames[i+23]*.5,dolly);
      const zoom=T.MathUtils.lerp(1,2*reach/(span*frames[i+23]),blend);
      frames[i+23]*=zoom;frames[i+28]*=zoom;
      position.lerp(focus.addScaledVector(forward,reach),blend);
    }
    // Track the lit side of the street. Keep the vanishing point beyond
    // the right edge until the existing swing through the entrance.
    if(row>302){
      const follow=ease(row,302,404)*(1-ease(row,548,624));
      angles.setFromRotationMatrix(pose,'YXZ');
      angles.y=T.MathUtils.lerp(angles.y,-.79+.17*ease(row,470,597),follow);
      // Start turning into the doorway as the field of view opens.
      // Otherwise the pan briefly backs up towards the far pavement.
      angles.y+=.155*ease(row,545,591)*(1-ease(row,596,630));
      const curb=ease(row,353,443)*(1-ease(row,526,608));
      angles.x-=.113*curb;
      angles.z*=1-.65*follow;
      pose.makeRotationFromEuler(angles);
      const zoom=1+.34*follow;
      frames[i+23]*=zoom;frames[i+28]*=zoom;
      position.z+=1.44*follow+.84*curb;
      position.y+=.46*follow+.41*curb;
    }
    pose.setPosition(position);
    view.copy(pose).invert().toArray(frames,i+7);
  }
}

export function flightRig({url,library,hall,audUrl,lobbyRoot,stage,camera,controls,split,prime}){
  const {near,far}=camera;
  const audRoot=hall.scene.getObjectByName('audRoot');
  let frames,tracks,doors,walls,screen,refreshAt=0,previous=0,position=0,parked=false,pace=null;
  let generation=0,loading=null,stub=null;
  async function warmHall(){
    try{
      await library.bind(hall,audUrl,null,'aud');
      doors=rigDoors(lobbyRoot,audRoot,split,library.uniforms.treeFade,join);
      flight.hallReady=true;
      flight.hallError='';
    }catch(error){
      flight.hallError='Auditorium textures unavailable, retrying';
      console.warn(flight.hallError,error);
      setTimeout(warmHall,8000);
    }
  }
  async function load(){
    async function read(file,binary=false){
      const res=await fetch(url('route/'+file),{signal:AbortSignal.timeout(30000)});
      if(!res.ok)throw Error('Flight asset unavailable '+file);
      return binary?res.arrayBuffer():res.json();
    }
    const [cameras,data]=await retryAsset(()=>Promise.all([read('camera.bin',true),read('travel.json')]));
    frames=new Float64Array(cameras);
    if(frames.length!==48*end||data.approach.length!==cut||
       data.entry.length!==end-cut||data.panels.length!==12)throw Error('Incomplete flight');
    // The flight path is shared/flight-paths/fly-N.js, whose framePath(frames,T,{cut,end}) rewrites the camera rows.
    // The owner picked candidate 3, the east approach (18 Dec 2026); ?flypath=0 plays the previous frameStreet() pass.
    const pick=new URLSearchParams(location.search).get('flypath')??'3';
    if(pick&&/^[1-9]$/.test(pick)){
      const path=await import(`./flight-paths/fly-${pick}.js`);
      path.framePath(frames,T,{cut,end});
      // A path may play some rows faster or slower (rows per authored row). Doors and fades stay on their rows.
      pace=typeof path.pace==='function'?path.pace:null;
    }else frameStreet(frames);
    if(join){
      // No dip to black at the doorway: ease from the lobby's exposure (its pass adds 0.25 stops) to the corridor's.
      for(let row=1060;row<=1140;row++){
        const stops=.25+(HALL-.25)*T.MathUtils.smoothstep(row,1060,1140);
        // The hall's grade shows the same light about 0.2 stops brighter than the lobby's: start it that much lower.
        frames[48*(row-1)+39]=row<=cut?stops-.25:stops-.2*(1-T.MathUtils.smoothstep(row,cut,1140));
      }
      // The hallway keeps the auditorium view's own light (queue 132). Past the doors the tunnel's lift comes in gently.
      for(let row=1141;row<=1260;row++){
        const i=48*(row-1)+39;
        frames[i]=T.MathUtils.lerp(HALL,frames[i],T.MathUtils.smootherstep(row,1165,1255));
      }
    }
    tracks=data;
    walls=lining(audRoot,tracks.panels,library.uniforms.down);
    if(join)stub=await stubTrim(audRoot,reveal);
    screen=houseScreen(hall.scene,flight.layout);
    flight.seats=screen.seats;
    // Joined: the lining, the trimmed corridor and the house screen first show in plain view. Prepare them now.
    if(join&&prime){
      const items=[screen.panel];
      walls.traverse(o=>{if(o.isMesh)items.push(o);});
      for(const [o,,trimmed,patch] of stub.parts){items.push([o,trimmed]);if(patch)items.push(patch);}
      void prime(items);
    }
  }
  function select(part){
    if(flight.part===part)return;
    flight.part=part;
    flight.inHall=part==='B'||part==='aud';
    hall.scene.visible=flight.inHall;
    lobbyRoot.visible=!flight.inHall;
    stage.classList.toggle('route-view',part!=='lobby');
  }
  function park(aud){
    generation++;
    parked=aud;
    flight.direction=flight.stops=previous=0;
    flight.destination=flight.approach=null;
    flight.error='';
    position=flight.row=aud?end:0;
    if(walls)walls.visible=false;
    doors?.(0,tracks);
    select(aud?'aud':'lobby');
    hall.scene.visible=flight.inHall;lobbyRoot.visible=!flight.inHall;
    stub?.(false);
    camera.matrixAutoUpdate=camera.matrixWorldAutoUpdate=!aud;
    if(!aud){
      camera.near=near;camera.far=far;
      controls.resume();window.DD_FLY?.wide();
    }
  }
  // Fetch the path and trim the corridor while the lobby idles, so the first flight takes off at once.
  async function ready(){
    if(!screen&&flight.layout&&flight.hallReady)await (loading??=load().finally(()=>{loading=null;}));
  }
  async function play({reverse=false}={}){
    const dest=reverse?'lobby':'aud';
    if(!flight.layout||!flight.hallReady||flight.destination===dest)return;
    if(!flight.direction&&flight.part===dest){
      if(flight.destination)park(dest==='aud');
      return;
    }
    const token=++generation;
    flight.destination=dest;
    flight.error='';
    try{
      await ready();
      if(token!==generation)return;
      if(!position||parked){
        await screen.refresh();
        if(token!==generation)return;
        refreshAt=performance.now()+8000;
        // Paint and load the house screen's first picture before takeoff. It used to happen as the camera entered the hall,
        // a visible stop of about 0.1 s in the doorway (queue 132, 22 Dec 2026).
        if(!reverse){screen.paint();void prime?.([screen.panel]);}
        window.DD_FLY?.wide();
      }
      flight.direction=reverse?-1:1;
      if(!position)position=reverse?end:1;
      parked=false;previous=0;
    }catch(error){
      if(token!==generation)return;
      flight.error='Flight unavailable. Retry Fly or cut directly.';
      flight.destination=null;
      console.warn(flight.error,error);
    }
  }
  function update(cam,t){
    if(parked)return;
    if(!position){controls.update(cam,t);return;}
    // Advance in authored time. Keep both sides of the dark hand-off
    // even if the previous frame took longer than the fade.
    if(previous&&flight.direction)position+=flight.direction*T.MathUtils.clamp(t-previous,0,100)*.03*(pace?pace(position):1);
    previous=t;
    if(position<1){park(false);controls.update(cam,t);return;}
    if(position>=end&&flight.direction>0){park(true);return;}
    const row=flight.row=Math.round(position),offset=48*(row-1);
    const part=row<=cut?'A':'B';
    select(part);
    if(join){
      // Around the doorway both rooms are drawn: the hall through the parted folds, the lobby's reveal around the lens.
      const both=row>bothFrom&&row<bothTo;
      hall.scene.visible=flight.inHall||both;
      lobbyRoot.visible=!flight.inHall||both;
      stub?.(lobbyRoot.visible);
    }

    camera.matrixAutoUpdate=camera.matrixWorldAutoUpdate=false;
    camera.matrixWorldInverse.fromArray(frames,offset+7);
    camera.matrixWorld.copy(camera.matrixWorldInverse).invert();
    camera.matrix.copy(camera.matrixWorld);
    camera.matrix.decompose(camera.position,camera.quaternion,camera.scale);
    camera.projectionMatrix.fromArray(frames,offset+23);
    camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert();
    camera.near=frames[offset+43];camera.far=frames[offset+44];
    controls.viewProjection.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse);
    flight.stops=frames[offset+39];
    flight.lens=frames[offset+40]?0:1;
    flight.toHall=join&&part==='A'?T.MathUtils.smoothstep(row,1062,1097):0;   // the picture's look, lobby to hall (three-post.js)
    flight.approach=part==='A'?tracks.approach[row-1]:null;
    doors(row,tracks,flight.guestDoor);
    walls.visible=part==='B'&&row<1260||join&&row>bothFrom&&row<=cut;
    if(part==='B')screen.paint();
    if(t>=refreshAt){
      refreshAt=t+8000;
      screen.refresh();
    }
  }
  const flight={play,park,update,ready,hallReady:false,hallError:'',error:'',destination:null,
    get loading(){return !!flight.destination&&!flight.direction;},row:0,part:'lobby',direction:0,stops:0,toHall:0,guestDoor:0,inHall:false,seats:[],
    async seek(row){
      if(!screen||!Number.isFinite(row))throw Error('Start flight before seeking');
      generation++;
      const next=clamp(Math.round(row));
      flight.direction=0;
      position=next;parked=false;previous=0;
    }};
  void warmHall();
  return flight;
}
