// Queue 109 · Blue Hour. All coordinates share the lobby's X / height / Z axes.
import * as T from 'three';
import {far} from './three-cataclysm.js';
import {wovenRelief,snowLattice} from './three-snow.js';

// The winter export batches the sky shell, distant facades and oversize
// multiplex roof with the shop fronts. Keep a second index for the pullback.
// The original buffers stay available for the wide shot and the flight.
function* backdrop(root) {
  const swaps = [], meshes = [];
  root.getObjectByName('Static')?.traverse(o => {
    // (three-cut.js may have its shorter copy mounted: City view always draws from the full one)
    const g = o.userData.fullGeometry || o.geometry;
    if (o.isMesh && g.index) meshes.push(g);
  });
  for (const g of meshes) {
    const original = g.index;
    if (!g.boundingBox) g.computeBoundingBox();
    const {min, max} = g.boundingBox;
    if (min.x > -7.6 && min.z > -9.6 && max.x < 15 && max.z < 22) continue;
    const p = g.attributes.position, indices = original.array;
    function outside(i) {
      const x = p.getX(i), z = p.getZ(i);
      // Include the two end walls of the cut western shops up to the curb.
      return z < -9.6 || z > 22 || x > 23.1 || x < -12.1 || (x < -7.6 && z < 9.2) ||
        (x > 15 && z < -.1 && p.getY(i) > 2.9);
    }
    let keep, n = 0;
    // Keep the triangle loop in a regular function so it can run at full
    // speed even when a pull needs to finish the remaining chunks at once.
    function cut(start, end) {
      for (let i = start; i < end; i += 3) {
        const a = indices[i], b = indices[i+1], c = indices[i+2];
        if (outside(a) || outside(b) || outside(c)) {
          keep ??= indices.slice();
          continue;
        }
        if (keep) { keep[n] = a; keep[n+1] = b; keep[n+2] = c; }
        n += 3;
      }
    }
    const chunk = 3 * 8192;
    for (let i = 0; i < indices.length; i += chunk) {
      yield;
      cut(i, Math.min(i + chunk, indices.length));
    }
    if (keep) {
      const city = new T.BufferAttribute(keep.subarray(0,n), 1);
      g.userData.cityIndex = city;   // three-cut.js trims it further for the far zooms
      swaps.push({g, original, city});
    }
  }
  root.userData.cityCut = true;
  return on => {
    root.userData.citySwap?.(on);   // (three-ruins.js: a room taken apart by the cataclysm keeps a second index as well)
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

// Buildings and sign faces share the same distance falloff before the
// room's full-screen Blizzard pass. Snow scatters the light from the ink.
const cityAir=`
  uniform float blizzard,storm,nightLevel,streetDetail;
  varying float elevation;
  vec3 air(vec3 c){
    c*=1.-.12*(nightLevel-2.);
    c+=storm*vec3(.006,.012,.021);
    return mix(c,c*.71+vec3(.001,.003,.009),smoothstep(.24,1.06,elevation));
  }
  vec3 signLight(vec3 c){
    float luma=dot(c,vec3(.2126,.7152,.0722));
    return .75*mix(vec3(luma),c,.75)*(1.-.55*blizzard);
  }
`;

const livingRooms=`
  uniform sampler2D panes;
  uniform bool hasPanes;
  const vec3 amber=vec3(1.,.54,.21);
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
`;

// The existing lobby pass grades linear HDR. Keep the city below its bloom
// threshold. Object-space repeats anchor every pane and snow lip to its lot.
function blueHour(lights) {
  return new T.ShaderMaterial({
    uniforms:{
      clock:{value:0}, reveal:{value:0}, storm:{value:0}, zoom:{value:1}, streetDetail:{value:1},
      panes:{value:null}, hasPanes:{value:false},
      blizzard:lights.uniforms.blizzard, nightLevel:lights.uniforms.nightLevel, snowLattice
    },
    vertexShader:`
      attribute vec2 finish;
      uniform float streetDetail,zoom;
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
        if(finish.x==38.)vertex.xz*=.55-.9*position.y;
        if(finish.x==48. && position.y>0.){
          // The plow leaves overlapping chunks with short, tilted crests.
          vec2 center=instanceMatrix[3].xz;
          vertex.xz*=mix(vec2(.34,.87),vec2(.87,.34),step(instanceMatrix[2].z,instanceMatrix[0].x));
          float crest=.5+.21*sin(dot(center+position.xz,vec2(17.,31.)));
          vertex.y=mix(.22,crest,smoothstep(.14,.20,zoom));
        }
        if(finish.x==16. || finish.x==18.){
          if(position.y>0.)vertex.xz*=.86;
          // Parked cars share the opaque block draw. Fade their projected
          // area to zero around the base, keeping the tires on the road.
          float scale=sqrt(mix(.72,1.,streetDetail));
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
    fragmentShader:wovenRelief+cityAir+livingRooms+`
      varying vec3 site,face,local,span;
      varying vec2 surface;
      uniform float reveal,zoom,clock;
      const vec3 moon=vec3(.051,.089,.256);
      const vec3 frost=vec3(.083,.136,.282);
      const vec3 lamp=vec3(1.,.51,.19);
      float windowGain(){return mix(.82*.8,1.,streetDetail);}
      float rim(float d,float w,float aa){return 1.-smoothstep(w-aa,w+aa,d);}
      float pool(vec2 p){return exp2(-.46*dot(p,p));}
      vec3 spill(vec2 d){
        float a=pool(d);
        return lamp*(.135*a+.48*a*a*a);
      }
      // 1 shops, 2 apartments, 3 offices, 4 houses, 5 church.
      vec3 facade(int kind,vec2 size,vec2 uv,float seed,float px){
        bool office=kind==3, house=kind==4, chapel=kind==5;
        int style=int(surface.x+.5);
        bool stone=style==30 || style==33 || style==34;
        bool banded=style==32 || style==35;
        bool lobby=style==42;
        float rows=chapel?1.:max(1.,floor(size.y/(office?1.07:1.28)+.45));
        float bay=stone?1.18:banded?1.47:office?.81:chapel?2.45:1.39;
        float columns=max(1.,floor(size.x/bay+seed));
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
        if(office)halfPane=stone?vec2(.24,.31):banded?vec2(.474,.245):vec2(.42,.398);
        if(lobby)halfPane=vec2(.435,.39);
        if(chapel)halfPane=vec2(.169,.315);
        if(door){halfPane.y=.409; d.y=abs(f.y-.41);}
        vec2 edge=d-halfPane;
        if(chapel)edge.y+=max(0.,f.y-.66)*d.x*3.;
        float dist=max(edge.x,edge.y);
        float pane=rim(dist,0.,a);
        float score=mix(suite,row,office?.71:.55);
        float light=smoothstep(.98-open,1.02-open,score);
        if(office){
          float floorLight=snowHash(vec2(cell.y+8.,seed*59.));
          light=floorLight<.21?0.:floorLight>.88?1.:smoothstep(.42,.59,suite*.7+row*.3);
        }
        if(lobby && cell.y<.5)light=.94;
        vec3 wall=mix(vec3(.012,.008,.013),vec3(.038,.018,.017),seed);
        if(office)wall=vec3(.008,.015,.037);
        if(chapel)wall=vec3(.056,.071,.104);
        wall*=face.x>.5?.64:1.;
        float lintel=rim(d.y,.445,a);
        wall*=.57+.43*lintel;
        // Recesses, stone sills and a little variation between brick piers.
        wall*=.64+.36*smoothstep(-.01,.094,dist);
        if(!office && !chapel){
          // At .14 a bay spans about 12 pixels. Pair the bright stone
          // with a broad reveal so even a one-pixel sill has a shadow.
          float jamb=rim(d.x,halfPane.x+.108,a);
          float sill=rim(abs(f.y-(.445-halfPane.y)),.055,a)*jamb;
          float head=rim(abs(f.y-(.56+halfPane.y)),.061,a)*jamb;
          vec3 trim=mix(vec3(.096,.109,.151),vec3(.154,.108,.071),seed);
          wall*=.84+.32*row;
          wall+=trim*(sill+.66*head)*(1.-float(door));
          // Either carry a coping across the whole floor or group the
          // windows behind raised piers with a shaded side return.
          float pitch=seed>.74?2.:3.;
          float joint=mod(q.x+1.,pitch)-1.;
          float pier=rim(abs(joint),.114,a)*step(.38,seed);
          float band=rim(abs(f.y-.942),.062,a);
          wall+=trim*(pier*(.5+.7*face.z)+band*(seed<.38?1.06:.25));
          wall*=1.-.67*rim(abs(joint-.154),.085,a)*step(.38,seed);
          wall*=1.-.64*rim(f.y,.09,a);
          wall*=1.-.76*rim(abs(dist-.023),.043,a);
          wall*=.26+.74*smoothstep(.1,.57,(1.-uv.y)*size.y);
        }
        float interior=snowHash(cell.yx+seed*15.);
        wall*=.82+.31*interior;
        if(!office)wall+=vec3(.005,.003,.002)*step(.6,seed);
        if(office)wall*=.78;
        if(!office){
          float brick=snowHash(floor(vec2(q.x*4.+.5*mod(floor(q.y*11.),2.),q.y*11.)));
          wall*=1.+(.5-brick)*.24*(1.-smoothstep(.055,.175,px));
        }
        if(office){
          if(stone){
            vec3 masonry=style==33?vec3(.105,.041,.028):vec3(.092,.099,.139);
            wall+=masonry*(.66+.22*face.z+.14*interior);
            wall*=.64+.36*rim(d.y,.42,a);
            wall+=moon*.27*rim(.5-d.x,.08,a);
          }else if(banded){
            wall+=moon*(style==32?.25:.065)*rim(.5-d.y,.123,a);
          }else{
            wall+=vec3(.041,.058,.081)*rim(.5-d.x,.062,a);
          }
        }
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
        if(office && !stone){
          float reflect=sin(uv.x*9.+uv.y*3.+seed*21.);
          glass+=vec3(.008,.025,.052)*(.64+.46*reflect+.27*face.z);
          if(style==31 || style==36)glow=mix(glow,vec3(.48,.81,1.)*glow.r,.57);
        }
        glass+=light*glow*(1.-bar)*(.65+.35*f.y);
        if(!office)glass*=.75+.25*smoothstep(-.018,.113,min(-edge.x,halfPane.y+.5-f.y));
        wall+=glow*light*.038*rim(dist,.095,a);
        if(door)wall+=amber*.073*rim(d.x,.23,a)*rim(abs(f.y-.835),.077,a);
        vec3 c=mix(wall,glass,pane);
        if(style==31)c+=vec3(.044,.109,.16)*rim(.5-d.x,.067,a);
        if(chapel)c+=moon*.17*rim(.5-d.x,.052,a);
        if(door && cell.y<.5)c+=amber*.07*pool((f-vec2(.5,.18))*3.);
        if(shop){
          float sign=rim(abs(f.y-.894),.061,a);
          c+=signLight(mix(vec3(.067,.029,.013),seed<.18?vec3(.75,.085,.025):vec3(.025,.39,.33),
            step(.65,fract(seed*6.))))*sign;
        }
        if((house || (kind==1 && seed<.12)) && cell.y==rows-1.){
          float bulb=fract(q.x*3.5);
          vec3 gel=mix(amber,mod(floor(q.x*3.5),4.)<2.?vec3(.02,.66,.29):vec3(1.,.04,.02),.72);
          c+=gel*1.52*rim(1.-f.y,.071,a)*rim(abs(bulb-.5),.17,a);
        }
        // Keep the glass lit above the dark foundation. The two sides
        // turn into shadow near the corner, below the projecting ledge.
        float height=size.y*uv.y, corner=min(uv.x,1.-uv.x)*size.x;
        float ambient=.16+.84*smoothstep(0.,min(size.y*.84,1.9),height);
        c*=mix(ambient,1.,pane*(.4+.6*light));
        c*=.29+.71*smoothstep(.045,.42,corner);
        if(kind==2 && rows>=3.){
          // A continuous shadow under every second or third floor ledge.
          float pitch=rows>3. && seed>.5?3.:2.;
          float ledge=abs(mod(q.y+.5,pitch)-.5);
          c*=1.-.84*rim(ledge,.083,a)*step(.5,min(q.y,rows-q.y));
        }
        return c;
      }
      // Keep the soft falloff beyond the four central intersections.
      // Finish the blend in the final third of each approach, before
      // the next curb. Keep the matching bank taper in dressCurbs.
      float neighborhood(vec2 p){
        float gap=length(max(abs(p-vec2(5.,9.))-vec2(22.,25.),0.));
        if(gap>=32.)return 0.;
        vec2 westNorth=smoothstep(vec2(-43.,-35.85),vec2(-34.5,-29.73),p);
        vec2 eastSouth=1.-smoothstep(vec2(45.6,48.5),vec2(54.1,55.),p);
        vec2 taper=westNorth*eastSouth;
        return taper.x*taper.y*(1.-smoothstep(0.,32.,gap));
      }
      // Match three-lights street() in the set's coordinates. The two
      // wheel paths run straight through junctions before narrowing.
      vec3 wetLane(vec2 p,float glow,float salt,float festoon){
        float x=p.x,z=p.y;
        // Keep broad sky and lamp returns once the grit, broken slush
        // and individual tire channels shrink to subpixel widths.
        float detail=smoothstep(.14,.20,zoom);
        // Continue the lobby's soft sky stripe at each join. Broaden it
        // into one wet surface over the same distance as the salt blend.
        float skyBand=1.-smoothstep(.0,mix(.37,1.42,salt),abs(z-11.96));
        vec3 asphalt=vec3(.006,.009,.013)*(.68+.32*salt);
        asphalt+=vec3(.013,.016,.02)*skyBand*(1.-.62*salt);
        asphalt+=lamp*(.036*glow+.008*festoon*smoothstep(12.,13.55,z));
        vec3 plain=mix(asphalt,vec3(.16,.27,.52),blizzard);
        if(detail==0.)return plain;
        float patchy=sin(5.*(x-z)+sin(7.*z))+sin(16.*z+2.*sin(4.*x));
        float grit=snowHash(floor(p*vec2(16.,122.)))-.5;
        float r=sin(91.*z+3.*patchy)+sin(57.*x+sin(39.*z));
        float run=z+.014*sin(3.*x)+.009*patchy+.014*grit;
        float lane=min(abs(run-11.),abs(run-12.75));
        float track=1.-smoothstep(.082,.18,abs(lane-.32));
        float center=(run-11.96-.034*patchy)*(7.5+1.25*patchy);
        float side=(run-11.)*10.;
        float outer=(run-12.75)*12.;
        float slush=exp(-center*center)+.46*exp(-side*side)+.52*exp(-outer*outer);
        float crushed=slush*(1.-track)*smoothstep(-.94,.76,patchy+.65*grit+.18*r);
        float poolMask=smoothstep(-.55,1.42,patchy+.22*r+.65*grit);
        float wet=mix(.63*(.59+.07*patchy+.062*r+.32*grit),.39+.36*poolMask+.12*grit,track);
        float u=x-(z-10.17)+.023*r+.067*grit+.035*patchy;
        float sky=exp(-1.8*abs(z-12.));
        vec3 light=vec3(.032,.046,.065)*(.48+.65*sky);
        float bulb=fract((u+12.61)/1.04+.5)-.5;
        light+=lamp*(festoon*smoothstep(12.,13.55,z)*(.052+.21*exp(-23.*bulb*bulb))+
                    glow*(.19+.57*exp(-3.9*abs(z-11.22+.22*r))));
        float sheen=mix(.46,.51+.48*poolMask,track)*(1.-.56*crushed);
        sheen*=1.+(.05+.22*poolMask)*track+.12*poolMask;
        vec3 c=vec3(.012,.014,.017)*mix(.45,.14,track);
        c+=crushed*(vec3(.060,.061,.071)+.18*light)*(.78+.36*grit);
        c+=sheen*wet*exp(-.51*(z-10.6))*light*(.66+.34*poolMask);
        // Fragmented salt ridges stand in for the lobby's StreetDrifts
        // geometry. Leave the polished channels clear between them.
        float chips=snowHash(floor(p*vec2(8.,37.)));
        float clods=smoothstep(.22,.86,slush+.47*chips+.37*grit+.12*r);
        c+=vec3(.066,.06,.055)*clods*clods*(1.-track)*(.25+chips)*salt;
        c*=.93+.47*grit+.21*chips;
        if(blizzard>0.){
          float rut=smoothstep(.04,.14,abs(lane-.32));
          vec3 ice=mix(vec3(.036,.073,.154),vec3(.19,.32,.61),rut);
          ice+=vec3(.86,1.,1.31)*smoothstep(.34,.7,.56*grit+.28*r);
          c=mix(c,ice*(1.+.42*grit+.18*patchy),blizzard);
        }
        return mix(plain,c,detail);
      }
      vec3 sideStreet(vec2 p,vec3 base,float weight){
        // The eastern crossing is wider than its neighbors. The two
        // mouths of the GLB road span 10.6..13.5 exactly, including grit.
        float dx=mod(p.x+(p.x<0.?16.25:-27.35)+14.,28.)-14.;
        if(p.x>-15. && p.x<5.)dx=p.x+16.25;
        float dz=mod(p.y+(p.y<0.?16.25:-34.25)+11.,22.)-11.;
        float width=1.25;
        if(abs(p.y-12.05)<3.){
          dz=p.y-12.05;
          width+=.2*(1.-smoothstep(20.,24.,abs(p.x-5.5)));
        }
        bool east=p.x>=5. && p.x<41.;
        float crossWidth=east?1.8:1.25;
        if(east)dx=p.x-26.8;
        float a=abs(dx)-crossWidth,b=abs(dz)-width;
        if(min(a,b)>.08)return base;
        float glow=.7*pool(vec2(abs(dx)-2.,abs(dz)-1.48))+.48*pool(vec2(abs(dx)-14.,abs(dz)-1.48));
        vec3 lane=vec3(0.);
        float crossing=smoothstep(-.66,.66,a-b);
        if(crossing>0.){
          // The last few meters of the set have ruts but no modeled salt.
          float salt=smoothstep(0.,2.7,max(abs(p.x-5.5)-17.5,abs(p.y-12.05)-1.45));
          // The only strings run along the theater frontage and its
          // extensions. Don't mirror the bulbs down the cross streets.
          float festoon=abs(p.y-12.05)<2. ?
            smoothstep(-30.8,-30.,p.x)*(1.-smoothstep(41.,41.9,p.x)) : 0.;
          lane=wetLane(vec2(p.x,12.05+dz*1.45/width),glow*salt,salt,festoon);
        }
        if(crossing<1.)lane=mix(wetLane(vec2(p.y,12.05+dx*1.45/crossWidth),glow,1.,0.),lane,crossing);
        return mix(base,lane,weight);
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
        int k=style>=30 && style<=36?3:style==24 || style==42?1:style==25?6:style==26||style==27?7:style==28?8:style;
        if(style==44)k=4;
        float seed=surface.y;
        vec2 p=site.xz;
        float px=max(length(dFdx(site)),length(dFdy(site)));
        vec2 offset=min(local.xz,1.-local.xz)*span.xz;
        float edge=min(offset.x,offset.y);
        vec3 c;
        float streetMix=0.;
        if(k==0){
          if(face.y>.03 && site.y>0. && site.y<.06)streetMix=neighborhood(p);
          // Only the transition band needs both versions of the road.
          c=streetMix<1.?road(p,px):vec3(0.);
        }
        else if(k==48){
          float detail=smoothstep(.14,.20,zoom);
          float grain=.85;
          if(detail>0.)grain=mix(grain,snowNoise(p*8.5)+.71*snowHash(floor(p*43.)),detail);
          float cap=smoothstep(.36,1.14,local.y+.52*(grain-.85));
          vec3 ice=mix(vec3(.029,.019,.016),vec3(.21,.17,.15),cap);
          float away=smoothstep(2.,11.,abs(p.y-12.05));
          ice=mix(ice,vec3(.27,.247,.213),away*(.17+.38*cap));
          c=mix(ice,vec3(.17,.28,.52)+cap*vec3(.53,.67,.91),blizzard);
          c*=(.18+.91*grain)*(.58+.42*face.y);
        }else if(k==49)c=vec3(2.4,1.36,.63)*mix(.4,1.,smoothstep(.14,.20,zoom));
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
          if(face.y<.5 && span.x>2.){
            c*=.53+.67*face.z+.65*local.y;
            c+=frost*.55*rim(1.-local.y,.19,min(.32,px/span.y));
          }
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
        else if(k==20)c=vec3(1.,.018,.006)*(.16+6.*smoothstep(.41,.94,cos(clock*3.1+seed*6.28)));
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
        }else if(k==37)c=face.y>.5?frost*.86:moon*(.28+.3*face.z);
        else if(k==38){
          float rib=abs(fract((local.x+local.z)*8.)-.5);
          c=mix(vec3(.016,.052,.082),frost,.45*face.z+.32*local.y+.36*step(.41,rib));
          c+=amber*.23*rim(abs(local.y-.09),.043,.045);
        }else if(k==39 || k==40){
          c=(k==39?amber:vec3(.33,.66,.92))*windowGain()*(.56+.27*face.z);
        }else if(k==41){
          c=vec3(.112,.051,.029)*(.55+.35*face.z+.24*fract((local.x+local.z)*12.));
          c*=1.-.83*step(.77,fract(local.y*4.));
        }else if(k==45){
          // Projecting stone coping. Only the exposed ledge catches snow.
          c=face.y>.5?frost*(1.66+.59*blizzard):
            mix(vec3(.004,.006,.014),vec3(.128,.14,.181),smoothstep(.37,.84,local.y));
        }else if(k==46){
          // Paired condenser fans with a rim of frost and a louvered case.
          vec2 unit=span.x>span.z?local.xz:local.zx;
          vec2 motor=vec2(fract(unit.x*2.)-.5,unit.y-.5);
          float fan=length(motor);
          float louvres=.5+.5*cos(local.y*18.);
          c=face.y>.5?frost*(.91+.45*blizzard)*(1.-.94*rim(fan,.36,px*.44)+.39*rim(fan,.1,px*.4)):
            vec3(.022,.032,.055)*(.45+.85*louvres+.53*face.z);
        }else if(k==47){
          float stripe=step(.5,fract(local.x*9.));
          c=mix(vec3(.018,.087,.095),vec3(.194,.041,.023),step(.5,fract(span.x*3.)));
          c+=vec3(.085,.062,.047)*stripe;
          if(face.y>.5)c=mix(c,frost,.22+.71*blizzard);
          else c+=amber*.23*rim(local.y,.26,.18);
        }else if(k==43){
          // Raised clerestories with snow caught along the glazing bars.
          float pane=min(edge,abs(fract(local.x*5.)-.5)*span.x*.2);
          c=face.y>.5?mix(frost,vec3(.021,.055,.092),smoothstep(.028,.102,pane)):moon*.29;
          c=mix(c,frost,.56*blizzard);
        }else if(face.y>.03){
          // Original flat roofs and sloped gables receive the same blue light.
          float drift=snowNoise(p*.8)+.31*snowNoise(p*3.8);
          c=frost*(.44+.36*seed+.25*drift);
          vec2 co=(local.xz-.5)*span.xz;
          if(k==1 || k==2){
            co*=vec2(seed<.5?-1.:1.,fract(seed*7.)<.5?-1.:1.);
            c*=.81+.28*fract(seed*13.)+.12*smoothstep(-1.,1.,co.y);
          }
          // Snow scours away from the parapet and along conduits.
          float line=abs(co.x-span.x*(seed-.5)*.62);
          vec2 drain=abs(co-vec2(span.x*.24,-span.z*.33));
          c*=1.-.84*rim(max(drain.x,drain.y),.128,px*.53);
          c*=1.-.39*rim(abs(co.y+span.z*.33),.045,px*.38)*step(co.x,span.x*.24);
          c*=1.-.32*rim(line,.048,px*.36)*step(.0,co.y);
          // Sheltered drift, narrow gutter and lit cap. Keep the line
          // widths in world space, filtering across the projected pixel.
          c*=.54+.46*smoothstep(.17,.79,edge);
          c*=.98-.74*rim(edge,.39,px*.44)+2.32*rim(edge,.149,px*.41);
          if(k<=3){
            float bank=abs(edge-.56-.27*drift);
            c*=1.+.32*rim(bank,.18+.12*seed,px+.11);
            c*=.79+.21*smoothstep(.19,.82,drift);
          }
          if(k==4)c*=.52+.58*face.y+.32*face.x;
          if(style==44)c*=mix(vec3(.67,.75,.86),vec3(1.38,1.19,1.02),seed);
          if(k==3 || style==42)c*=.58+.52*seed;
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
        // One tint per building, continuous across the two walls and roof.
        if(k>=1 && k<=5)c*=.92+.16*fract(seed*41.);
        c=air(c);
        // Blend the city into the wet street and the dark annex on the
        // way past the cinema. Leave the far view's street grid intact.
        if(face.y>.03 && (k<=9 || k==14)){
          vec2 gap=max(abs(p-vec2(5.5,6.2))-vec2(17.5,15.8),0.);
          float nearSet=1.-smoothstep(0.,12.,length(gap));
          c*=1.-.68*nearSet*smoothstep(.17,.48,zoom)*(1.-blizzard);
          if(streetMix>0.)c=sideStreet(p,c,streetMix);
          if(k==6 && abs(site.y-.12)<.001){
            float weight=neighborhood(p);
            if(weight>0.){
              // Ignore interior seams between the cinema's sidewalk pieces.
              vec2 kerb=offset;
              if(p.x>-15. && p.x<25. && p.y>-15. && p.y<33.)
                kerb=vec2(min(p.x+15.,25.-p.x),min(min(p.y+15.,33.-p.y),abs(p.y-12.05)-1.45));
              float d=min(kerb.x,kerb.y);
              vec2 tile=abs(fract(p*vec2(.8,1.))- .5);
              float joint=smoothstep(.445,.5,max(tile.x,tile.y));
              float salt=mix(.5,snowHash(floor(p*49.)),smoothstep(.14,.20,zoom));
              vec3 paving=vec3(.025,.027,.032)*(.79+.4*salt-.81*joint);
              paving+=vec3(.056,.05,.043)*rim(d,.16,.045)*(.45+salt);
              paving+=lamp*.096*pool(kerb-.61);
              paving=mix(paving,vec3(.26,.41,.69)*(.75+.46*salt),blizzard);
              vec3 walk=mix(c,paving+.36*c,weight*(1.-smoothstep(.72,1.81,d)));
              // Keep the set's unlit paving at the join, then pick up
              // the warm pools of the corner lamps on the way out.
              float join=smoothstep(0.,1.95,max(abs(p.x-5.5)-17.5,abs(p.y-12.05)-2.84));
              vec3 slab=vec3(.015,.021,.024)*(.81+.36*salt-.66*joint);
              // The apron beyond the near bank is exposed again in City view.
              float powder=blizzard*(1.-smoothstep(.35,.60,zoom)*smoothstep(13.77,14.06,p.y));
              c=mix(mix(slab,paving,powder),walk,join);
            }
          }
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
  // A driving part also carries how far ahead of the vehicle's middle it sits, so a vehicle can fade as one piece.
  function place(x,z,dx,dz,travel){
    const drives=travel[0]===1 || travel[0]===2;
    return (along,y,side,w,h,d,color,part=0)=>{
      const matrix=new T.Matrix4().set(
        dx*w,0,-dz*d,x+dx*along-dz*side,
        0,h,0,y,
        dz*w,0,dx*d,z+dz*along+dx*side,
        0,0,0,1);
      (part>=8 && part<=11?soft:solids).push([matrix,[...color,part],drives?[travel[0],travel[1],travel[2],along]:travel]);
    };
  }
  const dark=[.003,.006,.014], snow=[.16,.22,.35], amber=[1,.43,.075];
  const paints=[[.42,.034,.021],[.045,.14,.34],[.39,.18,.054],[.023,.038,.071],
    [.41,.46,.54],[.029,.19,.16],[.14,.095,.17]];
  const junction=-16.25, avenue=-38.25;
  function vehicle(x,z,dx,dz,start,stop,speed,type,index){
    const add=place(x,z,dx,dz,[stop?2:1,start,speed,0]);
    const bus=type==='bus', plow=type==='plow', truck=type==='truck';
    const taxi=type==='taxi', police=type==='police', wagon=!type && index%3===0;
    const end=bus?2.53:truck?1.76:plow?1.37:wagon?1.22:1.09;
    const paint=bus?[.032,.22,.33]:plow?[.7,.14,.009]:taxi?[.98,.49,.012]:
      police?[.025,.041,.08]:paints[index%paints.length];
    const roof=police || (!type && index%4===0)?[.47,.53,.63]:paint.map(v=>.025+v*1.12);
    // Keep wheels, body, glass and roof in separate value bands at stream size.
    add(0,.41,0,end*2,.47,.97,paint,12);
    for(const s of [-1,1]){
      add(s*(end-.44),.255,0,.39,.35,1.01,dark,13);
      add(end-.036,.524,s*.326,.2,.205,.226,[5.7,4.52,2.89]);
      add(.033-end,.53,s*.331,.17,.218,.221,[4.1,.036,.006]);
    }
    if(bus){
      add(0,.953,0,5.02,.64,.96,[.94,.53,.207],1);
      add(0,1.32,0,5.04,.115,1.01,[.32,.42,.49]);
      add(-.55,1.42,0,1.14,.11,.63,paint);
      add(2.52,1.16,0,.08,.156,.71,amber);
    }else{
      const cab=truck||plow?end-.67:wagon?-.29:-.095;
      const length=truck||plow?1.03:wagon?1.67:1.38;
      const rise=truck||plow?.53:wagon?.455:.383;
      add(cab,.641+rise*.5,0,length,rise,.89,[.023,.063,.102],2);
      add(cab-.06,.66+rise,0,length*.68,.09,.75,roof);
      if(taxi)add(cab,1.178,0,.31,.181,.52,[2.7,1.65,.45]);
      if(police){
        add(0,.419,0,1.04,.39,.99,[.62,.65,.71]);
        for(const s of [-1,1])add(cab,1.18,s*.203,.32,.22,.385,
          s<0?[1,.01,.002]:[.008,.16,1],s<0?14:15);
      }
      if(truck){
        add(-.625,1.06,0,2.23,1.16,1.04,[.22,.31,.43],16);
        add(-.625,1.66,0,2.26,.084,1.07,[.39,.44,.53]);
      }else if(plow){
        add(-.73,.79,0,1.21,.52,.9,[.16,.05,.01]);
        add(cab,1.36,0,.29,.26,.54,amber,3);
        for(let i=-1;i<=1;i++)add(end+.24+i*.1,.28,i*.39,.18,.38,.43,paint);
      }
    }
    add(end+1.36,.097,0,2.85,.01,1.69,[1,.79,.51],8);
    add(-end-.71,.097,0,1.55,.01,1.31,[.97,.018,.004],9);
  }
  // 24 seconds per signal cycle. A queued car at the line, followed by
  // through traffic on green. Six cycles put the wrap beyond the far shot.
  const fleet=['bus','truck','taxi','plow','bus','truck'];
  for(let i=0;i<6;i++)for(const dir of [-1,1]){
    const t=i*24, n=i*11+dir+1, lag=dir<0?.45:0;
    for(const offset of [0,3.55,5.8,8.52,10.2]){
      if(offset===8.52 && i%2)continue;
      const special=offset===5.8?fleet[(i+(dir<0?1:0))%6]:
        offset===3.55 && i===2 && dir===1?'police':offset===3.55 && i%2?'taxi':null;
      vehicle(junction,avenue+.9*dir,dir,0,t+offset+lag,!offset,4.2,special,n+Math.floor(offset));
    }
    for(const offset of [14,17.42,19.5])
      vehicle(junction-.6*dir,avenue,0,dir,t+offset+lag,offset===14,4.2,offset===17.42?'taxi':null,n+Math.floor(offset));
    // Cross the north/south route in the gaps between its platoons.
    for(const [z,offset] of [[-60.25,6],[-16.25,8.4],[-16.25,16.8],[34.25,5.5],[34.25,14.3],[78.25,3.8]]){
      const delay=dir<0 && offset<10?1.42:lag;
      if(offset>10 && (i+dir)%3===0)continue;
      vehicle(junction,z+.61*dir,dir,0,t+offset+delay,false,3.45,i%3===1 && offset<8?'taxi':null,n+Math.floor(offset));
    }
  }
  // Every other street had no traffic at all (owner, 22 Dec 2026: "check some streets that dont seem to have any cars").
  // Five cars each way every 144 s, start times worked out beforehand (roxy3d/tools/city-traffic.cjs) so that no two cars meet
  // on a crossing: at least 1.1 s apart. [runs along x, its middle, starts toward -, starts toward +]
  const QUIET=[
    [0,-156.25,[27.1,50.6,74.8,98.7,2.6],[4.2,46.8,76.6,94.3,127.9]],
    [0,-128.25,[20.5,45.9,69.8,117.8,141.8],[14.9,39,68.4,110.9,134.9]],
    [0,-100.25,[18.7,43.6,67.3,115.8,140.1],[16.1,53.2,63.6,88,135.5]],
    [0,-72.25,[12,60.5,74.4,97.9,1.8],[7.9,31.9,79.9,103.9,127.8]],
    [0,-44.25,[25.8,62.3,73.9,118,139.6],[6.7,30.3,78.3,86.7,126.1]],
    [0,26.8,[30.6,54.6,77.5,102.1,126.2],[3.3,51.5,75.5,99.4,123.4]],
    [0,54.8,[29.9,48.8,77.9,111.1,0.8],[0.8,48.8,63.9,96.9,120.1]],
    [0,82.8,[14,39.9,85.4,112.4,134.2],[18.5,42.5,66.5,90.6,138.5]],
    [0,110.8,[18.5,43,90.6,115.7,138.7],[19.1,42.2,66.6,91.3,138.3]],
    [0,138.8,[25.1,56.8,74.3,97.1,1.6],[2.5,49.3,73.2,98.4,122.3]],
    [1,-148.25,[9.5,59.3,83.9,106.4,125.2],[24.4,32.9,72.1,105.5,130.2]],
    [1,-126.25,[25.8,50.1,73.8,99,129.4],[24.5,48.9,72.3,106,120.9]],
    [1,-104.25,[24,47.2,71.6,95.6,144],[13,45.7,63.9,94.5,117.5]],
    [1,-82.25,[13.1,38.3,87.7,108.9,134.9],[13.6,38.5,61.7,109.7,133.6]],
    [1,12.05,[25.4,59.4,81.9,120.1,129.9],[23.4,34.1,73.3,97.1,120.6]],
    [1,56.25,[29.3,47.2,76.5,119.9,143.2],[23.1,47.6,60.6,95.2,132.6]],
    [1,100.25,[20.2,43.4,84.7,115.5,132.7],[18.8,47.1,66.8,91.3,119.1]],
    [1,122.25,[17.1,49.2,89.4,97.4,136.7],[16.6,48.4,65,97.9,120.7]],
    [1,144.25,[9.1,42.1,90.6,114.4,126.9],[6.7,40.9,64.7,104.7,127.2]]];
  QUIET.forEach(([alongX,c,...ways],s)=>ways.forEach((starts,w)=>starts.forEach((start,k)=>{
    const dir=w?1:-1,n=s*7+k*3+w,type=n%11===4?'taxi':n%17===6?'truck':n%23===9?'plow':n%29===12?'bus':null;
    if(alongX)vehicle(junction,c+.61*dir,dir,0,start,false,3.45,type,n);
    else vehicle(c-.61*dir,avenue,0,dir,start,false,3.45,type,n);
  })));
  for(const s of [-1,1]){
    const corner=place(junction+s*1.65,avenue+s*2.88,1,0,[0,0,0,0]);
    corner(0,1.29,0,.12,2.37,.12,dark);
    corner(0,2.43,0,.51,.75,.51,dark);
    corner(0,2.47,-s*.27,.33,.42,.13,amber,4);
    corner(-s*.27,2.47,0,.13,.42,.33,amber,5);
    for(let i=-5;i<=5;i++)corner(s*1.96,.084,i*.397,.66,.01,.19,snow);
  }
  let people=0,stacks=0;
  function walker(x,z,reach=3.37,skate=false){
    const i=++people;
    const add=place(x,z,1,0,[skate?5:3,i*2.38,skate?.64:.23+.013*(i%5),reach]);
    const coat=paints[i%paints.length];
    for(const s of [-1,1])add(0,.34,.075*s,.125,.33,.115,dark,s<0?6:7);
    add(0,.65,0,.32,.46,.36,coat.map(c=>c*1.8));
    add(0,.97,0,.25,.255,.26,[.39,.21,.115]);
    add(0,1.1,0,.3,.135,.28,i%2?snow:amber);
    if(!skate && i%5===1)add(0,1.39,0,.93,.21,.93,i%2?[.85,.13,.06]:[.048,.39,.61],17);
  }
  function steam(x,z,h,scale){
    for(let i=0;i<4;i++){
      const add=place(x,z,Math.SQRT1_2,-Math.SQRT1_2,[4,x+z+i*1.425,scale,0]);
      add(0,h,0,1.89*scale,2.44*scale,.01,[.42,.51,.65],10);
    }
  }
  for(const [x,z,r,b,h,,,,kind] of boxes){
    if(kind===13){
      const glow=place((x+r)/2+.12,(z+b)/2+.12,Math.SQRT1_2,-Math.SQRT1_2,[0,0,0,0]);
      const size=h<2?.53:1;
      glow(0,h-.08,0,1.94*size,2.24*size,.01,[1,.51,.19],11);
    }
    if(kind===25 && Math.abs(x)<105 && Math.abs(b)<87){
      const offset=people%3===0?6:r-x-6;
      walker(x+offset,b-.61);
      if(Math.abs(x)<74 && Math.abs(z)<60){
        walker(r-offset,z+.61);
        walker(x+offset-1.6,z+.59,1.46);
        if(people%3===0)steam(x+3,b-.76,.13,.64);
      }
    }
    if(kind===27 && Math.abs(x)<100 && b<110){
      for(const s of [-1,1])walker((x+r)/2+s*(r-x)*.24,(z+b)/2+.24*s,(r-x)*.16);
    }
    if(kind===26)for(let i=0;i<5;i++)walker((x+r)/2,(z+b)/2,3.8-.31*i,true);
    if(kind===23 && ++stacks%2===0)steam((x+r)/2,(z+b)/2,h,1.);
    if(kind===14 && h>3 && h<8 && r-x<.58 && Math.abs(x)<65 && Math.abs(z)<60 && ++stacks%6===0)
      steam((x+r)/2,(z+b)/2,h,1.2);
  }
  walker(18.5,89.05);
  walker(19,89.52);
  walker(5,93.86,5);
  walker(11,94.21,3.8);

  const parts=solids.concat(soft);
  const geometry=new T.BoxGeometry();
  const material=new T.ShaderMaterial({
    uniforms:surface.uniforms,transparent:true,
    vertexShader:`
      attribute vec4 paint,travel;
      uniform float clock,streetDetail,storm,blizzard;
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
        if(paint.a==2. && v.y>0.)v.xz=v.xz*vec2(.69,.84)-vec2(.046,0.);
        if(paint.a==12. && v.y<0.)v.xz*=.92;
        if(paint.a==17. && v.y>0.)v.xz*=.35;
        vec4 p=instanceMatrix*vec4(v,1.);
        float t=clock-travel.y;
        if(travel.x==1. || travel.x==2.){
          // (the far zoom used to hide every car; they stay, slightly dimmed: owner, 22 Dec 2026)
          opacity=mix(.72,1.,streetDetail);
          t=mod(t+72.,144.)-72.;
          float d=travel.x==1.?travel.z*t:travel.z*(ramp(t)-ramp(-5.-t))-3.8;
          p.xyz+=normalize(instanceMatrix[0].xyz)*d;
          // The cinema's own street has the lobby's cars between the ends of the set. These take over outside it.
          vec2 lot=instanceMatrix[3].xz+normalize(instanceMatrix[0].xz)*(d-travel.w);   // the vehicle's middle
          if(abs(instanceMatrix[3].z-12.05)<2. && abs(instanceMatrix[0].x)>abs(instanceMatrix[0].z))opacity*=smoothstep(14.5,18.5,abs(lot.x-6.));
          // The block between 31 and 52 covers this street: in and out of its garage.
          if(abs(instanceMatrix[3].z-56.25)<2. && abs(instanceMatrix[0].x)>abs(instanceMatrix[0].z))opacity*=smoothstep(11.5,14.5,abs(lot.x-41.4));
          if(paint.a==3.)tint.rgb*=1.1+3.1*pow(max(0.,cos(t*6.)),4.);
          if(paint.a==14. || paint.a==15.)
            tint.rgb*=.14+6.*smoothstep(.18,.83,sin(t*11.)*(paint.a==14.?1.:-1.));
        }else if(travel.x==3. || travel.x==5.){
          float stride=sin(t*8.);
          float phase=t*travel.z;
          if(travel.x==5.){
            p.xz+=travel.w*vec2(sin(phase),.77*cos(phase));
            p.x+=.12*uvw.y*sin(phase);
            p.y+=.09;
          }else{
            p.x+=sin(phase)*travel.w;
            p.y+=.036*abs(stride);
          }
          if(paint.a==6. || paint.a==7.)p.x+=stride*(paint.a==6.?.16:-.16)*(1.-uvw.y);
        }else if(travel.x==4.){
          age=fract(t/5.7);
          // Carry the rising puff to screen right with the falling snow.
          float drift=age*(.52+age*(.89+storm+1.4*blizzard)+.16*sin(t*1.3));
          // Shear the soft edge too, so neighboring puffs join as a wisp.
          drift+=position.y*(.23+.72*age);
          p.xyz=mix(instanceMatrix[3].xyz,p.xyz,.38+.86*age);
          p.xyz+=travel.z*vec3(drift,1.94*age,-drift);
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
          alpha=part==10?.18*exp2(-3.9*r)*smoothstep(0.,.16,age)*(1.-age):.51*exp2(-7.*r);
        }else if(part==8 || part==9){
          if(side.y<.5)discard;
          float d=part==8?uvw.x:1.-uvw.x;
          float across=abs(uvw.z-.5)*2.;
          float cone=1.-smoothstep(.06,.32+.77*d,abs(across-.4));
          alpha=(part==8?.86:.64)*cone*(1.-d)*(1.-d)*(1.-blizzard*.54);
        }else if(part==1){
          if(abs(side.x)>.5 || fract(uvw.x*10.)<.19 || uvw.y<.13)c=vec3(.012,.036,.068);
        }else if(part==2){
          c*=side.x>.5?1.76:.68;
          c+=vec3(.061,.098,.16)*smoothstep(.72,1.,uvw.y);
          if(abs(side.z)>.5 && abs(uvw.x-.46)<.052)c*=.12;
        }else if(part==12){
          if(abs(side.x)>.5 && abs(uvw.z-.5)<.22 && uvw.y<.79)c*=.19;
          if(side.y<.5)c*=.52+.42*uvw.y;
          if(uvw.y<.18)c*=.31;
        }else if(part==13){
          float r=length(uvw.xy-.5);
          if(r>.5)discard;
          if(r<.25)c=vec3(.084,.103,.155);
        }else if(part==16){
          if(abs(uvw.y-.49)<.115)c=vec3(.038,.104,.19);
          c*=.81+.19*step(.18,fract(uvw.x*11.));
        }else if(part==17){
          vec2 uv=uvw.xz-.5;
          if(length(uv)>.55)discard;
          c*=.72+.28*step(0.,uv.x*uv.y);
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

// Turned shapes. Local +X is the nose. Sweeping the wing and
// tail profiles back leaves a recognizable silhouette at the district zoom.
function airTraffic(surface){
  const faces=[],parts=[];
  const ring=(y,r)=>Array.from({length:16},(_,i)=>{
    const a=i*Math.PI/8;
    return [Math.cos(a)*r,y,Math.sin(a)*r];
  });
  const low=ring(-.31,.397),mid=ring(0,.5),high=ring(.31,.397);
  for(let i=0;i<16;i++){
    const j=(i+1)%16;
    faces.push([[0,-.5,0],low[i],low[j]],[low[i],mid[i],mid[j],low[j]],
      [mid[i],high[i],high[j],mid[j]],[high[i],[0,.5,0],high[j]]);
  }
  const shell=[.61,.71,.83],night=[.012,.035,.063],steel=[.135,.22,.33];
  const red=[4.3,.018,.006],green=[.024,3.8,1.27],white=[4.8,5.6,6.1];
  function craft(id){
    return (x,y,z,w,h,d,color,kind=0,sweep=0,rake=0)=>{
      const m=new T.Matrix4().makeScale(w,h,d).setPosition(x,y,z);
      parts.push([m,[...color,id],[kind,sweep,rake]]);
    };
  }
  // Five airliners: ids 0-2, and 5 and 6 (owner, 22 Dec 2026: half as many planes and helicopters again).
  for(const id of [0,1,2,5,6]){
    const add=craft(id), trim={0:[.017,.33,.41],1:[.75,.12,.026],2:[.047,.17,.51],5:[.66,.36,.03],6:[.03,.38,.17]}[id];
    // The high pass has no depth buffer. Paint the far wing first, then
    // the hull and the near wing. Routes 1 and 5 face left.
    const near=id===1 || id===5?-1:1;
    function wing(s){
      add(-.42,-.01,2.27*s,2.09,.29,5.16,[.32,.42,.55],0,-2.61*s);
      add(-1.43,.004,4.35*s,1.07,.31,.89,trim,0,-.42*s);
      add(-3.92,.19,1.02*s,1.14,.20,2.29,trim,0,-1.1*s);
      add(.76,-.28,1.99*s,1.94,.76,.75,trim);
      add(1.58,-.28,1.99*s,.32,.49,.5,night);
      for(let j=-3;j<=3;j++)add(j*.78,.173,s*(.555-.015*j*j),.28,.19,.15,[1.34,.86,.46],1);
    }
    wing(-near);
    add(0,0,0,10.6,1.22,1.17,shell,11);
    add(4.21,.294,0,.87,.34,.69,night);
    wing(near);
    add(-4.22,.73,0,1.56,2.52,.17,trim,0,0,-1.23);
    add(-4.56,1.38,0,1.06,.27,.19,shell);
    for(const s of [-1,1])add(-1.69,.087,4.76*s,.78,.62,.78,s<0?red:green,2);
    add(-4.87,1.87,0,.72,.68,.72,white,3);
    add(.13,.62,0,.47,.42,.47,red,2);
  }
  const jets=parts.splice(0);

  const heli=craft(3);
  heli(0,0,0,3.53,1.74,1.65,[.075,.18,.31]);
  heli(.91,.12,0,1.9,1.37,1.56,night);
  heli(-.1,.69,0,1.76,.66,1.09,shell);
  heli(-2.31,.2,0,3.97,.45,.5,steel,0,0,-1.94);
  heli(-3.86,.63,0,.72,1.58,.22,[.88,.27,.018],0,0,-.63);
  heli(-4.12,1.36,0,.29,.3,.28,red,2);
  heli(0,1.1,0,.18,.85,.18,steel);
  for(const s of [-1,1]){
    heli(0,-.99,s*.68,2.76,.13,.14,steel);
    heli(-.04,-.69,s*.59,.23,.69,.19,steel);
    heli(-.33,.06,s*.788,.82,.59,.14,[.61,.42,.21],1);
    heli(0,1.46,0,7.69,.085,.26,steel,4,s*Math.PI/4);
  }
  heli(-3.84,.63,.17,.14,1.79,.1,shell,5);
  heli(1.02,-.59,0,.42,.41,.42,white,1);

  // An original spun aluminum saucer, glass bubble and a chase of lamps.
  const saucer=craft(4);
  saucer(0,-.24,0,8.52,1.67,8.52,[.063,.17,.27]);
  saucer(0,.04,0,9.24,.51,9.24,[.19,.45,.59]);
  saucer(0,.35,0,8.69,1.07,8.69,[.44,.59,.64],10);
  saucer(0,.84,0,4.88,.47,4.88,night);
  saucer(0,1.12,0,3.99,2.62,3.99,[.046,.85,.86],6);
  saucer(0,-.95,0,3.06,.67,3.06,[.13,2.1,1.06],1);
  for(let i=0;i<24;i++){
    const a=i*Math.PI/12;
    saucer(4.46*Math.cos(a),.12,4.46*Math.sin(a),.37,.28,.37,
      i%3?[.12,2.16,1.53]:[2.62,.65,.063],7,a);
  }
  // Last in the batch so the translucent light falls over the street.
  for(const id of [3,4]){
    const add=craft(id), color=id===3?[.88,.83,.62]:[.121,1.,.72];
    add(0,0,0,1,1,1,color,8);
    add(0,0,0,1,1,1,color,9);
  }
  const shader={
    uniforms:{...surface.uniforms,skyTime:{value:0},visit:{value:-1},passTime:{value:0},passSide:{value:0}},
    transparent:true,
    vertexShader:`
      attribute vec4 livery;
      attribute vec3 profile;
      uniform float skyTime,visit,zoom,storm,blizzard,passTime,passSide;
      varying vec3 colorAir;
      varying float opacity,mode;
      varying vec3 localPos;
      vec2 turn(vec2 p,float a){
        return mat2(cos(a),sin(a),-sin(a),cos(a))*p;
      }
      void main(){
        float id=livery.w;
        mode=profile.x;
        float t=skyTime;
        bool jet=id<3. || id>4.5;
        opacity=1.-smoothstep(.225,.32,zoom);
        if(id<4. || jet)opacity*=(1.-.62*storm)*(1.-blizzard);
        float height,heading;
        vec2 center;
        vec3 p=(instanceMatrix*vec4(position,1.)).xyz;
        localPos=position;
        if(mode==0.)p.x+=dot(position.zy,profile.yz);
        if(jet){
          // Project high flight paths onto the ground along the camera
          // axis. The interval wraps beyond both edges even at 0.08.
          // Seconds between passes, when it is mid-picture, speed, how far up the picture, scale.
          // The two added routes pass every 66 s each: half as many flights again as 40, 51 and 63 s give.
          float period=40.,mid=5.,speed=9.6,up=21.,size=.4;
          heading=-.51;height=46.;
          if(id==1.){period=51.;mid=19.;speed=7.8;up=30.;size=.356;heading=2.09;height=49.;}
          if(id==2.){period=63.;mid=33.;speed=6.4;up=14.;size=.312;heading=-.97;height=52.;}
          if(id==5.){period=66.;mid=44.;speed=6.6;up=41.;size=.33;heading=2.62;height=55.;}
          if(id==6.){period=66.;mid=12.;speed=7.2;up=-29.;size=.37;heading=-.76;height=43.;}
          float d=(mod(t-mid+.5*period,period)-.5*period)*speed;
          center=vec2(3.66,2.66)+1.224745*height-1.414214*up+turn(vec2(d,0.),heading);
          p*=size;
        }else if(id==3.){
          float pass=passTime;
          opacity*=smoothstep(0.,2.,pass)*(1.-smoothstep(25.,28.,pass));
          height=13.7+.26*sin(t*1.72);
          // Down the street west of the cinema, or on every other pass up the one to the east.
          float way=passSide>.5?-1.:1.;
          heading=way*1.57+.24*sin(pass*.52);
          center=vec2((way>0.?-44.25:54.8)+1.9*sin(pass*.37),way>0.?-23.+pass*2.7:52.6-pass*2.7);
          if(mode==4.)p.xz=turn(p.xz,profile.y+t*31.);
          if(mode==5.)p.xy=turn(p.xy-instanceMatrix[3].xy,t*39.)+instanceMatrix[3].xy;
        }else{
          opacity*=step(0.,visit)*(1.-smoothstep(.159,.191,zoom));
          float approach=1.-smoothstep(0.,7.,visit);
          float exitRun=max(0.,visit-12.);
          float away=approach*127.+exitRun*exitRun*33.;
          // Always to camera right, over the eastern park. Even on
          // approach the hull and the beam stay well clear of the set.
          center=vec2(69.35,-2.1)+away*vec2(.64,-1.)+vec2(.48*sin(t*1.4),.23*cos(t));
          height=11.6+.38*sin(2.4*t)+.21*away;
          heading=t*.37;
        }
        if(opacity<.003){gl_Position=vec4(2.,2.,2.,1.);return;}
        p.xz=turn(p.xz,heading);
        colorAir=livery.rgb;
        if(mode==0. || mode==4. || mode==5.){
          vec3 n=normal;
          n.xz=turn(n.xz,heading);
          colorAir*=.29+.79*max(0.,dot(n,vec3(-.44,.87,.21)));
        }
        if(jet && mode!=2. && mode!=3.){
          float gray=dot(colorAir,vec3(.21,.72,.07));
          colorAir=mix(mix(colorAir,vec3(gray),.21),vec3(.13,.2,.32),.19);
        }
        if(mode==2.)colorAir*=(jet?.026:.21)+1.44*smoothstep(.04,.8,sin(5.2*t+id));
        if(mode==3.)colorAir*=.02+2.7*smoothstep(.89,.99,cos(t*4.8+id));
        if(mode==7.)colorAir*=.42+1.32*smoothstep(-.4,.91,cos(3.*profile.y-t*4.));
        if(mode==8. || mode==9.){
          bool police=id==3.;
          vec2 target=police?vec2((passSide>.5?54.8:-44.25)-center.x,(passSide>.5?-1.:1.)*(3.8+5.4*sin(t*.93))):vec2(0.);
          vec2 source=police?turn(vec2(1.02,0.),heading):vec2(0.);
          float radius=police?1.84:2.86;
          float floorY=police?.11:.26;
          if(!police)opacity*=smoothstep(6.6,7.5,visit)*(1.-smoothstep(11.45,12.,visit));
          if(mode==8.){
            // Narrow the upper ring to the emitter. The underside is
            // hidden just under the small oval of light at street level.
            float h=position.y+.5;
            vec2 radial=position.xz/max(.01,length(position.xz));
            localPos.x=dot(radial,normalize(vec2(1.224745)+(target-source)/height));
            localPos.z=police?1.:0.;
            p.xz=mix(target,source,h)+radial*mix(radius,.08,h);
            p.y=mix(floorY-height,police?-.59:-1.,h);
          }else{
            p.xz=target+position.xz*radius*2.4;
            p.y=floorY-height+position.y*.06;
          }
        }
        gl_Position=projectionMatrix*modelViewMatrix*vec4(p+vec3(center.x,height,center.y),1.);
        // Keep the overlay in clip space even during the pull-out.
        if(jet)gl_Position.z=0.;
      }`,
    fragmentShader:`
      varying vec3 colorAir,localPos;
      varying float opacity,mode;
      void main(){
        float a=opacity;
        vec3 c=colorAir;
        if(mode==8.){
          float h=localPos.y+.5;
          if(localPos.z>.5)a*=(.012+.046*h)*smoothstep(.15,1.,localPos.x);
          else a*=(.063+.21*h)*smoothstep(-.05,.86,localPos.x);
        }
        if(mode==9.)a*=.63*(1.-smoothstep(.03,.49,length(localPos.xz)));
        if(mode==6.){
          float pane=length(localPos.xz);
          c*=.23+.82*smoothstep(.04,.44,localPos.y);
          c+=vec3(.39,.92,1.)*(1.-smoothstep(.0,.19,length(localPos.xz-vec2(-.18,.11))));
          c+=vec3(.12,.48,.56)*smoothstep(.412,.49,pane);
        }
        if(mode==10.){
          float ring=length(localPos.xz);
          float gleam=abs(dot(localPos.xz,vec2(.81,.59)));
          c*=.41+.61*smoothstep(.29,.442,ring)+.45*exp(-19.*gleam);
          c*=.59+.41*smoothstep(.0,.023,abs(ring-.376));
        }
        if(mode==11.){
          c*=.43+.64*smoothstep(-.15,.42,localPos.y);
          c*=1.-.52*(1.-smoothstep(.018,.074,abs(localPos.y-.045)));
        }
        if(a<.003)discard;
        gl_FragColor=vec4(c,a);
      }`
  };
  // Keep the low beams depth-tested against the street. Draw high traffic
  // last in the city, without reading or writing depth, before snowfall.
  function batch(name,instances,depth){
    const g=shape(faces),paint=[],kind=[];
    const mat=new T.ShaderMaterial({...shader,depthTest:depth,depthWrite:depth});
    const mesh=new T.InstancedMesh(g,mat,instances.length);
    instances.forEach(([m,color,params],i)=>{
      mesh.setMatrixAt(i,m);
      paint.push(...color);
      kind.push(...params);
    });
    g.setAttribute('livery',new T.InstancedBufferAttribute(new Float32Array(paint),4));
    g.setAttribute('profile',new T.InstancedBufferAttribute(new Float32Array(kind),3));
    mesh.frustumCulled=false;
    mesh.renderOrder=depth?11:12;
    mesh.name=name;
    return mesh;
  }
  return [batch('Air traffic',parts,true),batch('Airliners',jets,false)];
}

// 48 small tiles on one mipmapped sheet. Draw once at preload. The room's
// live film posters change with the schedule and may contain cast photos.
function signAtlas(){
  const sheet=document.createElement('canvas');
  sheet.width=1024;sheet.height=768;
  const g=sheet.getContext('2d');
  const ink='#0b1628', paper='#fff1d2';
  function rect(color,x,y,w,h){g.fillStyle=color;g.fillRect(x,y,w,h);}
  function disc(color,x,y,r){
    g.fillStyle=color;g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.fill();
  }
  function poly(color,...p){
    g.fillStyle=color;g.beginPath();g.moveTo(p[0],p[1]);
    for(let i=2;i<p.length;i+=2)g.lineTo(p[i],p[i+1]);
    g.closePath();g.fill();
  }
  function label(text,x,y,w,h,color=paper){
    g.fillStyle=color;g.font='900 60px Arial';
    g.textBaseline='middle';g.textAlign='center';
    g.save();g.translate(x,y);g.scale(w/g.measureText(text).width,h/44);
    g.fillText(text,0,2);g.restore();
  }
  function tile(id,bg,draw){
    g.save();g.translate((id%8)*128,Math.floor(id/8)*128);
    g.beginPath();g.rect(0,0,128,128);g.clip();
    rect(bg,0,0,128,128);draw();g.restore();
  }
  const streets=['Frost St','Pine St','7 Ave','Park Av','Lake St','Oak St','11 St','West Av'];
  streets.forEach((s,i)=>tile(i,'#087454',()=>{
    rect('#7ac9a3',3,6,122,116);rect('#006842',5,10,118,108);
    label(s,64,61,92,53,'#bfecd6');
  }));
  tile(8,'#f21813',()=>{
    g.strokeStyle=paper;g.lineWidth=5;g.beginPath();
    for(let i=0;i<8;i++){
      const a=i*Math.PI/4+Math.PI/8;
      g.lineTo(64+61*Math.sin(a),64+61*Math.cos(a));
    }
    g.closePath();g.stroke();label('STOP',64,63,94,34);
  });
  tile(9,ink,()=>{
    poly(paper,5,30,95,30,95,6,125,64,95,122,95,98,5,98);
    label('ONE WAY',52,61,84,38,ink);
  });
  tile(10,paper,()=>{
    rect('#13569b',8,8,112,81);label('P',64,48,55,59);label('2 HR',64,107,93,15,ink);
  });
  tile(11,'#ffb334',()=>{
    disc(ink,68,31,9);rect(ink,57,45,19,37);
    poly(ink,58,66,79,76,87,101,77,101,66,83,49,102,39,98);
    poly(ink,41,57,60,44,74,45,94,69,85,72,65,56,40,68);
  });
  const colors=['#ff7041','#60e4cb','#ffbc48','#ff79bb','#ff443c','#85caff','#ffdca1','#91e383'];
  ['CAFE','ICE','INN','BOWL','EAT','SKI','BAR','TEA'].forEach((word,i)=>{
    const color=colors[i];
    tile(12+i,ink,()=>{
      rect(color,4,3,120,122);rect(ink,11,6,106,116);
      const h=107/word.length;
      [...word].forEach((c,j)=>label(c,64,9+h*(j+.5),57,h*.65,color));
    });
    tile(20+i,ink,()=>{
      rect(color,4,6,120,6);rect(color,4,116,120,6);
      label(['DINER','ARCADE','BAKERY','VINYL','PIZZA','SKATES','OPEN','MARKET'][i],64,62,104,60,color);
    });
  });
  // Bold, two-tone illustrations that survive a 40-pixel billboard.
  const ads=[
    ['SKI','ALL DAY','#164471','#5aded6'],['100%','ORANGE','#b82736','#ffbc35'],
    ['DINK','DONK','#213962','#62caff'],['BOWL','TIL 2','#722751','#ff8eb2'],
    ['NIGHT','SKIING','#075261','#5af2b8'],['HOT','COFFEE','#78271b','#ff9745'],
    ['FILMS','ALL WEEK','#372862','#f99064'],['TUNE','IN','#25416b','#f4bd63'],
    ['SNOW','BY RAIL','#344273','#f8927e'],['2 FOR 1','CITRUS','#126258','#ffd54d'],
    ['11 PM','MOVIES','#982844','#ffd489'],['DINKWAVE','SOUND','#162c40','#6dcad9']
  ];
  ads.forEach(([title,sub,bg,color],i)=>{
    tile(28+i,bg,()=>{
      if(i===5){
        poly('#ae492d',0,0,113,0,41,128,0,128);
        disc(color,94,64,26);disc(bg,94,64,17);
        rect(paper,67,36,32,63);rect(color,63,102,47,5);
        for(const x of [72,82,92])rect(color,x,9,3,18);
        label(title,33,49,53,35);label(sub,33,84,48,18,color);
        return;
      }
      if(i===7 || i===10){
        disc(color,117,6,41);disc(bg,125,-14,36);
        poly(color,0,94,34,128,0,128);
        label(title,56,48,89,47);label(sub,76,93,66,21,color);
        return;
      }
      if(i===11){
        for(let x=0;x<128;x+=6){
          const h=12+26*Math.abs(Math.sin(x*.14));
          rect('#206979',x,64-h,3,2*h);
        }
        label(title,64,49,99,51);label(sub,64,97,71,20,color);
        return;
      }
      rect(color,0,114,128,14);
      g.save();g.translate(32,61);g.scale(1,1.8);
      disc(color,0,0,26);
      if(i%4===0){
        poly(ink,-34,23,-7,-13,0,-6,9,-18,33,23);
        poly(paper,-3,-2,9,-18,19,-2,9,-7);
      }else if(i%4===1){
        disc(paper,0,0,20);disc(color,0,0,17);
        for(let j=0;j<4;j++){rect(paper,-19,-1,38,2);g.rotate(Math.PI/4);}
        poly('#68aa57',2,-22,13,-31,27,-29,18,-22);
      }else if(i%4===2){
        rect(ink,-21,-14,42,28);poly(paper,-6,-10,11,0,-6,10);
        for(let x=-19;x<20;x+=7)for(const y of [-12,9])rect(color,x,y,4,3);
      }else{
        disc(ink,0,0,19);disc(color,0,0,8);disc(paper,0,0,3);
        rect(paper,9,-12,4,15);disc(paper,7,3,4);
      }
      g.restore();
      label(title,92,44,61,35);label(sub,92,84,59,22,color);
    });
    if(i<8)tile(40+i,bg,()=>{
      disc(color,64,48,40);poly(ink,0,85,49,32,83,69,107,48,128,85);
      label(title,64,105,107,22);
    });
  });
  const map=new T.CanvasTexture(sheet);
  map.colorSpace=T.SRGBColorSpace;
  map.generateMipmaps=true;
  map.minFilter=T.LinearMipmapLinearFilter;
  map.anisotropy=4;
  return map;
}

// Single instanced draw for street blades, shop neon and outdoor advertising.
// Centre signs on the visible +Z or +X face and keep the backs unlit.
function signage(boxes,extras,surface){
  const plates=[];
  const solid=(x,z,y,w,d,h,k=12)=>extras.push([x-w/2,z-d/2,x+w/2,z+d/2,y+h,0,y,false,k]);
  function plate(x,z,y,w,h,side,id,gain,depth=.084){
    const matrix=new T.Matrix4();
    if(side)matrix.set(0,0,depth,0, 0,h,0,0, -w,0,0,0, 0,0,0,1);
    else matrix.makeScale(w,h,depth);
    plates.push([matrix.setPosition(x,y+h/2,z),id,gain]);
  }
  function corner(x,z,i,j,sign){
    solid(x,z,.12,.093,.093,2.77);
    plate(x,z+.075,2.39,2.19,.53,false,i,.77);
    plate(x+.075,z,1.84,2.03,.5,true,j,.74);
    const small=sign===9;
    plate(x+.08,z+.08,small?1.24:.84,small?1.45:.95,small?.49:.95,i%2===0,sign,.73);
  }
  function shelter(x,z,id){
    solid(x,z,.14,3.54,.12,1.95,37);
    solid(x,z+.59,2.09,3.96,1.56,.19,14);
    solid(x-.53,z+.33,.52,1.96,.6,.16);
    solid(x-1.69,z+1,.12,.089,.089,2);
    solid(x+1.69,z+.58,.12,.14,1.19,2);
    plate(x+1.79,z+.58,.27,1.02,1.69,true,40+id,.79);
    solid(x-.45,z+.98,2,2.22,.13,.09,39);
  }
  function rooftop(x,z,y,w,side,id,digital=false){
    const h=w*(digital?.53:.43);
    for(const s of [-1,1]){
      const u=x+(side?0:s*w*.37), v=z+(side?s*w*.37:0);
      solid(u,v,y,.16,.16,1.37);
      solid(u+(side?.19:0),v+(side?0:.19),y+.86,side?.53:.51,side?.51:.53,.19);
      solid(u+(side?.35:0),v+(side?0:.35),y+1.05,.26,.26,.085,39);
    }
    plate(x,z,y+1.04,w,h,side,28+id,digital?.94:.61,.22);
    solid(x,z,y+1.04+h,side?.27:w+.09,side?w+.09:.27,.083,14);
  }
  // Individually placed boards along the two approaches and the avenue.
  const sites=[[-82,6,0],[-51,-22,4],[-39,-44,1],[-22,-45,2],[-50,28,5],
    [-32,50,8],[5,50,7],[61,-21,10],[77,-21,9],[-22,-67,6],[61,-31,3]];
  const hash=(x,z)=>{
    const n=Math.imul(Math.round(x*101),73856093)^Math.imul(Math.round(z*71),19349663);
    return (n^(n>>>16))>>>0;
  };
  for(const [x,z,r,b,h,,base,,k] of boxes){
    const u=(x+r)/2, v=(z+b)/2, w=r-x, d=b-z;
    if(Math.abs(u-v)>210 || Math.abs(u+v)>237)continue;
    const seed=hash(x,z);
    if(k===25){
      const cross=Math.round((r+17.5)/28), row=Math.round((b+17.5)/22);
      corner(r-.5,b-.52,(row+12)%4,4+(cross+12)%4,[8,9,8,11][seed%4]);
      if(seed%3!==0){
        solid(x+w*.29,b-.41,.12,.082,.082,1.92);
        plate(x+w*.29,b-.34,1.12,.62,.92,false,10,.52);
      }
    }
    if(k===42 && b>-42 && b<-41 && x<2 && r>2)
      rooftop(1.4,b-.6,h,7.3,false,11,true);
    if(base!==0 || w<3.6 || d<3.1)continue;
    if(k===2 && h>3.5){
      const ad=sites.find(([a,f])=>a>x && a<r && f>z && f<b);
      if(ad){
        const id=ad[2],side=id===4 || id===3 || id===5;
        const digital=id===2;
        rooftop(side?r-.49:u,side?v:b-.49,h,(side?d:w)*(digital?1.02:.84),side,id,digital);
      }else if(seed%5===1 && h>4.1){
        plate(u,b+.055,h*.27,w*.8,Math.min(h*.56,w*.43),false,28+seed%12,.36,.065);
      }
    }
    if((k===1 || k===2) && seed%4===2 && w>4.5 && d>4.5){
      solid(u,z+d*.68,h,w*.55,1.32,.37,43);
    }
    if(k!==1 || h<1.38 || (Math.abs(u-5)<18 && Math.abs(v-5)<18))continue;
    const brand=(seed>>>4)%8;
    if(seed%4===0){
      const y=Math.min(1.34,h*.6);
      plate(u,b+.092,y,Math.min(w*.8,4.1),Math.min(.78,h-y),false,20+brand,.83,.16);
    }else if(seed%4===1){
      const tall=Math.min(2.42,h*.87);
      solid(r-.41,b+.42,h-.14,.13,.95,.1);
      plate(r-.41,b+.61,h-tall+.42,.94,tall,true,12+brand,.93,.21);
    }
  }
  // Street corners visible even in the middle of the pullback.
  solid(-14.55,10.06,.12,.08,.08,2.1);
  plate(-14.55,10.13,1.16,.71,1.02,false,10,.63);
  corner(24.47,10.08,1,6,9);
  corner(24.52,32.47,2,6,11);
  corner(24.52,-14.5,3,6,8);
  shelter(-10.7,-18.54,1);
  shelter(13.45,-41.65,4);
  shelter(42,9.82,3);
  shelter(-37.45,9.82,7);

  plate(18.9,-41.53,.39,7.4,1.92,false,33,.82,.16);
  plate(-18.38,-9.6,.69,3.56,1.5,true,34,.64,.18);

  const g=new T.BoxGeometry();
  const mat=new T.ShaderMaterial({
    uniforms:{...surface.uniforms,sheet:{value:signAtlas()}},
    vertexShader:`
      attribute vec2 printInfo;
      varying vec2 art;
      uniform float clock;
      varying float elevation;
      varying vec3 panel,side;
      void main(){
        art=printInfo;
        // A brief, shallow dip on a handful of old projecting shop signs.
        if(art.x>=12. && art.x<20. && mod(float(gl_InstanceID),7.)==0.){
          float phase=mod(clock+float(gl_InstanceID)*1.71,13.);
          art.y*=1.-.39*(1.-smoothstep(.0,.075,min(abs(phase-.22),abs(phase-.48))));
        }
        panel=position+.5;
        side=normal;
        gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.);
        elevation=gl_Position.y;
      }`,
    fragmentShader:cityAir+`
      uniform sampler2D sheet;
      uniform float reveal;
      varying vec2 art;
      varying vec3 panel,side;
      void main(){
        float id=art.x;
        vec2 st=panel.xy;
        vec2 q=abs(st-.5);
        if(id==8. && q.x+q.y>.71)discard;
        if(id==11. && q.x+q.y>.5)discard;
        vec3 c=side.y>.5?vec3(.09,.145,.258):vec3(.008,.015,.029);
        if(side.z>.5){
          vec2 cell=vec2(mod(id,8.),5.-floor(id/8.));
          // Remove the close-up sharpening bias before lettering gets subpixel.
          vec3 poster=texture2D(sheet,(cell+.024+.952*st)/vec2(8.,6.),mix(.65,-.42,streetDetail)).rgb;
          c=poster*art.y;
          if(id>=28. && id<40.){
            // Edge rails, the two uplights and a faint raster on LED boards.
            if(art.y>.9)c*=.91+.09*cos(st.y*101.);
            else{
              vec2 beam=vec2((q.x-.37)*3.,st.y);
              c*=.64+.92*exp2(-3.1*dot(beam,beam));
            }
            if(q.x>.481 || q.y>.456)c=vec3(.011,.018,.036);
          }
          if(id>=12.)c=signLight(c);
          // At the far stop keep the physical boards, lose the tiny glyphs.
          vec3 backing=id<8.?vec3(.006,.042,.032):vec3(.014,.023,.042);
          c=mix(backing,c,streetDetail*(1.-.43*blizzard));
        }
        gl_FragColor=vec4(air(c)*mix(.025,1.,reveal),1.);
      }`
  });
  const mesh=new T.InstancedMesh(g,mat,plates.length);
  const info=new Float32Array(2*plates.length);
  plates.forEach(([m,id,gain],i)=>{
    mesh.setMatrixAt(i,m);
    info[i*2]=id;info[i*2+1]=gain;
  });
  g.setAttribute('printInfo',new T.InstancedBufferAttribute(info,2));
  mesh.name='Street signs';
  return mesh;
}

// Refit the approved downtown envelopes after the seeded lot and equipment
// pass. Keep each podium, its street setbacks and the other blocks' seeds.
function skyline(plans,extras){
  for(const {type,podium,levels,vents,beacons} of plans){
    const [left,back,right,front,base]=podium;
    const [x,z,r,b]=levels[0];
    const height=base+(levels.at(-1)[4]-base)*[.86,1.22,1.08,.76,.82,.96,1.07][type];
    const w=Math.min(right-left-.7,(r-x)*[.94,.76,1.35,1.14,1.13,.91,.93][type]);
    const d=Math.min(front-back-.7,(b-z)*[.9,.68,.66,1.05,1,.95,1.15][type]);
    const cx=T.MathUtils.clamp((x+r)/2,left+w/2+.3,right-w/2-.3);
    const cz=T.MathUtils.clamp((z+b)/2,back+d/2+.3,front-d/2-.3);
    function block(a,f,y,width,depth,top,kind,target){
      const shape=[a-width/2,f-depth/2,a+width/2,f+depth/2,top,0,y,false,kind];
      if(target)Object.assign(target,shape);
      else extras.push(shape);
    }
    const cap=(y,width,depth,h,k)=>block(cx,cz,y,width,depth,y+h,k);
    podium[8]=42;
    const shoulder=base+(height-base)*[.73,.35,.87,.82,.58,.9,.68][type];
    const taper=[.73,.87,.95,.77,.71,.93,.84][type];
    const stepped=levels.length>1;
    block(cx,cz,base,w,d,stepped?shoulder:height,30+type,levels[0]);
    let a=w,f=d;
    if(stepped){
      a*=taper; f*=taper;
      block(cx,cz,shoulder,a,f,height,30+type,levels[1]);
      if(type===4 || type===0)cap(shoulder-.19,w+.11,d+.11,.18,37);
    }
    let top=height;
    if(type===0){ // copper hip roof and a lantern
      cap(top,a+.2,f+.2,.19,39);
      cap(top+.19,a,f,2.85,38);
      top+=3.04;
      cap(top,.68,.68,.7,39); top+=.7;
    }else if(type===1 || type===4){ // radio mast or terraced stone crown
      cap(top,a*.76,f*.76,1.14,37);
      cap(top+1.14,a*.76,f*.76,.25,type===1?40:39);
      cap(top+1.39,a*.51,f*.51,.92,37);
      top+=2.31;
    }else if(type===3){ // timber tank on a raised steel frame
      for(const i of [-1,1])for(const j of [-1,1])
        block(cx+i*.69,cz+j*.69,top,.16,.16,top+1.32,12);
      cap(top+1.26,2.1,2.1,1.94,41);
      cap(top+3.2,2.36,2.36,.74,38);
      top+=3.94;
    }else{
      cap(top-.23,a+.08,f+.08,.22,type===5?39:40);
      cap(top,a*.44,f*.52,type===2?.62:1.04,14);
      top+=type===2?.62:1.04;
    }
    if(type===0 || type===1 || type===6){
      const mast=type===1?4.6:1.8;
      cap(top,.18,.18,mast,12); top+=mast;
    }
    // Move the original housings to the service ledge or up to the penthouse.
    vents.forEach((v,i)=>{
      const high=type===0 || a<4.2 || f<4.2;
      const y=high?base:height;
      const u=high?left+.52:cx-a*.37;
      const q=high?back+1.2+i*1.1:cz+f*(.36-.18*i);
      block(u,q,y,.64,.67,y+.29+.19*(i%2),14,v);
    });
    beacons.forEach((v,i)=>{
      if(i===0)block(cx,cz,top,.22,.22,top+.28,20,v);
      else block(cx+w*.44,cz+d*.44,shoulder,.18,.18,shoulder+.22,20,v);
    });
  }
}

// One transparent draw. Draw the shell first so the fittings can fade
// against solid snow without showing through into the lobby.
function cinemaRoof(surface,lights){
  const parts=[];
  function part(id,x,z,y,w,d,h){parts.push([id,x,z,y,w,d,h]);}
  const deck=3.45, rear=3.565;
  part(0,6.32,4.24,3.13,13.8,9.64,.32);
  part(1,13.07,4.24,.015,.15,9.55,3.13); // exposed east return
  part(7,6.56,8.96,1.58,13.06,.12,1.56); // transoms above the existing doors
  part(8,5.5,-4.97,.12,19.1,9.36,rear-.12);
  part(2,6.5,1.75,deck+1.07,3.37,1.79,.115);
  part(9,6.5,1.75,deck,3.17,1.59,1.07); // booth and twin projection ports
  part(3,6.87,4.7,deck,4.24,1.94,.27); // lantern
  part(4,1.84,3.56,deck,2.52,1.27,.55);
  part(4,1.84,1.96,deck,2.52,1.27,.68);
  part(5,2.24,6.43,deck,1.46,1.16,.19); // access hatch
  for(const z of [2.26,3.08,6.86]){
    part(2,11.31,z,deck+.49,.55,.55,.12);
    part(6,11.31,z,deck,.39,.39,.49);
  }
  for(const z of [8.94,-.42])part(2,6.32,z,deck,13.8,.24,.17);
  for(const x of [13.1,-.46])part(2,x,4.26,deck,.24,9.12,.17);
  // Match the clipped multiplex behind the sign, leaving the original
  // spotlights, sign feet and sleigh clear of the mechanical plant.
  // The retained windrows reach 3.54. Stop the near coping at the
  // cutaway corners so the original neon lettering clears the snow.
  for(const x of [-1.76,1.33])part(4,x,-6.8,rear,2.48,1.3,.65);
  part(4,12.76,-4.65,rear,2.48,1.3,.65);
  part(2,5.5,-9.55,rear,19.1,.2,.13);
  part(2,-2.315,-.39,rear,3.47,.2,.13);
  part(2,14.135,-.39,rear,1.83,.2,.13);
  for(const x of [-3.95,14.95])part(2,x,-4.97,rear,.2,8.96,.13);
  // (the cataclysm takes the house's mains here too: dark windows and bulbs, red light under the lantern)
  const {quake,quakePower,quakeRed}=lights.uniforms;
  const geo=new T.BoxGeometry(), mat=new T.ShaderMaterial({
    uniforms:{...surface.uniforms,quake,quakePower,quakeRed},transparent:true,depthWrite:true,
    vertexShader:`
      attribute float detail;
      varying vec3 site,face,st;
      varying float kind,elevation;
      void main(){
        vec3 p=(instanceMatrix*vec4(position,1.)).xyz;
        site=p;
        face=normal;
        st=position+.5;
        kind=detail;
        gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);
        elevation=gl_Position.y;
      }`,
    fragmentShader:wovenRelief+cityAir+livingRooms+`
      varying vec3 site,face,st;
      varying float kind;
      uniform float zoom,clock,quake,quakeRed;
      uniform vec4 quakePower;
      const float trimGain=1.2;
      float line(float d,float w){return 1.-smoothstep(w-.035,w+.035,abs(d));}
      float falloff(vec2 p,vec2 span){
        vec2 delta=max(abs(p)-span,0.);
        return exp2(-4.*dot(delta,delta));
      }
      vec3 brickWall(float x,float y,float end,float px){
        float row=floor(y/.166);
        vec2 brick=vec2(x*2.35+.5*mod(row,2.),y/.166);
        vec2 mortar=abs(fract(brick)-.5);
        vec3 wall=vec3(.11,.031,.018)*(.66+.56*snowHash(floor(brick)));
        wall+=vec3(.04,.03,.021)*smoothstep(.392,.493,max(mortar.x,mortar.y));
        wall*=.64+.36*face.z;
        // Cold reflected light on wet brick, below the warm window layer.
        wall=mix(wall,wall*vec3(.17,.48,.78)+vec3(.004,.012,.029),blizzard);
        // Two independent rows share the live room, curtain and blind cells.
        vec2 bay=vec2(x/1.53,(y-.03)/1.44);
        vec2 uv=fract(bay),d=abs(uv-.5);
        float seed=snowHash(floor(bay)+vec2(12.,7.));
        float pane=max(d.x-.316,d.y-.296);
        float opening=1.-smoothstep(-.032,.032,pane);
        wall*=.32+.68*smoothstep(.015,.097,pane);
        wall+=vec3(.127,.103,.08)*line(uv.y-.148,.047)*line(d.x,.392);
        vec3 room=roomLight((uv-.5)/.61+.5,seed,clock,px);
        float frame=max(line(d.x,.024),line(uv.y-.651,.028));
        float glow=bay.y<1.?.43:seed<.25?.023:.24;
        room*=glow*(.59+.69*seed)*(1.-.84*frame)*(1.-.5*blizzard);
        float mains=quake>0.?quakePower.y:1.;
        vec3 c=mix(wall,room*mains,opening*step(y,2.86));
        c*=smoothstep(0.,.45,end)*(.37+.63*smoothstep(0.,.58,y));
        c+=mains*amber*(trimGain*.59*line(y-1.446,.053)+.098*line(y-.22,.13))*(1.-.56*blizzard);
        return c;
      }
      void main(){
        float fittings=1.-smoothstep(.39,.40,zoom);
        bool shell=kind==0. || kind==1. || kind==7. || kind==8.;
        float opacity=shell?1.-smoothstep(.40,.42,zoom):fittings;
        // Walkers are depth-tested after this draw. Ease in depth coverage
        // during the faint leading part of the dissolve so they don't blink
        // out behind a nearly invisible roof. Preserve mean blended color.
        if(opacity<.14){
          float coverage=sqrt(opacity/.14);
          float noise=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
          if(noise>=coverage)discard;
          opacity/=coverage;
        }
        vec2 p=site.xz;
        vec3 warm=vec3(1.,.43,.133)*(1.-.52*blizzard),lantern=warm;
        if(quake>0.){warm*=quakePower.y;lantern=warm+vec3(.62,.030,.020)*quakeRed;}
        vec3 snow=vec3(.078,.121,.24)*(.68+.39*snowNoise(p*.82)+.18*snowNoise(p*4.));
        if(blizzard>0.)snow=mix(snow,vec3(.146,.246,.487)*(.13+2.2*channels(combSpace(p))),blizzard);
        vec3 brass=vec3(.135,.057,.027);
        vec3 c=vec3(.017,.024,.044);
        float px=max(length(dFdx(site)),length(dFdy(site)));
        if(kind==9.){
          vec2 offset=vec2(abs(p.x-6.5)-.68,site.y-4.);
          float port=max(abs(offset.x)*.69,abs(offset.y));
          c=vec3(.069,.024,.021)*(.55+.45*face.z);
          if(face.z>.5){
            c*=1.-.94*line(port,.288);
            c+=warm*(1.9*line(length(offset),.126)+.24*line(port-.231,.034));
          }else if(face.x>.5){
            c*=1.-.86*line(st.z-.5,.29)*line(fract(st.y*6.)-.5,.24);
          }
          c+=brass*line(st.y-.135,.054);
        }else if(kind==8. && face.y>.5){
          vec2 sides=vec2(9.35,4.48)-abs(p-vec2(5.5,-4.97));
          float d=min(sides.x,sides.y);
          c=snow*(.43+.58*smoothstep(.03,.54,d)+.25*line(d-.57,.21));
          vec3 bare=c;
          c*=1.-.73*falloff(vec2(abs(p.x+.215)-1.545,p.y+6.8),vec2(1.23,.64));
          c*=1.-.73*falloff(p-vec2(12.76,-4.65),vec2(1.23,.64));
          c*=1.-.54*line(p.y+6.8,.054)*step(p.x,12.76);
          c=mix(bare,c,fittings);
        }else if(kind<.5){
          if(face.y>.5){
            vec2 sides=vec2(6.65,4.58)-abs(p-vec2(6.32,4.24));
            float d=min(sides.x,sides.y);
            float drift=snowNoise(p*1.6);
            c=snow*(.49+.51*smoothstep(.0,.47,d)+.47*line(d-.36-.26*drift,.2));
            vec3 bare=c;
            c*=1.-.83*falloff(p-vec2(1.88,2.73),vec2(1.21,1.36));
            c*=1.-.65*falloff(p-vec2(2.24,6.43),vec2(.73,.58));
            c*=1.-.77*falloff(p-vec2(6.5,1.75),vec2(1.59,.8));
            c*=1.-.65*line(p.x-11.31,.064)*step(2.25,p.y)*step(p.y,6.86);
            c*=1.-.51*line(p.y-1.96,.052)*step(1.8,p.x)*step(p.x,11.31);
            c+=warm*.15*falloff((p-vec2(6.87,4.7))*.55,vec2(1.04,.4));
            c=mix(bare,c,fittings);
            c+=warm*.069*exp2(-2.*abs(p.y-8.92));
            c+=vec3(.035,.14,.181)*falloff((p-vec2(8.,-.44))*.68,vec2(2.78,0.));
          }else{
            float along=face.x>.5?p.y:p.x;
            c=brass+warm*trimGain*(.12+.78*line(st.y-.64,.12)+1.32*line(fract(along*4.)-.5,.19));
          }
        }else if(kind<1.5 || kind>6.5){
          float along=face.x>.5?site.z+(kind==8.?9.67:.47):site.x;
          float end=face.x>.5?(kind==8.?-.29:9.02)-site.z:(kind==8.?15.05:13.09)-site.x;
          c=brickWall(along,site.y,end,px);
          if(kind==8.)c*=.6;
        }else if(kind<2.5){
          c=face.y>.5?snow*1.44:mix(brass*.46,snow,smoothstep(.35,.83,st.y));
        }else if(kind<3.5){
          float bar=max(line(fract(st.x*7.)-.5,.086),line(st.z-.5,.037));
          vec2 d=min(st.xz,1.-st.xz)*vec2(4.24,1.94);
          float edge=min(d.x,d.y);
          c=face.y>.5?mix(lantern*(1.68-.45*st.z)*(1.-.88*bar),snow,line(edge,.146)):brass*.53;
        }else if(kind<4.5){
          vec2 q=vec2(fract(st.x*2.)-.5,st.z-.5);
          float r=length(q);
          c=face.y>.5?snow*(.96-.9*line(r,.38)+.49*line(r,.102)+.25*line(r-.29,.028)):
             vec3(.024,.043,.075)*(.74+.37*cos(st.y*23.)+.47*face.z);
        }else if(kind<5.5 && face.y>.5){
          vec2 d=abs(st.xz-.5);
          c=snow*(.39+.65*line(max(d.x,d.y)-.42,.054));
        }
        // Keep the cornice and booth below the neon in the whiteout.
        if(kind==9. || (kind==0. && face.y<.5))c*=1.-.52*blizzard;
        if(kind==3.)c*=1.-.24*blizzard;
        gl_FragColor=vec4(air(c),opacity);
      }`
  });
  const mesh=new T.InstancedMesh(geo,mat,parts.length), matrix=new T.Matrix4();
  const ids=new Float32Array(parts.length);
  parts.forEach(([id,x,z,y,w,d,h],i)=>{
    mesh.setMatrixAt(i,matrix.makeScale(w,h,d).setPosition(x,y+h/2,z));
    ids[i]=id;
  });
  geo.setAttribute('detail',new T.InstancedBufferAttribute(ids,1));
  mesh.name='Cinema roof';
  mesh.renderOrder=10;
  return mesh;
}

// One soft contact per footprint. Depth clips the center and any part
// crossing a taller neighbor. No shadow map or screen-space pass.
function contacts(boxes,surface) {
  const feet=[];
  for(const [x,z,r,b,,color,base,,k] of boxes){
    const building=k===1 || k===2 || k===4 || k===5 || k===24 || k===42;
    const vent=k===14 && base>0 && ((!color && r-x<1.38 && b-z<1.38) || (r-x>2 && b-z>2));
    if(!building && !vent && k!==43 && k!==46 && !(k>=30 && k<=36))continue;
    const pad=building?.91:.52;
    feet.push([(x+r)/2,base || .12,(z+b)/2,r-x,b-z,pad]);
  }
  const g=new T.PlaneGeometry(), mat=new T.ShaderMaterial({
    transparent:true,depthWrite:false,uniforms:surface.uniforms,
    vertexShader:`
      attribute float margin;
      varying vec2 point,halfSize;
      void main(){
        vec2 span=vec2(instanceMatrix[0].x,instanceMatrix[2].z);
        point=position.xy*span/margin;
        halfSize=span*.5/margin-1.;
        vec4 p=instanceMatrix*vec4(position.x,0.,-position.y,1.);
        gl_Position=projectionMatrix*modelViewMatrix*p;
      }`,
    fragmentShader:`
      varying vec2 point,halfSize;
      uniform float reveal;
      void main(){
        float d=length(max(abs(point)-halfSize,vec2(0.)));
        gl_FragColor=vec4(.001,.002,.006,.79*reveal*(1.-smoothstep(-.13,1.,d)));
      }`
  });
  const mesh=new T.InstancedMesh(g,mat,feet.length),matrix=new T.Matrix4();
  const margins=new Float32Array(feet.length);
  feet.forEach(([x,y,z,w,d,pad],i)=>{
    mesh.setMatrixAt(i,matrix.makeScale(w+2*pad,1,d+2*pad).setPosition(x,y+.012,z));
    margins[i]=pad;
  });
  g.setAttribute('margin',new T.InstancedBufferAttribute(margins,1));
  mesh.name='Building contacts';
  return mesh;
}

// Use the actual sidewalk bounds so the plow turns at each intersection.
// Keep this detail in the existing opaque draw and off the layout RNG.
function dressCurbs(boxes,extras){
  const place=(x,z,w,d,y,h,k)=>extras.push([x-w/2,z-d/2,x+w/2,z+d/2,y+h,0,y,false,k]);
  const fade=T.MathUtils.smoothstep;
  function bank(start,end,line,alongX){
    const count=Math.ceil((end-start)/.99),step=(end-start)/count;
    for(let i=0;i<count;i++){
      const t=start+step*(i+.5);
      const offset=line+.05*Math.sin(13*t+line);
      const x=alongX?t:offset,z=alongX?offset:t;
      const gap=Math.hypot(Math.max(0,Math.abs(x-5)-22),Math.max(0,Math.abs(z-9)-25));
      // Same final thirds as neighborhood(), measured from the sidewalk
      // corners. Let each pile shrink into the curb rather than cut it off.
      const taperX=fade(x,-43,-34.5)*(1-fade(x,45.6,54.1));
      const taperZ=fade(z,-35.85,-29.73)*(1-fade(z,48.5,55));
      const amount=taperX*taperZ*(1-fade(gap,0,32));
      if(amount<.04)continue;
      const height=(.24+.085*Math.sin(t*2.7)+.059*Math.sin(23*t+line))*amount;
      const width=(.57+.12*Math.sin(4*t+line))*amount;
      place(x,z,alongX?step*1.23:width,alongX?width:step*1.23,.015,height+.052,48);
    }
  }
  for(const [x,z,r,b,,,,,kind] of boxes){
    if(kind!==25 || x>54.1 || r< -43 || z>55 || b< -35.85)continue;
    for(const line of [x,r])bank(z+.32,b-.44,line,false);
    for(const line of [z,b])bank(x+.32,r-.44,line,true);
  }
  // The set's last sculpted piles end inside its asphalt boundaries.
  for(const z of [10.6,13.5]){
    bank(-14.72,-10.07,z,true);
    bank(20.36,24.62,z,true);
  }
  for(const x of [-15,25]){
    bank(-14.64,10.22,x,false);
    bank(13.83,32.64,x,false);
  }
  for(const z of [-15,33])bank(-14.68,24.62,z,true);

  // Short runs of warm bulbs drape from post to post on the near walks.
  for(const [left,right,z,posts] of [[-30.25,-18.07,13.87,0],[-14.39,-10.7,14.18,2],
                                     [20.8,24.39,14.18,2],[29.17,41.35,13.87,1]]){
    for(const x of [left,right].slice(0,posts)){
      place(x,z,.087,.087,.08,1.63,12);
      place(x,z,.21,.21,1.71,.24,13);
      place(x,z,.28,.28,1.95,.064,14);
    }
    const count=Math.round((right-left)/.29);
    for(let j=1;j<count;j++){
      const f=j/count;
      place(left+f*(right-left),z,.072,.072,1.59-1.24*f*(1-f),.096,49);
    }
  }
}

async function district(lights,pause) {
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
  // Quiet bus-stop street. Its wet wheel tracks now run on the asphalt
  // itself, rather than overlapping strips at either end of the GLB.
  box(-260,-260,260,260,-.05,road,-.3);
  const asphalt = .0133195864; // Walk_doors-3-asphalt, p63
  for (const [left,right] of [[-260,-12],[23,260]]) {
    box(left,-260,right,10.6,.055,road);
    box(left,13.5,right,260,.055,road);
    box(left,10.6,right,13.5,asphalt,road,-.05);
  }
  // Two blocks back, a wider avenue separates the tower lots from the shops.
  box(-260,-40.65,260,-35.85,.068,0x343b4f,.055);
  for (let x=-250;x<250;x+=3.1)
    box(x,-38.34,x+1.65,-38.16,.086,0xe6b870,.068);
  box(-12,-260,23,-1,.055,road);
  box(-12,16.35,23,260,.055,road);

  const roadCount=boxes.length;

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

  const plans=[], towerByLevel=new Map();
  function downtown(x,z,r,b,random,plaza,i,j) {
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
      const start=boxes.length;
      const style=random();
      if (style<.35) {
        const shoulder=base+(h-base)*.6;
        box(u,v,u+width,v+depth,shoulder,tint,base);
        box(u+.35,v+.45,u+width*.73,v+depth-.8,h+1.4,tint,shoulder);
      } else {
        box(u,v,u+width,v+depth,h,tint,base);
        if (style<.68) box(u+.8,v+.8,u+width-.8,v+depth-.8,h+1.55,tint,h);
      }
      const plan={type:(70+i*2+k+(-j-2)*4)%7,podium:boxes[start-1],
        levels:boxes.slice(start),vents:[],beacons:[]};
      plans.push(plan);
      for(const level of plan.levels)towerByLevel.set(level,plan);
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
      const count=Math.max(1,Math.round((right-left)/pitch));
      // Stagger the short passages on opposite sides of the block. Keep
      // the same number of homes and the same random draws for nearby lots.
      const group=front?5:4, gap=row?1.32:0;
      const step=(right-left-gap*Math.floor((count-1)/group))/count;
      for (let k=0;k<count;k++) {
        const ranch=!row && !walkup && random()<.42;
        const yard=row ? .05 : walkup ? .65 : step*(ranch ? .09 : .18);
        const start=left+gap*Math.floor(k/group);
        const a=start+step*k+yard, c=start+step*(k+1)-yard;
        const inset=setback+(row?0:random()*.75);
        const depth=walkup ? 5 : row ? 4.7 : ranch ? 2.85 : 3.65;
        const f=front ? b-inset-depth : z+inset, l=f+depth;
        const h=walkup ? 3.85 : row ? 2.25+.23*Math.sin(k*2.35+z) : ranch ? 1.17 : 1.55+random()*.65;
        box(a,f,c,l,h,walkup?0x607b96:pick(walls),.16);
        if (walkup) box(a+.75,f+.8,c-1,l-.9,h+.35,0x8097ad,h);
        else roofs.push([a-.04,f-.1,c+.04,l+.1,h+(ranch ? .68 : .96),pick(tiles),h,
          ranch || k===0 || k===count-1,row?44:4]);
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
      return downtown(x,z,r,b,random,i===1 && j===-2,i,j);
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
    if(i%4===0)await pause();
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
  const extras=[];
  function post(x,z,arm=0) {
    detail(x,z,.11,.11,.12,2.34,12);
    if(arm)extras.push([x-.06,Math.min(z,z+arm),x+.06,Math.max(z,z+arm),2.46,0,2.36,false,12]);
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
        if(k===3)towerByLevel.get(entry).vents.push(boxes.at(-1));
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
    if(k===3 && h>10){
      detail(x+.26,b-.24,.18,.18,h,.26,20);
      towerByLevel.get(entry).beacons.push(boxes.at(-1));
    }
    if(color===lot && w>4 && d>4){
      for(let a=x+1.12;a<r-.7;a+=1.15)
        if(sample()<.22) detail(a,sample()<.5?z+1.21:b-1.21,.812,1.78,h,.48,18);
    }
  }
  // Park in the two snow banks, keeping clear of the junctions.
  const parked=[-95,-86,-84,-65,-59,-36,-34,-27,-7,7,9,17,38,47,63,76];
  for(const [i,x] of parked.entries()){
    detail(x,-38.25+(i%3?-1.92:1.92),1.7+.25*sample(),.77,.07,.59,16);
  }
  // Preserve the approved seeds for the original parcels and tree batches.
  await pause();
  const originalCount=boxes.length;
  skyline(plans,extras);
  const city = new T.Group(), material = blueHour(lights);
  await pause();
  const signs=signage(boxes,extras,material);
  // Append after the seeded layout and the sign survey. Reuse the same
  // opaque box draw for ledges, shade awnings and mechanical equipment.
  await pause();
  const occupied=new Map();
  for(const box of boxes){
    const level=box[6];
    if(level>0 && box[8]===14){
      if(!occupied.has(level))occupied.set(level,[]);
      occupied.get(level).push(box);
    }
  }
  for(const [x,z,r,b,h,,base,,k] of boxes){
    if(base || (k!==1 && k!==2 && k!==24) || r-x<3 || b-z<3)continue;
    const w=r-x,d=b-z,u=(x+r)/2;
    const pattern=Math.abs(Math.round(x*37+z*13));
    const lip=pattern%3===0?.085:.155;
    // Vary the exposed parapet face without moving its snow line or
    // changing the attachment height of the roof equipment and signs.
    const parapet=.11+.05*(pattern%5);
    extras.push([x-lip,z-lip,r+lip,b+lip,h-.035,0,h-.035-parapet,false,45]);
    if(k===1 && pattern%3===1 && h>1.8){
      extras.push([u-w*.33,b-.02,u+w*.33,b+.54,1.12,0,.94,false,47]);
    }
    if(w>5 && d>4.5 && pattern%5<3){
      // Leave the forward half free for clerestories and advertising.
      const across=pattern%3!==0 || d<7;
      const dx=across?1.08:.54,dz=across?.54:1.08;
      const f=z+d*(.24+.022*(pattern%6));
      for(const sign of [1,-1]){
        const a=u+sign*w*(pattern%2?.18:-.18);
        if(occupied.get(h)?.some(([l,t,r,b])=>l<a+dx+.2 && r>a-dx-.2 && t<f+dz+.2 && b>f-dz-.2))continue;
        extras.push([a-dx,f-dz,a+dx,f+dz,h+.49,0,h,false,46]);
        break;
      }
    }
  }
  dressCurbs(boxes,extras);
  boxes.push(...extras);

  // Retire the 2 x 7 x 5 road overlays without rerolling parcel finishes.
  for(let i=0;i<70;i++)sample();
  const matrix = new T.Matrix4();
  for (const [name,g,instances] of [['Blocks',new T.BoxGeometry(),boxes],['Gables',gable(),roofs],['Firs',fir(),trees],['Bare trees',bareTree(),branches]]) {
    await pause();
    const mesh = new T.InstancedMesh(g,material,instances.length);
    const styles=new Float32Array(instances.length*2);
    let front=0,back=instances.length;
    instances.forEach(([x,z,r,b,top,color,base,turned,kind],i) => {
      // Rotate the ridge a quarter turn while keeping the same footprint.
      if (turned) matrix.set(0,0,r-x,0, 0,top-base,0,0, z-b,0,0,0, 0,0,0,1);
      else matrix.makeScale(r-x,top-base,b-z);
      // Draw sidewalks and streets after their occluders, deepest slab
      // last. Keep each seeded finish paired with its original transform.
      const ground=instances===boxes && (i<roadCount || color===curb);
      const slot=ground?--back:front++;
      mesh.setMatrixAt(slot,matrix.setPosition((x+r)/2,(top+base)/2,(z+b)/2));
      styles[slot*2]=kind??(instances===trees?11:4);
      styles[slot*2+1]=(instances===boxes && i>=originalCount) ? .5 : sample();
    });
    g.setAttribute('finish',new T.InstancedBufferAttribute(styles,2));
    mesh.name = name;
    city.add(mesh);
  }
  await pause();
  city.add(streetLife(boxes,material));
  city.add(signs);
  await pause();
  city.add(contacts(boxes,material));
  city.add(cinemaRoof(material,lights));
  await pause();
  city.add(...airTraffic(material));
  city.name = 'City blocks';
  return city;
}

// The lobby air leaves the cutaway clear. Close it as the camera backs
// out, using the existing resolved depth to separate roof, wall and road.
// One local quad behind the flakes, in display space like the lobby air.
function cinemaAir(live,zoom){
  const mesh=new T.Mesh(new T.PlaneGeometry(1,1),new T.ShaderMaterial({
    uniforms:{...live,zoom},transparent:true,depthWrite:false,depthTest:false,
    vertexShader:`
      void main(){
        // Ground intercept of the isometric rays through the parcel,
        // including the high edge behind the sign.
        vec2 q=vec2(-16.,23.)+vec2(40.,-39.)*uv;
        gl_Position=projectionMatrix*viewMatrix*vec4(q.x,0.,q.y,1.);
        gl_Position.z=0.;
      }`,
    fragmentShader:wovenRelief+`
      uniform highp sampler2D roomDepth;
      uniform mat4 worldFromClip;
      uniform vec4 weights;
      uniform float blizzard,zoom;
      void main(){
        vec2 uv=gl_FragCoord.xy/vec2(textureSize(roomDepth,0));
        float depth=texelFetch(roomDepth,ivec2(gl_FragCoord.xy),0).r;
        vec4 world=worldFromClip*vec4(vec3(uv,depth)*2.-1.,1.);
        vec3 p=world.xyz/world.w;
        // The rear cap covers several depth layers in the GLB. Follow
        // the projected outline, including where a layer has no depth.
        vec2 q=p.xz-1.224745*p.y;
        float closed=1.-smoothstep(.40,.42,zoom);
        vec2 rear=abs(q+1.224745*3.29-vec2(5.5,-4.97))-vec2(9.4,4.36);
        float powder=(1.-closed)*(1.-smoothstep(-.55,.14,max(rear.x,rear.y)));
        vec2 gap=abs(p.xz-vec2(5.5,6.2))-vec2(17.5,15.8);
        float parcel=1.-smoothstep(0.,1.4,max(gap.x,gap.y));
        parcel=max(parcel,powder);
        if(parcel<=0.)discard;
        float pull=1.-smoothstep(.35,.60,zoom);
        float storm=max(0.,weights.w-blizzard);
        // Echo the lobby's projected cutaway so its original fog and
        // this fill add up across the reveal, even through the roof fade.
        float back=-min(q.x,q.y)-1.224745*3.4;
        float sides=max(q.x-q.y-13.1,q.y-q.x-9.08);
        float front=max(q.x-13.1,q.y-9.08);
        float open=1.-smoothstep(-.44,.55,max(max(back,sides),front));
        vec3 tint=vec3(.094,.16,.265);
        float fog=blizzard*(.08+.40*open*closed)+storm*.11;
        // Preserve the original sign face and reduce the glare at the doors.
        if(p.y>3.55 && abs(p.z+.81)<.31)fog=blizzard*.18+storm*.07;
        float door=smoothstep(-.3,.3,p.x)*(1.-smoothstep(12.9,13.3,p.x))*
                   (1.-smoothstep(.72,1.52,abs(p.z-9.08)));
        fog=mix(fog,blizzard*.39+storm*.18,door);
        // The retained GLB shops have much darker powder than the City
        // roofs. Drift across their tops, leaving the vents and sills.
        // Use the baked snow heights. Screen derivatives across vents or
        // thin windows would turn the wall into alternating 2px patches.
        float cap=0.;
        if(p.z>16.4 && p.x> -2.1 && p.x<14.1)cap=p.x<3.2?1.23:p.x<8.1?1.35:1.45;
        if(p.z<9.2 && p.z>-.92){
          if(p.x<-.56 && p.x> -7.6)cap=p.x< -5.?1.29:3.19;
          if(p.x>14.9 && p.x<22.1)cap=p.x<17.8?.78:2.60;
        }
        // No ground coat inside the open lobby on the way to the roof.
        float outside=smoothstep(-.05,.25,max(max(-p.x,p.x-13.1),p.z-9.08));
        float ground=(1.-smoothstep(.13,.34,p.y))*(1.-door)*outside;
        float roof=0.;
        if(cap>0.){
          roof=smoothstep(-.15,-.02,p.y-cap)*(1.-smoothstep(.19,.42,p.y-cap));
          fog+=.26*blizzard+.17*storm;
          tint=vec3(.145,.213,.326);
        }
        // Keep the neon clear where it projects over that roof.
        if(p.y<3.55 || abs(p.z+.81)>.31)roof=max(roof,powder);
        ground*=1.-powder;
        if(ground+roof>0.){
          float drift=snowNoise(p.xz*vec2(1.7,3.8));
          float road=1.-smoothstep(1.31,1.66,abs(p.z-12.05));
          vec3 bed=ground>0.?mix(vec3(.46,.54,.67),vec3(.404,.481,.61),road):vec3(.411,.491,.625);
          float cover=ground*(.71-.23*road)*blizzard+roof*(.68*blizzard+.57*storm);
          float alpha=fog+cover*(1.-fog);
          tint=mix(tint,bed*(.87+.26*drift),cover/max(.001,alpha));
          fog=alpha;
        }
        gl_FragColor=vec4(tint,parcel*pull*fog);
      }`
  }));
  mesh.name='Cinema air';
  mesh.frustumCulled=false;
  mesh.renderOrder=-2;
  return mesh;
}

// The lobby's physical snow is local to the set. Extend it in the same
// depth-tested pass, sharing its integrated clocks, gain and preset fades.
function extendSnow(layer,city,live){
  const surface=city.children[0].material;
  const count=36000;
  const g=new T.InstancedBufferGeometry().copy(new T.PlaneGeometry(1,1));
  // Two banks of blowing snow share the flake draw in Blizzard. One is
  // low enough that buildings occlude it, the other catches the roofs.
  g.instanceCount=count+2;
  const gain={value:1}, flow={value:new T.Vector2()};
  const mat=new T.ShaderMaterial({
    uniforms:{...live,gain,flow,zoom:surface.uniforms.zoom},transparent:true,depthWrite:false,
    vertexShader:`
      uniform vec4 weights;
      uniform float gain,blizzard,gust,pixels,zoom;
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
        // Keep a continuous curtain across the closed roof as the local
        // streaks shrink. Reuse the district flakes and their wind clock.
        away=mix(away,1.,.83*blizzard*(1.-smoothstep(.35,.44,zoom)));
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
  const air=cinemaAir(live,surface.uniforms.zoom);
  flakes.add(air);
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
    air.visible=z<.60 && live.weights.value.w>0;
    live.gain.value*=T.MathUtils.smoothstep(z,.02,.78)*.83+.17;
    try{return draw();}finally{live.gain.value=gain.value;}
  };
}

// The merged room exposes drawSnow but keeps its weather scene private.
// Locate that layer only on the first city snow draw. Retain the live
// material inputs and the same scene, with no second settings listener.
function bindWeather(room,city){
  const snow=room.drawSnow, renderer=room.renderer;
  let sync,layer,snowScene,preparing=false;
  room.drawSnow=()=>{
    if(!city.visible)return snow();
    if(sync)return sync(room.camera,snow);
    const render=renderer.render;
    renderer.render=function(scene,camera){
      const live=scene.getObjectByName('Snowfall')?.material.uniforms;
      if(!live)return render.call(this,scene,camera);
      sync=extendSnow(scene,city,live);
      layer=scene.getObjectByName('City snowfall');
      snowScene=scene;
      if(!preparing)return sync(camera,()=>render.call(this,scene,camera));
    };
    try{snow();}finally{renderer.render=render;}
  };
  const step=() => {if(layer)layer.visible=city.visible;};
  // Discover the weather scene without painting over the live frame. Compile before the first pull
  // (Blizzard switch-on went to 85 ms with job 101's flakes and job 102's cinema air, 21 Dec 2026).
  step.warm=() => {
    if(sync)return;
    const was=city.visible;
    city.visible=true;
    preparing=true;
    try{room.drawSnow();}finally{preparing=false;city.visible=was;step();}
    // Parts such as the cinema air only draw when the camera is out and it snows: compile them hidden too.
    if(!layer||!snowScene)return;
    const hidden=[];
    layer.traverse(o=>{if(!o.visible){hidden.push(o);o.visible=true;}});
    // Compile for the screen and for the room's HDR target (room.warm), since the post pass may draw it into either.
    let screen;
    try{screen=renderer.compileAsync(snowScene,room.camera);}
    finally{for(const o of hidden)o.visible=false;step();}
    return screen.then(()=>room.warm?.(snowScene,room.camera,layer));
  };
  return step;
}

// Count time in City view only. If a visit comes due in a close shot,
// wait until the eastern park is in frame before starting the approach.
function skyClock(city,force){
  const mesh=city.getObjectByName('Air traffic'),jets=city.getObjectByName('Airliners');
  const u=mesh.material.uniforms;
  const interval=()=>600+Math.random()*300;
  let last,wait=force?0:interval();
  return (on,zoom,t)=>{
    const dt=on && last!==undefined?Math.max(0,(t-last)*.001):0;
    last=on?t:undefined;
    jets.visible=on && zoom<.32 && u.blizzard.value<1;
    mesh.visible=on && zoom<.32;
    if(!on)return;
    u.skyTime.value+=dt;
    // A helicopter pass every 62 s (it was 93), by turns west and east of the cinema.
    u.passTime.value=(u.skyTime.value+7)%62;
    u.passSide.value=Math.floor((u.skyTime.value+7)/62)%2;
    if(u.visit.value<0){
      wait-=dt;
      if(wait<=0 && zoom<=.16)u.visit.value=0;
    }else{
      u.visit.value+=dt;
      if(u.visit.value>=14.5){
        u.visit.value=-1;
        wait=force?2:interval();
      }
    }
    if(u.visit.value<0 && (!jets.visible || u.passTime.value>=28))mesh.visible=false;
  };
}

export async function mountCity(room,pause=()=>{}) {
  if(!room.lights || room.lobbyRoot.getObjectByName('City blocks'))return;
  const city = await district(room.lights,pause);
  await pause();
  const skyStep=skyClock(city,new URLSearchParams(location.search).get('ufo')==='1');
  const roof = city.getObjectByName('Cinema roof');
  city.visible = false;
  room.lobbyRoot.add(city);
  const u=city.children[0].material.uniforms;
  room.renderer.initTexture(city.getObjectByName('Street signs').material.uniforms.sheet.value);
  // The preload path mounts before the lobby connects its windows. On a
  // lazy mount the same atlas may already be resident. Never load a copy.
  let panes;
  function windowsAdded({child}){
    if(child?.name!=='LivingWindows')return;
    room.lobbyRoot.removeEventListener('childadded',windowsAdded);
    panes=child.material.uniforms.atlas.value;
    warmPanes();
  }
  function warmPanes(){
    if(!panes?.image)return;
    room.renderer.initTexture(panes);
    u.panes.value=panes;
    u.hasPanes.value=true;
    panes=null;
  }
  room.lobbyRoot.addEventListener('childadded',windowsAdded);
  windowsAdded({child:room.lobbyRoot.getObjectByName('LivingWindows')});
  const draw = room.draw, sync=bindWeather(room,city);
  room.warmCitySnow=sync.warm;
  // The flight rig adds Cloud shell after splitting the static indices.
  // Build our separate cut over successive frames from those final buffers.
  // An early pull can still finish immediately, even before the split.
  let swap, cutting, shell=room.lobbyRoot.getObjectByName('Cloud shell');
  if(!shell)room.lobbyRoot.addEventListener('childadded',function ready({child}){
    if(child.name!=='Cloud shell')return;
    room.lobbyRoot.removeEventListener('childadded',ready);
    shell=child;
    swap=cutting=null;
  });
  room.draw = (cam,scale,t) => {
    if(panes)warmPanes();
    const on = cam.z < .995 && !room.controls.manual && (!room.flight ||
      (room.flight.part === 'lobby' && !room.flight.direction));
    city.visible = on;
    skyStep(on,cam.z,t);
    roof.visible = on && cam.z<.42;
    sync();
    if(!swap && (shell || on)){
      cutting ??= backdrop(room.lobbyRoot);
      const until=performance.now()+1;
      do {
        const step=cutting.next();
        if(step.done){swap=step.value;cutting=null;break;}
      } while(on || performance.now()<until);
    }
    far.value=on?1-T.MathUtils.smoothstep(cam.z,.30,.62):0;
    if(!on)return draw(cam,scale,t);
    city.userData.zoom=cam.z;
    u.clock.value=t*.001;
    u.zoom.value=cam.z;
    // The camera eases toward .08. Finish the fade as it rounds to .080.
    u.streetDetail.value=T.MathUtils.smoothstep(cam.z,.0805,.10);
    u.reveal.value=T.MathUtils.smoothstep(1-cam.z,0,.26);
    const sky=shell;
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
