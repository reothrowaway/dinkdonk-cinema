import * as T from 'three';
import {retryAsset} from './three-materials.js';
import {houseScreen} from './three-preshow.js';

// A and B now identify camera spans, never additional room models.
// The two resident rooms are already registered in the production world.
const cut=1100,end=1600,clamp=x=>T.MathUtils.clamp(x,1,end);

// The auditorium's cutaway leaves one side, the ceiling and the back of
// the jamb open. Restore just those twelve flat F97 panels during entry.
function lining(root,panels,down){
  const lining=new T.Group();
  lining.name='Corridor lining';
  const surface=new T.ShaderMaterial({
    uniforms:{down},side:T.DoubleSide,
    vertexShader:`varying vec3 site;
      void main(){
        site=position;
        gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
      }`,
    fragmentShader:`varying vec3 site;
      uniform float down;
      void main(){
        vec3 p=site;
        float cap=step(.88,p.y)*(1.-step(.9,p.y));
        vec3 base=mix(vec3(.019,.032,.030),vec3(.039,.075,.069),step(.9,p.y));
        if(p.y<.1||p.y>=2.6)base*=.49;
        base=mix(base,vec3(.32,.147,.038),cap);
        vec2 d=p.yz-vec2(1.83,17.2);
        float lamp=1./(1.+dot(d,d));
        d.y-=2.1;
        lamp+=1./(1.+dot(d,d));
        float corner=clamp(min(p.z-14.94,2.55-p.x)*5.,0.,1.);
        float edge=min(p.y,2.6-p.y);
        float grain=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))));
        vec3 light=vec3(.44,.49,.53)+lamp*vec3(.51,.32,.13);
        gl_FragColor=vec4(base*light*(.91+.18*grain)*(.80+.2*corner)*
          (.62+.38*smoothstep(0.,.16,edge))*(1.-.77*down),1.);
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

function rigDoors(lobby,hall,split,treeFade){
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
  const trap=new T.Mesh(new T.BoxGeometry(1.4,1.9,1.1),
    new T.MeshBasicMaterial({color:0x030204,side:T.BackSide}));
  trap.position.set(4.8,.89,-.82);
  lobby.add(trap);
  // The nearly parallel opening camera starts outside the 150-unit
  // sky shell. The post pass supplies its own night background.
  const shell=new T.Group();
  shell.name='Cloud shell';
  lobby.getObjectByName('Static').traverse(o=>{
    if(o.isMesh&&/^doors-[3-8]-solid$/.test(o.material.name))
      split(o,shell,'Sky',(x,y,z)=>x*x+y*y+z*z>140*140);
  });
  lobby.add(shell);
  // In the baked room the tiny leather buttons share a draw with lamps.
  const leaves=['Screen1L','Screen1R'].map(name=>lobby.getObjectByName(name));
  lobby.getObjectByName('HouseLights').traverse(o=>{
    if(!o.isMesh)return;
    for(const [i,leaf] of leaves.entries()){
      split(o,leaf,'Tufts',(x,y,z)=>x>4.35+i*.47&&x<4.78+i*.47&&y>.22&&y<1.44&&z>.03&&z<.055);
    }
  });
  const tree=lobby.getObjectByName('Tree');
  const winter=[];
  lobby.traverse(o=>{
    if(/ \| (street snowman|reindeer |rooftop Santa)/.test(o.userData.source))winter.push(o);
  });
  return (row,tracks)=>{
    const partA=row>0&&row<=cut,partB=row>cut;
    const spread=partA?tracks.approach[row-1][6]:0;
    folds[0].position.x=-spread;folds[1].position.x=spread;
    trap.visible=partA&&row>1019;
    shell.visible=!partA;
    for(const prop of winter)prop.visible=partA;
    // Ease the fir and its glows out at the lens, before the camera
    // passes inside the branches. Bring it back only once behind us.
    treeFade.value=1-T.MathUtils.smoothstep(row,716,744)+T.MathUtils.smoothstep(row,806,820);
    tree.visible=treeFade.value>0;
    const angle=partB?tracks.entry[row-cut-1]:0;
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

export function flightRig({url,library,hall,audUrl,lobbyRoot,stage,camera,controls,split}){
  const {near,far}=camera;
  const audRoot=hall.scene.getObjectByName('audRoot');
  let frames,tracks,doors,walls,screen,refreshAt=0,previous=0,position=0,parked=false,pace=null;
  let generation=0,loading=null;
  async function warmHall(){
    try{
      await library.bind(hall,audUrl,null,'aud');
      doors=rigDoors(lobbyRoot,audRoot,split,library.uniforms.treeFade);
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
    tracks=data;
    walls=lining(audRoot,tracks.panels,library.uniforms.down);
    screen=houseScreen(hall.scene,flight.layout);
    flight.seats=screen.seats;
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
    camera.matrixAutoUpdate=camera.matrixWorldAutoUpdate=!aud;
    if(!aud){
      camera.near=near;camera.far=far;
      controls.resume();window.DD_FLY?.wide();
    }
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
      if(!screen)await (loading??=load().finally(()=>{loading=null;}));
      if(token!==generation)return;
      if(!position||parked){
        await screen.refresh();
        if(token!==generation)return;
        refreshAt=performance.now()+8000;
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
    flight.approach=part==='A'?tracks.approach[row-1]:null;
    doors(row,tracks);
    walls.visible=part==='B'&&row<1260;
    if(part==='B')screen.paint((row-cut)/30);
    if(t>=refreshAt){
      refreshAt=t+8000;
      screen.refresh();
    }
  }
  const flight={play,park,update,hallReady:false,hallError:'',error:'',destination:null,
    get loading(){return !!flight.destination&&!flight.direction;},row:0,part:'lobby',direction:0,stops:0,inHall:false,seats:[],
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
