// Queue 109 · Blue Hour. All coordinates share the lobby's X / height / Z axes.
import * as T from 'three';
import {snowRelief} from './three-snow.js';

// The winter export batches the sky shell, distant facades and oversize
// multiplex roof with the shop fronts. Keep a second index for the pullback.
// The original buffers stay available for the wide shot and the flight.
function backdrop(root) {
  const swaps = [];
  root.getObjectByName('Static')?.traverse(o => {
    if (!o.isMesh || !o.geometry.index) return;
    const g = o.geometry, original = g.index;
    if (!g.boundingBox) g.computeBoundingBox();
    const {min, max} = g.boundingBox;
    if (min.x > -7.6 && min.z > -9.6 && max.x < 15 && max.z < 22) return;
    const p = g.attributes.position, indices = original.array;
    function outside(i) {
      const x = p.getX(i), z = p.getZ(i);
      // Include the two end walls of the cut western shops up to the curb.
      return z < -9.6 || z > 22 || x > 23.1 || x < -12.1 || (x < -7.6 && z < 9.2) ||
        (x > 15 && z < -.45 && p.getY(i) > 2.9);
    }
    let keep, n = 0;
    for (let i = 0; i < indices.length; i += 3) {
      const a = indices[i], b = indices[i+1], c = indices[i+2];
      if (outside(a) || outside(b) || outside(c)) {
        keep ??= indices.slice();
        continue;
      }
      if (keep) { keep[n] = a; keep[n+1] = b; keep[n+2] = c; }
      n += 3;
    }
    if (keep) swaps.push({g, original, city: new T.BufferAttribute(keep.subarray(0,n), 1)});
  });
  return on => {
    for (const {g, original, city} of swaps) g.setIndex(on ? city : original);
  };
}

// Creases are hard so the two gable slopes and each tier of a fir
// catch different amounts of moonlight.
function shape(faces) {
  const vertices=[], indices=[];
  for(const face of faces){
    const first=vertices.length/3;
    for(const p of face)vertices.push(...p);
    for(let k=2;k<face.length;k++)indices.push(first,first+k-1,first+k);
  }
  const g=new T.BufferGeometry();
  g.setAttribute('position',new T.Float32BufferAttribute(vertices,3));
  g.setIndex(indices);
  g.computeVertexNormals();
  return g;
}

function gable() {
  const a=[-.5,-.5,-.5], b=[.5,-.5,-.5], c=[.5,-.5,.5], d=[-.5,-.5,.5];
  const e=[0,.5,-.5], f=[0,.5,.5];
  return shape([[d,c,f],[b,a,e],[a,d,f,e],[b,e,f,c]]);
}

function fir() {
  const faces=[];
  const ring=(radius,y)=>Array.from({length:6},(_,k)=>
    [radius*Math.cos(k*Math.PI/3),y,radius*Math.sin(k*Math.PI/3)]);
  const foot=ring(.066,-.5), trunk=ring(.066,-.13);
  for(let k=0;k<6;k++){
    const n=(k+1)%6;
    faces.push([foot[k],trunk[k],trunk[n],foot[n]]);
  }
  for(let tier=0;tier<3;tier++){
    const crown=ring(.5-tier*.106,-.31+tier*.197);
    for(let k=0;k<6;k++)faces.push([crown[k],[0,.12+tier*.19,0],crown[(k+1)%6]]);
  }
  return shape(faces);
}

// Taper the winter branches in the plane facing the fixed isometric rig.
function bareTree(){
  const faces=[];
  function limb(x,y,r,b,w){
    const p=(a,h)=>[a*.707,h,-a*.707];
    faces.push([p(x-w,y),p(x+w,y),p(r+w*.24,b),p(r-w*.24,b)]);
  }
  limb(0,-.5,-.028,-.05,.031);
  limb(-.028,-.09,.035,.23,.023);
  limb(.035,.21,-.055,.49,.013);
  // Stagger the forks, leaving gaps of sky between the crowns.
  for(const [x,y,a,h,r,b] of [
    [-.02,-.23,-.21,-.065,-.43,.04],[-.02,-.18,.18,-.045,.4,.14],
    [-.026,-.074,-.25,.092,-.32,.29],[0,.048,.22,.15,.37,.31],
    [-.02,-.14,.095,.105,.15,.39],[.02,.17,-.135,.24,-.24,.39],
    [-.018,.14,-.095,.33,-.105,.455],[.03,.22,.08,.32,.045,.475]
  ]){
    const s=Math.sign(a);
    limb(x,y,a,h,.022);
    limb(a,h,r,b,.014);
    limb(a,h,a+s*.038,h+.16,.013);
    limb(a+s*.02,h+.084,a-s*.045,h+.145,.009);
    limb((a+r)*.5,(h+b)*.5,r+s*.063,b-.05,.01);
    limb(r,b,r-s*.02,b+.08,.009);
    limb(r,b,r+s*.065,b+.056,.009);
  }
  return shape(faces);
}

// The existing lobby pass grades linear HDR. Keep the city below its bloom
// threshold. Object-space repeats anchor every pane and snow lip to its lot.
function blueHour(lights) {
  return new T.ShaderMaterial({
    uniforms:{
      clock:{value:0}, reveal:{value:0}, storm:{value:0}, zoom:{value:1}, streetDetail:{value:1},
      panes:{value:null}, hasPanes:{value:false},
      blizzard:lights.uniforms.blizzard, nightLevel:lights.uniforms.nightLevel
    },
    vertexShader:`
      attribute vec2 finish;
      uniform float streetDetail;
      varying vec3 site,face,local,span;
      varying vec2 surface;
      varying float elevation;
      void main(){
        vec3 vertex=position;
        if(finish.x==21.){
          float sway=(finish.y-.5)*(position.y+.5);
          vertex.xz+=vec2(.17,-.17)*sway;
          vertex.y+=sway*position.x*.28;
        }
        if(finish.x==22.)vertex.xz*=.52-.93*position.y;
        if(finish.x==16. || finish.x==18.){
          if(position.y>0.)vertex.xz*=.86;
          // Parked cars share the opaque block draw. Fade their projected
          // area to zero around the base, keeping the tires on the road.
          float scale=sqrt(streetDetail);
          vertex.xz*=scale;
          vertex.y=(vertex.y+.5)*scale-.5;
        }
        vec4 p=instanceMatrix*vec4(vertex,1.);
        surface=finish;
        site=p.xyz;
        local=position+.5;
        span=vec3(length(instanceMatrix[0].xyz),length(instanceMatrix[1].xyz),length(instanceMatrix[2].xyz));
        face=normal;
        gl_Position=projectionMatrix*modelViewMatrix*vec4(p.xyz,1.);
        elevation=gl_Position.y;
      }`,
    fragmentShader:snowRelief+`
      varying vec3 site,face,local,span;
      varying vec2 surface;
      varying float elevation;
      uniform float blizzard,storm,nightLevel,reveal,zoom,clock,streetDetail;
      uniform sampler2D panes;
      uniform bool hasPanes;
      const vec3 moon=vec3(.051,.089,.256);
      const vec3 frost=vec3(.083,.136,.282);
      const vec3 lamp=vec3(1.,.51,.19);
      const vec3 amber=vec3(1.,.54,.21);
      float windowGain(){return mix(.82*.8,1.,streetDetail);}
      float rim(float d,float w,float aa){return 1.-smoothstep(w-aa,w+aa,d);}
      float pool(vec2 p){return exp2(-.46*dot(p,p));}
      vec3 spill(vec2 d){
        float a=pool(d);
        return lamp*(.135*a+.48*a*a*a);
      }
      // The lobby's warm room and curtain are cells 0 and 6 of p93a.
      // Clamp inside each cell and use broad blinds at the distant scale.
      vec3 roomLight(vec2 uv,float seed,float time,float px){
        vec3 light=amber;
        if(hasPanes){
          vec2 st=.016+.968*clamp(uv,0.,1.);
          light=mix(amber,texture2D(panes,st/3.).rgb*vec3(1.95,1.35,.93),.67);
          if(seed>.62){
            float width=.14+.16*sin(time*.13+seed*37.)*.5;
            vec2 cloth=vec2(min(uv.x,1.-uv.x)/width,uv.y);
            vec4 panel=texture2D(panes,(vec2(0.,2.)+.016+.968*clamp(cloth,0.,1.))/3.);
            light=mix(light,panel.rgb,.8*panel.a);
          }
        }
        if(seed<.34){
          float closed=smoothstep(.32+seed,.4+seed,uv.y);
          float slat=.16*cos(uv.y*46.)*(1.-smoothstep(.025,.105,px));
          light*=1.-closed*(.68+slat);
        }
        return light;
      }
      // 1 shops, 2 apartments, 3 offices, 4 houses, 5 church.
      vec3 facade(int kind,vec2 size,vec2 uv,float seed,float px){
        bool office=kind==3, house=kind==4, chapel=kind==5;
        float rows=chapel?1.:max(1.,floor(size.y/(office?1.07:1.28)+.45));
        float columns=max(1.,floor(size.x/(office?.91:chapel?2.45:1.39)+seed));
        vec2 n=vec2(columns,rows), q=uv*n;
        vec2 cell=floor(q), f=fract(q), d=abs(f-.5);
        float a=clamp(px*n.x/size.x*.52,.012,.245);
        bool shop=kind==1 && cell.y<.5 && seed<.74;
        bool door=!office && cell.y<.5 && abs(cell.x-floor(columns*.47))<.1;
        // Most rooms share their floor's schedule. Offices stay lit in
        // longer runs across a floor, with occasional dark bays.
        float row=snowHash(vec2(cell.y,seed*43.));
        float suite=snowHash(vec2(floor(cell.x/(office?4.:2.)),cell.y)+seed*79.+face.x*7.);
        float open=shop?.70:office?.44:house?.69:chapel?.87:.51;
        vec2 halfPane=shop?vec2(.397,.319):office?vec2(.316,.33):vec2(.232,.267);
        if(chapel)halfPane=vec2(.169,.315);
        if(door){halfPane.y=.409; d.y=abs(f.y-.41);}
        vec2 edge=d-halfPane;
        if(chapel)edge.y+=max(0.,f.y-.66)*d.x*3.;
        float dist=max(edge.x,edge.y);
        float pane=rim(dist,0.,a);
        float score=mix(suite,row,office?.71:.55);
        float light=smoothstep(.98-open,1.02-open,score);
        vec3 wall=mix(vec3(.012,.008,.013),vec3(.038,.018,.017),seed);
        if(office)wall=vec3(.008,.015,.037);
        if(chapel)wall=vec3(.056,.071,.104);
        wall*=face.x>.5?.64:1.;
        wall*=.64+.36*smoothstep(0.,.75,uv.y*size.y);
        float lintel=rim(d.y,.445,a);
        wall*=.57+.43*lintel;
        // Recesses, stone sills and a little variation between brick piers.
        wall*=.64+.36*smoothstep(-.01,.094,dist);
        wall+=moon*.13*rim(abs(f.y-.186),.036,a)*rim(d.x,halfPane.x+.05,a);
        float interior=snowHash(cell.yx+seed*15.);
        wall*=.82+.31*interior;
        if(!office)wall+=vec3(.005,.003,.002)*step(.6,seed);
        if(office)wall*=.78;
        if(!office){
          float brick=snowHash(floor(vec2(q.x*4.+.5*mod(floor(q.y*11.),2.),q.y*11.)));
          wall*=1.+(.5-brick)*.24*(1.-smoothstep(.055,.175,px));
        }
        if(office)wall+=vec3(.012,.017,.027)*rim(.5-d.x,.061,a);
        wall+=moon*.22*rim((1.-uv.y)*size.y,.11,px*.52);
        vec3 glow=roomLight((f-.5)/(2.*halfPane)+.5,interior,clock,px);
        glow*=windowGain()*(.16+.40*suite*suite+.52*interior*interior)*(office?.48:shop?.64:1.);
        // A few apartments change over two seconds at staggered intervals.
        if(!office && !shop && interior>.85){
          float phase=fract(clock/240.+suite*7.+interior)*240.;
          float off=smoothstep(0.,2.,phase)*(1.-smoothstep(76.,78.,phase));
          light=mix(light,1.-light,off);
        }
        light*=mix(.09,1.,smoothstep(.06,.17,interior));
        // Anchor occupancy to each pane so it stays put through a zoom.
        if(!office && !chapel && rows<=4.){
          float room=snowHash(cell+seed*117.+face.x*29.);
          light*=step(.25,room)*(.85+.4*(room-.25));
        }
        float bar=rim(d.x,.026,a)*.57+rim(abs(f.y-.63),.028,a)*.35;
        vec3 glass=vec3(.002,.005,.012)+moon*(.018+.12*interior);
        glass+=light*glow*(1.-bar)*(.65+.35*f.y);
        wall+=glow*light*.038*rim(dist,.095,a);
        if(door)wall+=amber*.073*rim(d.x,.23,a)*rim(abs(f.y-.835),.077,a);
        vec3 c=mix(wall,glass,pane);
        if(chapel)c+=moon*.17*rim(.5-d.x,.052,a);
        if(door && cell.y<.5)c+=amber*.07*pool((f-vec2(.5,.18))*3.);
        if(shop){
          float sign=rim(abs(f.y-.894),.061,a);
          c+=mix(vec3(.067,.029,.013),seed<.18?vec3(.75,.085,.025):vec3(.025,.39,.33),
            step(.65,fract(seed*6.)))*sign;
        }
        if((house || (kind==1 && seed<.12)) && cell.y==rows-1.){
          float bulb=fract(q.x*3.5);
          vec3 gel=mix(amber,mod(floor(q.x*3.5),4.)<2.?vec3(.02,.66,.29):vec3(1.,.04,.02),.72);
          c+=gel*1.52*rim(1.-f.y,.071,a)*rim(abs(bulb-.5),.17,a);
        }
        return c;
      }
      vec3 road(vec2 p,float px){
        float x=p.x<0.?p.x+16.25:p.x-26.8;
        float z=p.y>0.?p.y-34.25:p.y+16.25;
        float dx=abs(mod(x+14.,28.)-14.), dz=abs(mod(z+11.,22.)-11.);
        bool avenue=abs(p.y+38.25)<2.41;
        if(avenue)dz=abs(p.y+38.25);
        if(abs(p.y-12.)<2.)dz=abs(p.y-12.);
        bool across=dz<dx || avenue;
        vec2 lane=across?p:p.yx;
        float d=across?dz:dx;
        float ice=snowNoise(lane*vec2(.65,5.));
        float slush=snowNoise(lane*vec2(.35,2.4));
        float tread=rim(abs(d-(avenue?1.13:.64))-.04*ice,.245,px*.55);
        float bank=smoothstep(.85,1.42,d/(avenue?1.92:1.)+.2*ice);
        float tracks=rim(abs(abs(d-(avenue?1.13:.64))-.29),.076,px*.5);
        vec3 c=vec3(.004,.009,.019)*(.64+.54*ice+.51*tread);
        c+=moon*(.118*tracks+.64*bank)*(.24+.87*ice)*(.24+1.1*slush);
        vec3 drifts=1.1*vec3(.31,.41,.61)*(.86+.59*ice-.38*tracks-.26*tread);
        c=mix(.48*c,drifts,blizzard);
        // Reflections extend the curb lights out over the wet lane.
        float along=dx+dz-d;
        c+=lamp*(.036+.08*slush)*pool(vec2(along-1.82,1.58-d));
        if(across)c+=lamp*.049*pool(vec2(dx-14.,1.61-d));
        return c;
      }
      void main(){
        int style=int(surface.x+.5);
        // Distinct parcels sharing the same physical surface.
        int k=style==24?1:style==25?6:style==26||style==27?7:style==28?8:style;
        float seed=surface.y;
        vec2 p=site.xz;
        float px=max(length(dFdx(site)),length(dFdy(site)));
        vec2 offset=min(local.xz,1.-local.xz)*span.xz;
        float edge=min(offset.x,offset.y);
        vec3 c;
        if(k==0)c=road(p,px);
        else if(k==6 || k==7){ // sidewalks and garden snow
          float grain=snowNoise(p*2.7);
          c=(k==6?moon*.245:frost*1.03)*(.74+.31*grain+.17*seed);
          if(k==6){
            c+=frost*.54*rim(edge,.14,px*.5)*(.36+grain);
            c*=1.-.39*smoothstep(.44,1.22,edge);
          }
          c=mix(c,1.1*vec3(.33,.46,.66)*(.76+.46*grain),blizzard);
          // Each instanced sidewalk receives light at the same local
          // offsets used by its lamp posts. No transparent decal pass.
          vec2 middle=(local.xz-.5)*span.xz;
          if(style==25){
            float lit=step(.0,-middle.x*middle.y);
            c+=spill(offset-.57)*lit;
            c+=spill(vec2(middle.x,offset.y-.55));
            c+=amber*.021*pool(vec2(edge-.72,mod(p.x+p.y,6.)-3.));
          }
          if(style==27){
            c+=spill(middle-1.52)+spill(middle+1.52);
            c+=spill(vec2(middle.x-1.12*sign(middle.y),offset.y-.81));
            c+=spill(vec2(offset.x-.81,middle.y+1.12*sign(middle.x)));
            vec2 trunk=abs(middle)-span.xz*.29;
            c*=1.-.52*pool(trunk*1.28)-.22*pool(trunk*vec2(.52,1.3));
            c*=.89+.14*snowNoise(p*.36);
          }
          if(style==26){
            c+=frost*.5+spill(offset-.62);
            c*=1.-.52*rim(edge,.21,px*.52);
            c+=lamp*.042*rim(abs(length(middle)-1.7),.068,px*.65);
          }
        }else if(k==8){
          c=vec3(.011,.019,.042)*(.72+.42*snowNoise(p));
          c+=moon*.15*rim(edge,.55+snowNoise(p),px);
          c+=moon*.09*rim(abs(offset.y-2.6),.057,px);
          c+=moon*.55*rim(edge,.24,px)*snowNoise(p*3.);
          c=mix(c,1.1*vec3(.32,.43,.65)*(.67+.54*snowNoise(p*2.)),blizzard);
          if(style==28){
            vec2 station=(local.xz-.5)*span.xz-vec2(0.,2.5);
            station.x=max(0.,abs(station.x)-4.5);
            float canopy=pool(station*.65);
            // The apron under the awning stays plowed. A darker, neutral
            // base keeps the remaining warm spill visible through the veil.
            c=mix(c,vec3(.055,.058,.068),min(1.,canopy*1.6)*blizzard);
            c+=vec3(.54,.44,.30)*canopy*(1.-.70*blizzard);
          }
        }else if(k==9)c=vec3(.054,.075,.106);
        else if(k==10)c=vec3(.245,.129,.033);
        else if(k==11){ // pine
          float snow=smoothstep(.39,.66,.28*local.y+.45*snowNoise(p*6.)+.44*fract(local.y*5.));
          c=mix(vec3(.003,.012,.021),frost*1.65,snow)*(.79+.35*face.y);
        }else if(k==12)c=vec3(.004,.009,.018);
        else if(k==13)c=lamp*(face.y>.5?.34:4.7)*mix(.5,1.,streetDetail);
        else if(k==14){
          c=face.y>.5?frost*(.62+.31*seed+.49*blizzard):vec3(.011,.016,.034);
          if(face.y>.5 && span.x>2.){
            vec2 point=local.xz*span.xz;
            c*=.81+.21*snowNoise(p*2.);
            c*=1.-.56*rim(abs(point.y-.46),.065,px*.52);
            vec2 vent=abs(point-vec2(.65+seed*(span.x-1.3),span.z*.55));
            c*=1.-.78*rim(max(vent.x-.16,vent.y),.235,px*.49);
            c+=moon*.38*rim(edge,.14,px*.41);
          }
          c*=1.-.52*rim(edge,.086,.055);
          if(span.x<1.38 && span.y<.8)c+=frost*.72*smoothstep(.49,.94,local.y);
        }
        else if(k==15)c=face.y>.5?moon*.71:mix(vec3(.24,.023,.012),amber*.8,step(.66,local.y));
        else if(k==20)c=vec3(1.,.014,.005)*(.24+3.4*smoothstep(.64,.99,cos(clock*2.7+seed*6.28)));
        else if(k==21)c=mix(vec3(.002,.003,.008),moon*.16,local.y*local.y);
        else if(k==22)c=moon*(.21+.53*face.y);
        else if(k==23)c=face.y>.5?moon*.7:vec3(.058,.034,.031);
        else if(k==29){
          float strip=rim(abs(local.y-.72),.16,.065);
          c=vec3(.048,.038,.028)+amber*(.38+1.4*strip)*(1.-.7*blizzard);
        }
        else if(k==16 || k==18){
          float along=k==16?local.x:local.z;
          float across=k==16?local.z:local.x;
          c=mix(vec3(.008,.015,.037),vec3(.081,.096,.137),seed);
          if(face.y>.5){
            c+=frost*(.25+.86*seed+.43*blizzard)*rim(abs(across-.5),.48,.06);
            c*=1.-.71*rim(abs(abs(along-.5)-.235),.072,.035);
          }else{
            c*=.31+.46*local.y;
            c*=1.-.86*rim(abs(along-.5),.29,.04)*step(.56,local.y);
            if(local.y<.34 && abs(abs(along-.5)-.31)<.09)c=vec3(.002);
          }
        }else if(face.y>.03){
          // Original flat roofs and sloped gables receive the same blue light.
          float drift=snowNoise(p*.8)+.31*snowNoise(p*3.8);
          c=frost*(.44+.36*seed+.25*drift);
          vec2 co=(local.xz-.5)*span.xz;
          // Snow scours away from the parapet and along conduits.
          float line=abs(co.x-span.x*(seed-.5)*.62);
          vec2 drain=abs(co-vec2(span.x*.24,-span.z*.33));
          c*=1.-.84*rim(max(drain.x,drain.y),.128,px*.53);
          c*=1.-.39*rim(abs(co.y+span.z*.33),.045,px*.38)*step(co.x,span.x*.24);
          c*=1.-.32*rim(line,.048,px*.36)*step(.0,co.y);
          c*=.77+.23*smoothstep(.19,.62,edge);
          c*=.98-.48*rim(edge,.26,px*.44)+.86*rim(edge,.114,px*.41);
          if(k==4)c*=.52+.58*face.y+.32*face.x;
          if(blizzard>0.){
            float bed=channels(combSpace(p));
            c=mix(c,vec3(.146,.246,.487)*(.13+2.2*bed),blizzard);
          }
        }else{
          vec2 uv=vec2(abs(face.x)>.5?local.z:local.x,local.y);
          vec2 size=vec2(abs(face.x)>.5?span.z:span.x,span.y);
          c=facade(k,size,uv,seed,px);
          if(style==24 && face.z>.5){
            float bay=abs(fract(site.x*1.08)-.5);
            float glass=rim(bay,.442,px*.42)*rim(abs(site.y-1.18),.69,px*.52);
            vec3 inside=amber*windowGain()*(1.07+.58*fract(site.x*.28));
            inside*=1.-.46*rim(abs(site.y-1.4),.065,px*.38);
            c=mix(c,inside,glass);
          }
        }
        // Lift snow on roof planes through the lobby display transform.
        // Keep parapet walls, cars, ground snow and lamp heads unchanged.
        if(face.y>.03 && ((k>=1 && k<=5) || k==14 || k==15 || k==23)){
          c*=vec3(1.25,1.19,1.13);
        }
        c*=1.-.12*(nightLevel-2.);
        c+=storm*vec3(.006,.012,.021);
        c=mix(c,c*.71+vec3(.001,.003,.009),smoothstep(.24,1.06,elevation));
        // Blend the city into the wet street and the dark annex on the
        // way past the cinema. Leave the far view's street grid intact.
        if(face.y>.03 && (k<=9 || k==14)){
          vec2 gap=max(abs(p-vec2(5.5,6.2))-vec2(17.5,15.8),0.);
          float nearSet=1.-smoothstep(0.,12.,length(gap));
          c*=1.-.68*nearSet*smoothstep(.17,.48,zoom)*(1.-blizzard);
        }
        // The only new surfaces visible at wide are the distant skyline
        // and the upper corners. Bring them out of night as the rig backs off.
        c*=mix(.025,1.,reveal);
        gl_FragColor=vec4(c,1.);
      }`
  });
}

// One batch. Each part's local X axis is the direction of travel. All parts
// of a vehicle share a timetable, including its reflections on the road.
function streetLife(boxes,surface) {
  const solids=[], soft=[];
  function place(x,z,dx,dz,travel){
    return (along,y,side,w,h,d,color,part=0)=>{
      const matrix=new T.Matrix4().set(
        dx*w,0,-dz*d,x+dx*along-dz*side,
        0,h,0,y,
        dz*w,0,dx*d,z+dz*along+dx*side,
        0,0,0,1);
      (part>=8?soft:solids).push([matrix,[...color,part],travel]);
    };
  }
  const dark=[.003,.006,.014], snow=[.16,.22,.35], amber=[1,.43,.075];
  const paints=[[.17,.026,.02],[.025,.063,.135],[.28,.14,.035],[.015,.026,.056],
    [.15,.18,.24],[.021,.096,.091],[.057,.069,.086]];
  const junction=-16.25, avenue=-38.25;
  function vehicle(x,z,dx,dz,start,stop,speed,type,index){
    const add=place(x,z,dx,dz,[stop?2:1,start,speed,0]);
    const bus=type==='bus', plow=type==='plow', truck=type==='truck';
    const end=bus?2.16:truck?1.66:plow?1.37:1.02;
    const paint=bus?[.048,.15,.25]:plow?[.59,.105,.009]:paints[index%paints.length];
    add(0,.41,0,end*2,.4,.89,paint);
    for(const s of [-1,1]){
      add(s*(end-.41),.24,0,.33,.32,.94,dark);
      add(end,.48,s*.29,.16,.17,.22,[3.2,2.52,1.52]);
      add(-end,.5,s*.3,.16,.18,.21,[2.1,.028,.004]);
    }
    if(bus){
      add(0,.88,0,4.27,.55,.88,[.61,.32,.105],1);
      add(0,1.21,0,4.31,.14,.92,snow);
      add(-.37,1.34,0,1.08,.14,.56,paint);
      add(2.15,1.1,0,.08,.15,.68,amber);
    }else{
      const cab=truck||plow?end-.77:-.09;
      add(cab,.76,0,1.13,.37,.79,dark,2);
      add(cab,.95,0,.88,.08,.75,paint);
      if(truck){
        add(-.65,.96,0,2,.98,1.01,[.095,.13,.21]);
        add(-.65,1.47,0,2.01,.07,1.03,snow);
      }else if(plow){
        add(-.73,.79,0,1.21,.52,.9,[.16,.05,.01]);
        add(cab,1.1,0,.27,.25,.49,amber,3);
        for(let i=-1;i<=1;i++)add(end+.24+i*.1,.28,i*.39,.18,.38,.43,paint);
      }
    }
    add(end+1.24,.099,0,2.6,.01,1.56,[1,.79,.51],8);
    add(-end-.67,.099,0,1.49,.01,1.18,[.83,.012,.003],9);
  }
  // 24 seconds per signal cycle. A queued car at the line, followed by
  // through traffic on green. Six cycles put the wrap beyond the far shot.
  const fleet=['bus','truck','plow'];
  for(let i=0;i<6;i++)for(const dir of [-1,1]){
    const t=i*24, n=i*11+dir+1, lag=dir<0?.45:0;
    for(const offset of [0,5.8,10.2]){
      const special=offset===5.8?fleet[(i+(dir<0?1:0))%3]:null;
      const delay=special && dir<0?1.83:lag;
      vehicle(junction,avenue+.9*dir,dir,0,t+offset+delay,!offset,4.2,special,n+Math.floor(offset));
    }
    for(const offset of [14,19.5])
      vehicle(junction-.6*dir,avenue,0,dir,t+offset+lag,offset===14,4.2,null,n+Math.floor(offset));
    // Cross the north/south route in the gaps between its platoons.
    for(const [z,offset] of [[-16.25,8.4],[-16.25,16.8],[34.25,5.5],[34.25,14.3]]){
      const delay=dir<0 && offset<10?1.42:lag;
      if(offset>10 && (i+dir)%3===0)continue;
      vehicle(junction,z+.61*dir,dir,0,t+offset+delay,false,3.45,null,n+Math.floor(offset));
    }
  }
  for(const s of [-1,1]){
    const corner=place(junction+s*1.65,avenue+s*2.88,1,0,[0,0,0,0]);
    corner(0,1.29,0,.12,2.37,.12,dark);
    corner(0,2.43,0,.51,.75,.51,dark);
    corner(0,2.47,-s*.27,.33,.42,.13,amber,4);
    corner(-s*.27,2.47,0,.13,.42,.33,amber,5);
    for(let i=-5;i<=5;i++)corner(s*1.96,.084,i*.397,.66,.01,.19,snow);
  }
  function walker(x,z,i){
    const add=place(x,z,1,0,[3,i*2.38,.19+.013*(i%5),3.37]);
    const coat=paints[i%paints.length];
    for(const s of [-1,1])add(0,.34,.075*s,.125,.33,.115,dark,s<0?6:7);
    add(0,.65,0,.32,.46,.36,coat.map(c=>c*1.8));
    add(0,.97,0,.226,.255,.24,[.23,.12,.064]);
    add(0,1.1,0,.28,.11,.26,i%2?snow:dark);
  }
  let people=0,stacks=0;
  for(const [x,z,r,b,h,,,,kind] of boxes){
    if(kind===13){
      const glow=place((x+r)/2+.12,(z+b)/2+.12,Math.SQRT1_2,-Math.SQRT1_2,[0,0,0,0]);
      glow(0,h-.08,0,1.94,2.24,.01,[1,.51,.19],11);
    }
    if(kind===25 && Math.abs(x)<105 && Math.abs(b)<87){
      const offset=people%3===0?6:r-x-6;
      walker(x+offset,b-.6,++people);
      if(people%4===0)walker(x+offset,b-.23,++people);
    }
    if(kind===23 && ++stacks%3===0){
      for(let i=0;i<3;i++){
        const add=place((x+r)/2,(z+b)/2,Math.SQRT1_2,-Math.SQRT1_2,[4,stacks+i*1.9,0,0]);
        add(0,h,0,1.8,2.24,.01,[.29,.35,.46],10);
      }
    }
  }
  walker(18.5,89.05,++people);
  walker(19,89.52,++people);

  const parts=solids.concat(soft);
  const geometry=new T.BoxGeometry();
  const material=new T.ShaderMaterial({
    uniforms:surface.uniforms,transparent:true,
    vertexShader:`
      attribute vec4 paint,travel;
      uniform float clock,streetDetail;
      varying vec4 tint;
      varying vec3 uvw,side;
      varying float age,opacity;
      // Integral of a linear speed ramp, with 1.6 s to brake or pull away.
      float ramp(float t){
        float a=clamp(t,0.,1.6);
        return a*a/3.2+max(0.,t-1.6);
      }
      void main(){
        tint=paint;
        side=normal;
        uvw=position+.5;
        age=0.;
        opacity=paint.a==11.?mix(.5,1.,streetDetail):1.;
        vec3 v=position;
        if(paint.a==2. && v.y>0.)v.xz*=.79;
        vec4 p=instanceMatrix*vec4(v,1.);
        float t=clock-travel.y;
        if(travel.x==1. || travel.x==2.){
          opacity=streetDetail;
          t=mod(t+72.,144.)-72.;
          float d=travel.x==1.?travel.z*t:travel.z*(ramp(t)-ramp(-5.-t))-3.8;
          p.xyz+=normalize(instanceMatrix[0].xyz)*d;
          if(paint.a==3.)tint.rgb*=1.1+3.1*pow(max(0.,cos(t*6.)),4.);
        }else if(travel.x==3.){
          float stride=sin(t*8.);
          p.x+=sin(t*travel.z)*travel.w;
          p.y+=.036*abs(stride);
          if(paint.a==6. || paint.a==7.)p.x+=stride*(paint.a==6.?.16:-.16)*(1.-uvw.y);
        }else if(travel.x==4.){
          age=fract(t/5.7);
          p.xyz+=vec3(-1.9*age+.24*sin(t*1.3),3.2*age,.46*age);
          p.xyz=mix(instanceMatrix[3].xyz,p.xyz,.36+.86*age);
        }else if(paint.a==4. || paint.a==5.){
          bool crossStreet=paint.a==5.;
          float phase=mod(clock+(crossStreet?10.:0.),24.)-(crossStreet?8.:12.);
          tint.rgb=phase<0.?vec3(.008,2.2,.72):phase<1.?vec3(3.,1.3,.02):vec3(3.,.018,.003);
          p.y+=phase<0.?-.15:phase<1.?0.:.15;
        }
        gl_Position=projectionMatrix*modelViewMatrix*p;
      }`,
    fragmentShader:`
      uniform float reveal,blizzard;
      varying vec4 tint;
      varying vec3 uvw,side;
      varying float age,opacity;
      void main(){
        int part=int(tint.a+.5);
        vec3 c=tint.rgb;
        float alpha=1.;
        if(part==10 || part==11){
          if(side.z<.5)discard;
          vec2 uv=uvw.xy*2.-1.;
          float r=dot(uv,uv);
          alpha=part==10?.26*(1.-smoothstep(.05,1.,r))*(1.-age):.51*exp2(-7.*r);
        }else if(part>=8){
          if(side.y<.5)discard;
          float d=part==8?uvw.x:1.-uvw.x;
          float across=abs(uvw.z-.5)*2.;
          float cone=1.-smoothstep(.18,.67+d*.38,across);
          alpha=(part==8?.59:.41)*cone*(1.-d)*(1.-d)*(1.-blizzard*.54);
        }else if(part==1){
          if(abs(side.x)>.5 || fract(uvw.x*9.)<.19)c*=.067;
        }else if(part==0 || part==6 || part==7){
          c*=side.y>.5?1.:.56;
        }
        alpha*=opacity;
        if(alpha<.005)discard;
        gl_FragColor=vec4(c*mix(.025,1.,reveal),alpha);
      }`
  });
  const mesh=new T.InstancedMesh(geometry,material,parts.length);
  const paint=[],travel=[];
  parts.forEach(([matrix,color,motion],i)=>{
    mesh.setMatrixAt(i,matrix);
    paint.push(...color);
    travel.push(...motion);
  });
  geometry.setAttribute('paint',new T.InstancedBufferAttribute(new Float32Array(paint),4));
  geometry.setAttribute('travel',new T.InstancedBufferAttribute(new Float32Array(travel),4));
  mesh.frustumCulled=false;
  mesh.name='Street life';
  return mesh;
}

function district(lights) {
  const boxes = [], roofs = [], trees = [], branches = [];
  const road = 0x292f40, curb = 0x596378, lot = 0x926f58, stripe = 0xc3a17b;
  const shops = [0x718493, 0x8293a1, 0x647988];
  const mids = [0x50659a, 0x5e73a6, 0x536e98];
  const towers = [0x917aad,0xa18db8,0x8069a1];
  // Corners rather than centers keep all adjoining curbs on the same line.
  function box(x,z,r,b,top,color,base = 0) {
    boxes.push([x,z,r,b,top,color,base]);
  }
  function parking(x,z,r,b) {
    box(x,z,r,b,.15,lot,.1);
    for (let a = x+.55; a < r-.4; a += 1.15) {
      box(a,z+.18,a+.075,z+1.9,.18,stripe,.15);
      box(a,b-1.9,a+.075,b-.18,.18,stripe,.15);
    }
  }
  function park(x,z,r,b) {
    box(x,z,r,b,.18,0x39907c,.1);
    const u = (x+r)/2, v = (z+b)/2;
    box(u-.55,z,u+.55,b,.2,0xa9b8a8,.18);
    box(x,v-.5,r,v+.5,.21,0xa9b8a8,.18);
    box(u-1.85,v-1.85,u+1.85,v+1.85,.24,0xbecab8,.21);
  }
  // Quiet bus-stop street. Continue the wet wheel tracks for a few units,
  // narrowing the GLB opening to the usual 2.5-unit side street at each end.
  box(-260,-260,260,260,-.05,road,-.3);
  const asphalt = .0133195864; // Walk_doors-3-asphalt, p63
  for (const [left,right] of [[-260,-12],[23,260]]) {
    box(left,-260,right,10.6,.055,road);
    box(left,13.5,right,260,.055,road);
    box(left,10.6,right,13.5,asphalt,road,-.05);
    for (let k=0;k<7;k++) {
      const a = left===23 ? left+k*.65 : right-(k+1)*.65;
      const wet = new T.Color(0x171a20).lerp(new T.Color(road),k/7);
      box(a,10.6,a+.65,13.5,asphalt+.003,wet.getHex(),asphalt);
      for (const z of [10.85,11.64,12.43,13.2]) {
        const w = .14*(1-k/7);
        box(a,z-w,a+.65,z+w,asphalt+.008,wet.clone().lerp(new T.Color(0x625e61),.65*(1-k/7)).getHex(),asphalt);
      }
    }
  }
  // Two blocks back, a wider avenue separates the tower lots from the shops.
  box(-260,-40.65,260,-35.85,.068,0x343b4f,.055);
  for (let x=-250;x<250;x+=3.1)
    box(x,-38.34,x+1.65,-38.16,.086,0xe6b870,.068);
  box(-12,-260,23,-1,.055,road);
  box(-12,16.35,23,260,.055,road);

  // Cinema parcel, retained neighbors, low cross-street infill and rear service lane.
  box(-15,-15,25,-1,.12,curb,.06);
  box(-15,-1,-12,10.6,.12,curb,.06);
  box(23,-1,25,10.6,.12,curb,.06);
  box(-4,-9.6,15,-.4,3.253,0x44576b);
  box(-8,-.95,-7.59,6.05,2.85,shops[2]);
  for (const [a,c,h] of [[-4,2,2.2],[2.25,9,3.05],[9.2,15,2.5]]) {
    box(a,-14,c,-10.3,h,shops[2]);
    box(a+.55,-13.6,c-1.5,-11.7,h+.46,shops[0],h);
  }
  box(-14,-14,-8,-6.8,3.15,shops[0]);
  box(-14,-6.55,-8,-1.2,2.3,shops[2]);
  box(-14,-.95,-8,5.9,2.85,shops[0]);
  box(-14,6.1,-9,9.12,1.8,shops[1]);
  box(-7.7,-14,-4.8,-2,2.4,shops[2]);
  parking(15.8,-13.8,23.9,-2);
  // The live annex already has winter roofs. Avoid overlapping its snow.
  box(-15,16.35,25,33,.12,curb,.06);
  box(-15,13.5,-12,16.35,.12,curb,.06);
  box(23,13.5,25,16.35,.12,curb,.06);
  parking(-14,16.6,-2.5,23);
  box(14.55,16.6,19,21.5,1.7,shops[0]);
  box(19.2,16.6,24,21.5,2.2,shops[1]);
  park(3.6,22.4,17.4,32.4);
  box(-14,24,-6,32,3.2,mids[0]);
  box(-5.8,24,3,32,2.1,shops[0]);
  box(18,23,24,32,3.4,mids[1]);

  function downtown(x,z,r,b,random,plaza) {
    // The projected climb to the upper right is primarily along -Z.
    const rise = Math.min(1,(-z-35)/95);
    const count = plaza || r-x>30 || random()<.7 ? 2 : 1;
    const split = x+(r-x)*(.45+.1*random());
    for (let k=0;k<count;k++) {
      const a=k===0?x:split+.6, c=k===count-1?r:split-.6;
      if (plaza && k===0) {
        box(a,z,c,b,.19,0xb6b6bd,.12);
        box(a+1,z+1,c-1,z+3,.28,0x648f82,.19);
        box(a+1,z+4,a+3,b-1,.28,0x648f82,.19);
        box(a+4,z+5,c-1,b-4,.3,0x85a4ba,.19);
        continue;
      }
      const base=2.2+random()*1.7, h=6.8+rise*17+random()*4;
      const tint=towers[Math.floor(random()*towers.length)];
      const width=Math.min(c-a-1.6,6+random()*4.6), depth=6+random()*5;
      const u=a+.8+random()*(c-a-width-1.6), v=z+1+random()*(b-z-depth-2);
      box(a,z,c,b,base,0x655e87);
      const style=random();
      if (style<.35) {
        const shoulder=base+(h-base)*.6;
        box(u,v,u+width,v+depth,shoulder,tint,base);
        box(u+.35,v+.45,u+width*.73,v+depth-.8,h+1.4,tint,shoulder);
      } else {
        box(u,v,u+width,v+depth,h,tint,base);
        if (style<.68) box(u+.8,v+.8,u+width-.8,v+depth-.8,h+1.55,tint,h);
      }
    }
  }

  // A single neighborhood below and left of the cinema. The two axes
  // follow the screen diagonals of the street grid. Vary the edge by a lot.
  const uses = new Map();
  function use(i,j,side,depth,random) {
    // Anchor the one-off sites at crossings. The apartments span two
    // parcels, bridging a local lane well clear of both through streets.
    if (i===1 && j===1) return 'school';
    if (i===1 && j===2) return 'garden';
    if (i===1 && j===3) return 'merged';
    if (i===0 && j===4) return 'church';
    if (i===2 && j===1) return 'gas';
    if (i===3 && j===0) return 'grocery';

    const radius=Math.hypot((side+88)/95,(depth-140)/83);
    const residential=radius<.84+random()*.34;
    // Earlier neighbors include both diagonals across intersections.
    const near=[uses.get(i+','+(j-1))];
    for (let k=j-1;k<=j+1;k++) near.push(uses.get((i-1)+','+k));
    if (!residential) return !near.includes('park') && random()<.09 ? 'park' : 'city';
    const choices=[['house',40],['row',15],['mixed',12],['walkup',10],['park',8]]
      .filter(([kind]) => kind==='house' ||
        (!near.includes(kind) && (kind!=='walkup' || Math.abs(side)>55)));
    let roll=random()*choices.reduce((sum,c) => sum+c[1],0);
    return choices.find(([,weight]) => (roll-=weight)<0)[0];
  }

  function homes(x,z,r,b,random,kind) {
    const mid=(b+z)/2, u=(x+r)/2;
    const pick=colors => colors[Math.floor(random()*colors.length)];
    const lawn=pick([0x648568,0x829365,0x53796a,0x729174,0x577d71]);
    const canopy=pick([0x377462,0x336353,0x458366]);
    function plant(a,f) {
      const radius=.56+random()*.42;
      const scale=kind==='church'?1.48:1;
      trees.push([a-radius*scale,f-radius*scale,a+radius*scale,f+radius*scale,
        (2.1+random()*1.7)*scale,canopy,.16]);
    }
    if (kind==='park') {
      park(x,z,r,b);
      for (let a=x+1;a<r-1;a+=3) {
        if (Math.abs(a-u)<2) continue;
        plant(a,z+1.4);
        if (random()<.7) plant(a,b-1.4);
      }
      return;
    }
    if (kind==='grocery') {
      box(x,z,r-4,mid,2.65,0xa37e51);
      box(x+1,z+1,r-5,z+3,3.15,shops[2],2.65);
      box(x,mid,r-4,mid+1,2.3,0xb4c5bc,2);
      parking(x,mid+1.5,r,b);
      return;
    }
    if (kind==='gas') {
      box(x,z,r,b,.15,0x868993,.12);
      box(x+1,z+1,u+2,z+5,2.2,shops[2]);
      for (const a of [u-5,u,u+5]) {
        box(a-.5,mid+1,a+.5,mid+4,.85,shops[2]);
        box(a-.24,mid+2,a+.24,mid+3,2.9,0xc79552,.85);
      }
      box(u-7,mid-.5,u+7,mid+5.5,3.35,0xe5bb76,2.9);
      return;
    }
    if (kind==='garden') {
      box(x,z,r,b,.14,lawn,.12);
      box(x+1,z+1,r-1,z+6,3.6,0x8497b2);
      box(x+1,z+6,x+6,b-4,3.6,0x8497b2);
      box(r-6,z+6,r-1,b-8,3.1,0x95acbe);
      parking(x+7,z+8,r-7,mid-1);
      parking(x+7,mid+2,r-7,b-6);
      box(u-1,z+9,u+1,b,.17,lot,.15);
      for (let a=x+1;a<r;a+=2.6) if (Math.abs(a-u)>2) plant(a,b-2);
      for (let a=x+7;a<r-6;a+=2.5) if (Math.abs(a-u)>2) plant(a,mid+.5);
      return;
    }
    box(x,z,r,b,.16,lawn,.12);
    if (kind==='school') {
      box(x+1,z+1,r-2,z+5,2.6,0xc39265);
      box(x+1,z+5,x+6,b-1,2.6,0xc39265);
      box(x+6,z+5,x+10,mid+2,3.1,0xe0b57e);
      box(x+11,z+6.5,r-1,b-1,.19,0xc1bd90,.16);
      for (let a=x+7;a<x+11;a+=2.5) plant(a,b-1.25);
      return;
    }
    if (kind==='church') {
      box(u-10,mid-3,u+6,mid+3,3,0xe1c7a4);
      roofs.push([u-10.2,mid-3.2,u+6,mid+3.2,5.25,0x605674,3,true]);
      box(u+6,mid-1.35,u+8.7,mid+1.35,6.1,0xead6b8);
      box(u+6.5,mid-.84,u+8.2,mid+.84,8.2,0x85789a,6.1);
      box(u+8.7,mid-1,r,mid+1,.18,0xc2b8a6,.16);
      for (let a=x+2;a<r-1;a+=3.5) { plant(a,z+1.3); plant(a,b-1.4); }
      return;
    }

    const row=kind==='row', walkup=kind==='walkup';
    const store=kind==='mixed' || random()<.25;
    const corner=Math.floor(random()*64)%4;
    const density=.26+.68*random(), setback=.7+random()*1.15;
    const walls=[0xc9a789,0xb78a78,0xc3a198,0xae9081], tiles=[0xa66458,0x8c5a58,0xbd7962,0x76575b];
    for (const front of [false,true]) {
      let left=x, right=r;
      if (store && front===(corner>=2)) {
        const width=5.5+random()*2;
        if (corner%2) right-=width;
        else left+=width;
        const a=corner%2 ? right : x;
        box(a,front?b-6:z,a+width,front?b:z+6,1.7+random()*1.1,pick(shops));
      }
      const pitch=walkup ? 10 : row ? 3.2 : 5.2+random()*2.2;
      const count=Math.max(1,Math.round((right-left)/pitch)), step=(right-left)/count;
      for (let k=0;k<count;k++) {
        const ranch=!row && !walkup && random()<.42;
        const yard=row ? .05 : walkup ? .65 : step*(ranch ? .09 : .18);
        const a=left+step*k+yard, c=left+step*(k+1)-yard;
        const inset=setback+(row?0:random()*.75);
        const depth=walkup ? 5 : row ? 4.7 : ranch ? 2.85 : 3.65;
        const f=front ? b-inset-depth : z+inset, l=f+depth;
        const h=walkup ? 3.85 : row ? 2.25 : ranch ? 1.17 : 1.55+random()*.65;
        box(a,f,c,l,h,walkup?0x607b96:pick(walls),.16);
        if (walkup) box(a+.75,f+.8,c-1,l-.9,h+.35,0x8097ad,h);
        else roofs.push([a-.04,f-.1,c+.04,l+.1,h+(ranch ? .68 : .96),pick(tiles),h,
          ranch || k===0 || k===count-1]);
        if (!row && !walkup) {
          const duplex=!ranch && step>5.6;
          for (const t of duplex?[.27,.73]:[.5]) {
            const door=a+(c-a)*t;
            box(door-.22,front?l:z,door+.22,front?b:f,.18,0xc6bda8,.16);
          }
          if (duplex) box((a+c)/2-.08,f-.08,(a+c)/2+.08,l+.08,h,0x88604e,.16);
          if (random()<.44) {
            const v=front ? mid+.25 : mid-2.25;
            box(a,v,a+2,v+2,1.05,0x9a8b81,.16);
          }
        }
        if (random()<density) plant(c-.32,mid+(front?1:-1)*(walkup ? .55 : 1));
      }
    }
  }

  // Shorter cross streets and longer shopping frontages. Seed each block
  // separately so changes to the outskirts don't reshuffle the center.
  function block(i,j,left,back,right,front) {
    let seed = Math.imul(i+31,73856093) ^ Math.imul(j+37,19349663);
    function random() {
      seed = (Math.imul(seed,1664525)+1013904223) >>> 0;
      return seed/4294967296;
    }
    const distance=(left+right+back+front)/2;
    const side=(left+right-back-front)/2;
    if (distance>57) seed^=Math.imul(362,0x9e3779b9); // Foreground layout seed
    const kind=distance>57 ? use(i,j,side,distance,random) : 'city';
    if (kind==='merged') return;
    if (kind!=='city') {
      uses.set(i+','+j,kind);
      if (kind==='garden') front+=22;
      left+=.48; right-=.48; back+=.48; front-=.48;
    }
    box(left,back,right,front,.12,curb,.06);
    const x = left+1, r = right-1, z = back+1, b = front-1;
    if (j<=-2 && (x+r-z-b)/2>47 && distance<5)
      return downtown(x,z,r,b,random,i===1 && j===-2);
    const low = (Math.abs(i)<=1 && Math.abs(j)<=1) || (distance>57 && Math.abs(side)<54);
    if (kind!=='city') return homes(x,z,r,b,random,kind);
    const lane = z+(b-z)*(.42+.15*random());
    for (const [start,end] of [[z,lane-.55],[lane+.55,b]]) {
      const count = Math.max(2,Math.round((r-x)/(5.3+random()*3.5)));
      let a = x;
      for (let k = 0; k < count; k++) {
        const c = k === count-1 ? r : x+(r-x)*(k+1)/count+random()*1.7-.85;
        const d = c-a, depth = end-start;
        const frontage = j === 1 && start === z;
        const mid = !frontage && !low && random() < .54;
        const colors = mid ? mids : shops;
        const color = colors[Math.floor(random()*colors.length)];
        const h = frontage ? 1.15+random()*.85 : mid ? 3.8+random()*3.6 : 1.45+random()*1.85;
        if (random() < .105 && depth > 5.3) {
          parking(a,start,c,end);
        } else {
          const inset = random()*depth*.32;
          const f = frontage ? start+1.6 : start === z ? start : start+inset;
          const l = start === z ? end-inset : end;
          box(a,f,c,l,h,color);
          if (random() < .48) box(a+d*.14,f+.5,c-d*.32,l-.85,h+.55,color,h);
        }
        a = c+.18;
      }
    }
  }
  for (let i = -9; i <= 9; i++) {
    const x = i < 0 ? -15+28*i : i === 0 ? -15 : 28.6+28*(i-1);
    const r = i === 0 ? 25 : x+25.5;
    for (let j = -11; j <= 11; j++) {
      if (i === 0 && (j === 0 || j === 1)) continue;
      let z = j <= 0 ? -15+22*j : j === 1 ? 13.5 : 35.5+22*(j-2);
      let b = j === 0 ? 10.8 : z+19.5;
      if (j===1) z=13.3;
      if (j===-2) b=-40.65;
      if (j===-1) z=-35.85;
      // Conservative diamond around the four corners at the .08 slider stop.
      if (x-b > 225 || r-z < -225 || x+z > 293 || r+b < -240) continue;
      if (i === 0 && j === 2) {
        box(x,z,r,b,.12,curb,.06);
        for (let k = x+1; k < r-1; k += 7.6) {
          box(k,z+1,k+7.25,z+7,2.15,shops[1]);
          box(k,z+9,k+7.25,b-1,4.2,mids[0]);
        }
      } else block(i,j,x,z,r,b);
    }
  }

  // Keep the approved swatches as the building/land-use key. Dress the
  // parcels only after layout so this pass never advances a layout seed.
  let state=109;
  const sample=() => ((state=(Math.imul(state,1664525)+1013904223)>>>0)/4294967296);
  const houses=[0xc9a789,0xb78a78,0xc3a198,0xae9081];
  function finish([x,z,r,b,h,color,base]) {
    if (color===0xa37e51) return 24; // supermarket glass frontage
    if (color===0xc1bd90) return 26; // rink
    if (color===0x39907c) return 27; // park
    if (color===0x868993) return 28; // filling station
    if (color===0xc79552) return 29; // pump lights
    if (color===curb) return 6;
    if (color===stripe) return 9;
    if (color===0xe6b870) return 10;
    if (h<.1) return 0;
    if (color===lot) return 8;
    if (h<.4) return color===0xa9b8a8 || color===0xc6bda8 ? 6 : 7;
    if (color===0xe5bb76 || color===0xb4c5bc) return 15;
    if (color===0x85789a) return 22;
    if (h-base<.8 || r-x<.65 || b-z<.65 || color===0x44576b || color===0x9a8b81) return 14;
    if (towers.includes(color)) return 3;
    if (houses.includes(color)) return 4;
    if (color===0xe1c7a4 || color===0xead6b8) return 5;
    return shops.includes(color) || color===0x655e87 ? 1 : 2;
  }
  function detail(x,z,w,d,y,h,k) {
    boxes.push([x-w/2,z-d/2,x+w/2,z+d/2,y+h,0,y,false,k]);
  }
  const arms=[];
  function post(x,z,arm=0) {
    detail(x,z,.11,.11,.12,2.34,12);
    if(arm)arms.push([x-.06,Math.min(z,z+arm),x+.06,Math.max(z,z+arm),2.46,0,2.36,false,12]);
    detail(x,z+arm,.33,.41,2.18,.25,13);
    detail(x,z+arm,.41,.5,2.43,.1,14);
  }
  for(const entry of boxes.slice()) {
    const [x,z,r,b,h,color,base]=entry;
    const k=finish(entry), w=r-x, d=b-z;
    entry[8]=k;
    if(((k<=3 && k>0) || k===24 || (k===14 && base>1.3)) && w>3 && d>3) {
      // Compact roof stacks, a vent box and an occasional exhaust riser.
      const count=1+Math.floor(sample()*3);
      for(let j=0;j<count;j++){
        const a=x+.7+sample()*(w-1.4), f=z+.8+sample()*(d-1.6);
        const side=j===0?.78+sample()*.52:.22+sample()*.35;
        detail(a,f,side,side*.87,h,.18+sample()*.39,14);
      }
    }
    if(color===curb && w>14 && d>10 && (x<-15 || x>25 || z>33 || z<-15)){
      entry[8]=25;
      post(x+.57,b-.57,.94);
      post(r-.57,z+.57,-.94);
      post(x+w*.5,z+.55,-.94);
      post(x+w*.5,b-.55,.94);
      if(sample()<.56)branches.push([x+w*.36-1.8,b-2.44,x+w*.36+1.8,b+1.16,3.8+sample(),0,.12,false,21]);
    }
    if(k===26){
      for(const a of [x+.62,r-.62])for(const f of [z+.62,b-.62])post(a,f);
    }
    if(k===27){
      for(const s of [-1,1]){
        post((x+r)/2+s*1.52,(z+b)/2+s*1.52);
        post((x+r)/2+s*1.12,(z+b)/2+s*(d*.5-.81));
        post((x+r)/2+s*(w*.5-.81),(z+b)/2-s*1.12);
        for(const t of [-1,1]){
          const a=(x+r)/2+s*w*.29, f=(z+b)/2+t*d*.29;
          const width=w>14?3.15:2.06;
          branches.push([a-width,f-width,a+width,f+width,4.87+sample()*1.3,0,.18,false,21]);
        }
      }
    }
    if(k===4 && w>2.42){
      detail(x+w*.5,b+.14,1.23,.57,h*.57,.135,14);
      detail(r-.69,z+.95,.39,.45,h,.95,23);
    }
    if(k===3 && h>10)detail(x+.26,b-.24,.18,.18,h,.26,20);
    if(color===lot && w>4 && d>4){
      for(let a=x+1.12;a<r-.7;a+=1.15)
        if(sample()<.22) detail(a,sample()<.5?z+1.21:b-1.21,.812,1.78,h,.48,18);
    }
  }
  // Park in the two snow banks, keeping clear of the junctions.
  const parked=[-99,-86,-84,-65,-59,-36,-34,-27,-7,7,9,17,38,47,63,76];
  for(const [i,x] of parked.entries()){
    detail(x,-38.25+(i%3?-1.92:1.92),1.7+.25*sample(),.77,.07,.59,16);
  }
  // Preserve the approved seeds for the original parcels and tree batches.
  const originalCount=boxes.length;
  boxes.push(...arms);

  const city = new T.Group(), material = blueHour(lights);
  const matrix = new T.Matrix4();
  for (const [name,g,instances] of [['Blocks',new T.BoxGeometry(),boxes],['Gables',gable(),roofs],['Firs',fir(),trees],['Bare trees',bareTree(),branches]]) {
    const mesh = new T.InstancedMesh(g,material,instances.length);
    const styles=new Float32Array(instances.length*2);
    instances.forEach(([x,z,r,b,top,color,base,turned,kind],i) => {
      // Rotate the ridge a quarter turn while keeping the same footprint.
      if (turned) matrix.set(0,0,r-x,0, 0,top-base,0,0, z-b,0,0,0, 0,0,0,1);
      else matrix.makeScale(r-x,top-base,b-z);
      mesh.setMatrixAt(i,matrix.setPosition((x+r)/2,(top+base)/2,(z+b)/2));
      styles[i*2]=kind??(instances===trees?11:4);
      styles[i*2+1]=(instances===boxes && i>=originalCount) ? .5 : sample();
    });
    g.setAttribute('finish',new T.InstancedBufferAttribute(styles,2));
    mesh.name = name;
    city.add(mesh);
  }
  city.add(streetLife(boxes,material));
  city.name = 'City blocks';
  return city;
}

// The lobby's physical snow is local to the set. Extend it in the same
// depth-tested pass, sharing its integrated clocks, gain and preset fades.
function extendSnow(layer,city,live){
  const count=36000;
  const g=new T.InstancedBufferGeometry().copy(new T.PlaneGeometry(1,1));
  // Two banks of blowing snow share the flake draw in Blizzard. One is
  // low enough that buildings occlude it, the other catches the roofs.
  g.instanceCount=count+2;
  const gain={value:1}, flow={value:new T.Vector2()};
  const mat=new T.ShaderMaterial({
    uniforms:{...live,gain,flow},transparent:true,depthWrite:false,
    vertexShader:`
      uniform vec4 weights;
      uniform float gain,blizzard,gust,pixels;
      uniform vec2 flow;
      varying vec2 st;
      varying float strength;
      void main(){
        if(gl_InstanceID<2){
          if(blizzard<=0.){gl_Position=vec4(2.,2.,2.,1.);return;}
          const float h=.34;
          st=vec2(uv.x,-uv.y)*240.+vec2(-3.,4.);
          vec2 xz=st+1.224745*h;
          gl_Position=projectionMatrix*viewMatrix*vec4(xz.x,h,xz.y,1.);
          // Keep the high bank parallel to the lens, like the flakes.
          // A level plane above the tallest tower crosses the near clip
          // as the orthographic rig approaches the cinema.
          if(gl_InstanceID==1)gl_Position.z=-.98;
          strength=gl_InstanceID==0?-.36:-.09;
          return;
        }
        float id=float(gl_InstanceID-2);
        vec3 seed=fract(vec3(.1031,.1030,.0973)*id);
        seed+=dot(seed,seed.yzx+33.33);
        seed=fract((seed.xxy+seed.yzz)*seed.zyx);
        float speed=.67+seed.z*.69;
        float storm=weights.w;
        float drift=fract(id*.358452);
        // Keep the precipitation out of the auditorium and fade it into
        // the edges of the original snow volume on the isometric sightline.
        vec2 halfView=1./vec2(projectionMatrix[0][0],projectionMatrix[1][1]);
        vec2 travel=flow*vec2(.74+1.04*drift,-speed);
        vec2 pos=(fract(seed.xy+travel)-.5)*2.*halfView;
        vec2 q=vec2(pos.x*.7071-pos.y*1.4142,-pos.x*.7071-pos.y*1.4142)+vec2(3.66,2.66);
        float away=smoothstep(11.,20.,max(abs(q.x-3.),abs(q.y-2.)));
        float size=fract(id*.296335);
        float amount=step(fract(id*.125979),.32+.41*storm+.27*blizzard);
        strength=gain*away*amount*(.22+.47*size)*(.8+.2*gust);
        if(strength<.001){gl_Position=vec4(2.,2.,2.,1.);return;}
        float res=pixels/halfView.y;
        vec2 dir=normalize(vec2(.13+(.55+drift)*storm, -1.+.84*blizzard));
        float w=max(1.59/res,.026);
        float len=w*(1.+storm*size*2.4)+blizzard*(.22+.31*drift);
        st=uv*2.-1.;
        pos+=dir*position.x*len+vec2(-dir.y,dir.x)*position.y*w;
        gl_Position=projectionMatrix*vec4(pos,-3.-seed.z*2.,1.);
      }`,
    fragmentShader:`
      varying vec2 st;
      varying float strength;
      uniform float blizzard;
      void main(){
        if(strength<0.){
          // The lobby veil cools the area behind the sign. Its north
          // fade continues beyond the set along the isometric sightline.
          // Return scattered light over the exposed blocks only.
          float north=1.-smoothstep(-7.6,-3.9,st.y);
          float back=1.-smoothstep(-14.,3.,st.y);
          float city=smoothstep(0.,8.,max(st.x-15.,-st.y-14.));
          float east=smoothstep(-1.6,2.,st.x)*mix(.38,1.,smoothstep(0.,35.,st.x));
          float fade=city*east*mix(north,back,.45);
          gl_FragColor=vec4(.68,.825,1.,-strength*blizzard*fade);
          return;
        }
        float a=strength*(1.-smoothstep(.06,1.,dot(st,st)));
        gl_FragColor=vec4(.84,.9,1.,a);
      }`
  });
  const flakes=new T.Mesh(g,mat);
  flakes.name='City snowfall';
  flakes.frustumCulled=false;
  layer.add(flakes);
  const surface=city.children[0].material;
  flakes.visible=city.visible;
  let lastTime=live.time.value, lastWind=live.wind.value;
  return (camera,draw)=>{
    const proj=camera.projectionMatrix.elements;
    // Integrate in projected units so accumulated wind never rewinds on zoom.
    flow.value.x+=(live.wind.value-lastWind)*proj[0]*.5;
    flow.value.y+=(live.time.value-lastTime)*proj[5]*.5;
    lastTime=live.time.value;
    lastWind=live.wind.value;
    surface.uniforms.storm.value=live.weights.value.w;
    gain.value=live.gain.value;
    // The local flake shader keeps a minimum screen size intended for wide.
    // Compensate its coverage as the entire volume shrinks to a single block.
    const z=city.userData.zoom;
    live.gain.value*=T.MathUtils.smoothstep(z,.02,.78)*.83+.17;
    try{return draw();}finally{live.gain.value=gain.value;}
  };
}

// The merged room exposes drawSnow but keeps its weather scene private.
// Locate that layer only on the first city snow draw. Retain the live
// material inputs and the same scene, with no second settings listener.
function bindWeather(room,city){
  const snow=room.drawSnow, renderer=room.renderer;
  let sync,layer;
  room.drawSnow=()=>{
    if(!city.visible)return snow();
    if(sync)return sync(room.camera,snow);
    const render=renderer.render;
    renderer.render=function(scene,camera){
      const live=scene.getObjectByName('Snowfall')?.material.uniforms;
      if(!live)return render.call(this,scene,camera);
      sync=extendSnow(scene,city,live);
      layer=scene.getObjectByName('City snowfall');
      return sync(camera,()=>render.call(this,scene,camera));
    };
    try{snow();}finally{renderer.render=render;}
  };
  return () => {if(layer)layer.visible=city.visible;};
}

export function mountCity(room) {
  if(!room.lights || room.lobbyRoot.getObjectByName('City blocks'))return;
  const city = district(room.lights);
  city.visible = false;
  room.lobbyRoot.add(city);
  const draw = room.draw, sync=bindWeather(room,city);
  let swap, shell;
  room.draw = (cam,scale,t) => {
    const on = cam.z < .995 && !room.controls.manual && (!room.flight ||
      (room.flight.part === 'lobby' && !room.flight.direction));
    city.visible = on;
    sync();
    if(!on)return draw(cam,scale,t);
    const u=city.children[0].material.uniforms;
    if(!u.hasPanes.value){
      const atlas=room.lobbyRoot.getObjectByName('LivingWindows')?.material.uniforms.atlas.value;
      if(atlas?.image){u.panes.value=atlas;u.hasPanes.value=true;}
    }
    city.userData.zoom=cam.z;
    u.clock.value=t*.001;
    u.zoom.value=cam.z;
    // The camera eases toward .08. Finish the fade as it rounds to .080.
    u.streetDetail.value=T.MathUtils.smoothstep(cam.z,.0805,.10);
    u.reveal.value=T.MathUtils.smoothstep(1-cam.z,0,.26);
    // The flight rig extracts the sky sphere asynchronously. At the far
    // slider stop the camera is outside it. Let the rig split the original
    // indices between frames, then rebuild the cut once the split is ready.
    const sky=shell ?? room.lobbyRoot.getObjectByName('Cloud shell');
    if(!swap || sky!==shell){
      swap=backdrop(room.lobbyRoot);
      shell=sky;
    }
    const visible=sky?.visible;
    if(sky)sky.visible=false;
    swap(true);
    try { draw(cam,scale,t); }
    finally {
      swap(false);
      if(sky)sky.visible=visible;
    }
  };
}
