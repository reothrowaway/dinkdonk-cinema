import * as T from 'three';
import {livingWindows} from './three-windows.js';
import {quakeUniforms,quakeShader} from './three-cataclysm.js';

// Only the linked winter lobby has these fixtures. Keep the simulation's
// original clocks and switches, including spontaneous dips and dance beats.
const levels={subtle:1,clear:2,strong:3};
const groups=['MarqueeBulbs','JukeboxPink','JukeboxTeal','TVScreen',
  'ClawChase0','ClawChase1','ClawChase2','ClawChase3','MarqueeBoard'];
export function circuit(mesh){
  for(let o=mesh;o;o=o.parent){
    const id=groups.indexOf(o.name);
    if(id>=0)return id+1;
  }
  return 0;
}

// A depth-tested shaft from each B95 lens. The sweep lies in the original
// camera's right/up basis. Only the scattering cross section faces the eye.
function searchlight(root,x,y,z,length){
  const axis=new T.Vector3(),width=new T.Vector3(),eye=new T.Vector3();
  const mat=new T.ShaderMaterial({
    transparent:true,blending:T.AdditiveBlending,depthWrite:false,side:T.DoubleSide,
    uniforms:{axis:{value:axis},width:{value:width}},
    vertexShader:`
      uniform vec3 axis,width;
      varying vec2 st;
      void main(){
        st=uv;
        vec3 p=axis*uv.y+width*position.x*mix(.12,1.,uv.y);
        gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);
      }`,
    fragmentShader:`
      varying vec2 st;
      void main(){
        float s=1.-smoothstep(.18,.5,abs(st.x-.5));
        float a=(1.-st.y)*mix(.50,.18,smoothstep(0.,.65,st.y));
        gl_FragColor=vec4(.59,.76,1.,a*s);
      }`
  });
  mat.forceSinglePass=true;
  const beam=new T.Mesh(new T.PlaneGeometry(1,1),mat);
  beam.name='Searchlight';beam.position.set(x,y,z);
  beam.frustumCulled=false;root.add(beam);
  return (angle,camera)=>{
    const a=angle*Math.PI/180,r=Math.sin(a)*Math.SQRT1_2,u=Math.cos(a);
    axis.set(r-.35355339*u,.8660254*u,-r-.35355339*u).multiplyScalar(length/84.852814);
    beam.getWorldPosition(eye);eye.subVectors(camera.position,eye);
    width.crossVectors(axis,eye).setLength(Math.SQRT2);
  };
}

// Recover the actual 36 x 30 paths from build_pass10_final.emote and
// build_pass10_draft6. The atlas merges both circuits with the face and
// loses portions of the thin cores. Keep each bend lit through the joint.
function roofEmote(root,split,raised,quakePower){
  for(const name of ['Static','Glass'])root.getObjectByName(name)?.traverse(o=>{
    if(o.isMesh&&o.visible&&/^doors-2[345]-/.test(o.material.name))
      split(o,null,null,(x,y,z)=>x>3.81&&x<5.4&&y>4.24&&y<5.61&&z>-.606&&z<-.53);
  });
  const yellow=[8,5.1,.24],green=[1.05,7.,1.62],white=[6,7,5],dark=[.009,.014,.01],
    lips=[5,.84,.09],gold=[10,5.15,.42];
  const paths=[[
    [yellow,.023,[8,15],[11,10],[15,3],[17,5],[19,10],[22,13],[25,15],[8,15]],
    [yellow,.022,[1,29],[1,24],[4,23],[5,25],[13,25],[22,25],[23,29]],
    [green,.021,[4,23],[5,20],[7,17],[9,15],[14,15],[15,17],[18,18],[20,17],[22,18],[25,17],[26,20],[24,24],[22,25],[16,25],[10,25],[6,24]],
    [white,.016,[14.6,15.5],[18,15.7],[20,16.4],[19.5,18.1],[17.2,18.2],[15.5,17.4]],
    [white,.016,[20.5,15.7],[24.7,15.6],[25.2,17.3],[23.3,18.6],[21.2,18.0]],
    [dark,.020,[18.2,17.3],[18.4,18.2]],
    [dark,.020,[23.3,17.6],[23.3,18.6]],
    [lips,.019,[14,21],[16.6,20.5],[19.8,20.6],[22,21.5],[19.4,22.2],[16.5,21.9],[14,21]],
    [green,.011,[12,23],[16,23.5],[21.5,23.1]],
  ],[
    [green,.015,[24.6,24.5],[27,28.4],[30,28.9],[32.3,26.2]],
    [green,.015,[31.5,25],[33,24.4],[34,25.3],[33.4,27],[32.1,27.1]],
    [gold,.014,[32.8,26],[32.3,29.2]],
    [gold,.014,[30.6,29.4],[31.4,28.8],[33,29],[33.7,29.8],[34,31.9],[34.7,32.3],[30,32.1],[30.7,31.4],[30.6,29.4]],
    [gold,.014,[32.5,32.2],[32.5,33.2]],
  ],[
    [green,.015,[24.6,24.5],[26,26],[28,24],[28,19],[26.8,17.4]],
    [green,.015,[25.8,18.2],[27,17],[28.2,17.3],[28.2,19],[26.8,19.6]],
    [gold,.014,[27.7,18],[28.6,12.7]],
    [gold,.014,[26.2,10],[27.6,8.6],[29.6,8.8],[30.6,10.3],[30,12.8],[31,13.3],[26.5,13],[27,12.4],[26.2,10]],
    [gold,.014,[28.5,13.1],[28.5,14]],
    [gold,.014,[24.2,7],[23.1,5]],
    [gold,.014,[32.1,8],[33.8,6.5]],
  ]];
  const positions=[],colors=[],indices=[];
  const joint=new T.SphereGeometry(1,8,6),rod=new T.CylinderGeometry(1,1,1,8,1,true);
  const point=new T.Vector3(),axis=new T.Vector3(0,1,0),turn=new T.Quaternion();
  function append(g,center,r,h,color,circuit){
    const start=positions.length/3,attr=g.attributes.position,scale=new T.Vector3(r,h,r);
    for(let i=0;i<attr.count;i++){
      point.fromBufferAttribute(attr,i).multiply(scale).applyQuaternion(turn).add(center);
      positions.push(point.x,point.y,point.z);
      colors.push(...color,circuit);
    }
    for(const i of g.index.array)indices.push(start+i);
  }
  paths.forEach((lines,circuit)=>{
    for(const [color,radius,...line] of lines){
      const r=radius*.82;
      let a;
      const z=color===dark?-.51:color===white?-.53:-.554;
      for(const [x,y] of line){
        const b=new T.Vector3(3.8+.045*x,(325+(30-y)*94/30)/Math.sqrt(5400),z);
        turn.identity();
        append(joint,b,r,r,color,circuit);
        if(a){
          turn.setFromUnitVectors(axis,b.clone().sub(a).normalize());
          append(rod,a.clone().lerp(b,.5),r,b.distanceTo(a),color,circuit);
        }
        a=b;
      }
    }
  });
  const g=new T.BufferGeometry();
  g.setAttribute('position',new T.Float32BufferAttribute(positions,3));
  g.setAttribute('tube',new T.Float32BufferAttribute(colors,4));
  g.setIndex(indices);
  const mesh=new T.Mesh(g,new T.ShaderMaterial({
    uniforms:{raised,quakePower},
    vertexShader:`attribute vec4 tube;
      uniform float raised;
      uniform vec4 quakePower;
      varying vec4 power;
      void main(){
        // without current (cataclysm) every tube is dead glass: nothing switches between the two arms
        float on=(tube.w==0.?1.:tube.w==1.?1.-raised:raised)*step(.06,quakePower.x);
        power=vec4(mix(vec3(.012,.018,.021),tube.rgb,on),1.+on);
        gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
      }`,
    fragmentShader:`varying vec4 power;
      void main(){gl_FragColor=power;}`
  }));
  mesh.name='RoofEmote';root.add(mesh);
}

export function lobbyLights(root,q,art){
  const night=Object.hasOwn(levels,q.get('night'))?q.get('night'):'clear';
  const loop=q.get('loop')!=='0',fps=art.fps||24;
  const windows=new Float32Array(6),posters=new Float32Array(3).fill(-1);
  const bulbs=new Float32Array(4),claw=new Float32Array(4).fill(1);
  const props=new T.Vector3(1,1,1),dips=new T.Vector2();
  const rimSpill=new T.Vector2();
  const uniforms={rimSpill:{value:rimSpill},parallelView:{value:1},
    motorists:{value:new Float32Array(32)},signals:{value:new Float32Array(16)},motorCount:{value:0},
    nightLevel:{value:levels[night]},windows:{value:windows},posters:{value:posters},
    bulbs:{value:bulbs},claw:{value:claw},props:{value:props},dips:{value:dips},raised:{value:0},...quakeUniforms()};
  const sky=q.get('sky')!=='0';
  let left,right;
  function mount(split){
    roofEmote(root,split,uniforms.raised,uniforms.quakePower);
    // B95 predates the deep winter parapet. Lift the buried rigs and
    // shafts together, keeping their original x/z and relative aim.
    const rigs=new T.Group();
    rigs.name='RoofLamps';rigs.position.y=1.38;
    root.getObjectByName('HouseLights')?.traverse(o=>{
      if(!o.isMesh)return;
      // D3's flat lampshades sat in front of the glass, covering the
      // right-hand west column and the smoker. Leave the mullions intact.
      split(o,null,null,(x,h,z)=>
        (Math.abs(x+2)<.071&&Math.abs(z-8.768)<.0001&&h>1.11&&h<2.73)||
        (Math.abs(z-5.9)<.071&&Math.abs(x-22.068)<.0001&&h>2.25&&h<2.37));
      split(o,rigs,'LampPart',(x,h,z)=>
        Math.min(Math.abs(x-.62),Math.abs(x-2.45))<.108&&h>2.335&&h<2.61&&z>-.222&&z<.012);
    });
    root.add(rigs);
    left=sky&&searchlight(rigs,.629,2.5804,-.0955,360);
    right=sky&&searchlight(rigs,2.4392,2.5802,-.0956,390);
  }
  let page,curve,neighborhood,loops=[],switches=[];
  function connect(state,ease){
    page=state;curve=ease;
    if(state.lifeOn)neighborhood=livingWindows(root,q,state,windows);
    loops=state.loops.filter(l=>/^poster_bulbs_\d+_chase$/.test(l.p.name));
    switches=state.overlays.filter(o=>o.dip);
  }
  function sweep(t){
    return curve(1-Math.abs(1-t%2));
  }
  function update(ms,camera){
    if(camera)uniforms.parallelView.value=camera.projectionMatrix.elements[15];
    const phase=loop?Math.floor(ms*fps/1000)%48:0;
    uniforms.raised.value=Math.floor(phase/12)%2;
    for(let i=0;i<4;i++)bulbs[i]=.675+.325*Math.cos(phase*Math.PI/24-i*Math.PI/2);
    // The full four-phase mean never changes. Weight the nearest socket
    // twice and each neighbor once, one return per side of the entrance.
    const westMean=(bulbs[3]+2*bulbs[0]+bulbs[1])*.25;
    const eastMean=(bulbs[0]+2*bulbs[1]+bulbs[2])*.25;
    rimSpill.set(1+.56*(westMean-.675),1+.56*(eastMean-.675));
    if(!page)return;
    const a=page.lights;
    props.set(a.tube_pink??1,a.tube_teal??1,a.tv_glow??1);
    for(let i=0;i<4;i++)claw[i]=a['chase_'+i]??1;
    for(const l of loops)posters[Number(l.p.name.split('_')[2])-1]=l.off?-1:l.frame;
    for(const o of switches){
      const dt=Math.max(0,ms-o.at),layer=o.layers[0];
      o.alpha=page.dipKeys.findLast(k=>k[0]<=dt/950)?.[1]||0;
      if(layer.name==='neon_pink_off')dips.x=o.alpha;
      else dips.y=o.alpha;
    }
    neighborhood?.(camera);
    if(sky){
      left(-58+36*sweep(ms/13000),camera);
      right(19+36*sweep((ms+5000)/16000),camera);
    }
  }
  update(0);
  return {night,uniforms,mount,connect,update};
}

export const nightShader=`
 ${quakeShader}
 uniform float nightLevel,fixture,parallelView;
 uniform vec2 rimSpill;
 float canopyReturn(float x){
   return mix(rimSpill.x,rimSpill.y,smoothstep(7.5,11.5,x));
 }
 uniform sampler2D practicals;
 vec3 poolAt(vec2 texel){
   vec3 e=textureLod(practicals,texel/1024.,0.).rgb;
   return 4.*e*e;
 }
 // Cycles receivers. World dimensions and texel margins match p72/bake.py.
 float footprint(vec2 p,vec2 c,vec2 halfSize,float radius){
   vec2 d=max(abs(p-c)-halfSize,vec2(0.));
   return exp(-dot(d,d)/(radius*radius));
 }
 vec3 localLight(vec3 p,vec3 albedo,vec3 base){
   float x=p.x,y=p.y,z=p.z;
   if(x<0.||x>13.||z<0.||z>9.02||y>3.18)return base;
   // Keep pale plaster and wood honey colored in the lobby.
   float neutral=smoothstep(.15,.55,min(albedo.r,min(albedo.g,albedo.b)));
   base*=mix(vec3(1.),vec3(1.08,1.018,.93),neutral);
   vec3 surface=base;
   if(y<.37){
     vec3 pool=poolAt(8.+60.*p.xz);
     if(z>7.5)pool*=mix(1.,canopyReturn(x),smoothstep(7.5,9.,z)*smoothstep(7.,8.,x)*(1.-smoothstep(11.,12.,x)));
     float low=1.-smoothstep(.06,.37,y);
     float gold=exp(-.86*dot(p.xz-vec2(10.,6.08),p.xz-vec2(10.,6.08)));
     // Let the carpet dye show through. Gifts and track take a warmer bounce.
     vec3 lit=base*.82+pool*(albedo*1.16+vec3(.029,.012,.008)+gold*vec3(.089,.035,.008));
     surface=mix(base,lit,low);
     if(y<.054){
       float shade=footprint(p.xz,vec2(8.6,4.3),vec2(3.,.30),.135)
                  +footprint(p.xz,vec2(4.1,6.70),vec2(.30,1.7),.125)
                  +footprint(p.xz,vec2(11.9,6.2),vec2(.60,.136),.155)
                  +footprint(p.xz,vec2(12.32,7.87),vec2(.35),.12)
                  +footprint(p.xz,vec2(11.93,3.62),vec2(.215,.20),.11);
       surface*=1.-.56*min(1.,shade)*(1.-smoothstep(.005,.054,y));
       vec2 jukebox=p.xz-vec2(11.96,4.24);
       surface+=vec3(.39,.003,.035)*exp(-dot(jukebox,jukebox)*6.);
     }
   }
   if(z<.42||x<.35){
     bool back=z<x;
     vec3 e=poolAt((back?vec2(8.,560.):vec2(8.,764.))+60.*vec2(back?x:z,y));
     surface=mix(surface,base*.89+e*(.71*albedo+vec3(.056,.032,.019)),1.-smoothstep(.14,.42,min(x,z)));
   }
   if(z>4.49&&z<4.77&&x>5.3&&x<11.9&&y<1.){
     vec3 e=poolAt(vec2(568.+(x-5.3)*440./6.6,766.+78.*y));
     surface+=e*(.6*albedo+.018);
   }
   if(z>8.85&&x>3.&&y<2.4){
     vec3 e=poolAt(vec2(568.+(x-3.)*44.,860.+y*130./2.4));
     float width=smoothstep(7.,8.,x)*(1.-smoothstep(11.,12.,x));
     surface+=e*(albedo*.45+.046)*mix(1.,canopyReturn(x),width);
   }
   return surface;
 }
 uniform float windows[6],posters[3],bulbs[4],claw[4];
 uniform vec3 props;
 uniform vec2 dips;
 varying vec3 site;
 float bloomMask=0.;

 // Preserve the entrance, including the snow on the illuminated marquee.
 float outdoors(vec3 p){
   float room=max(max(-p.x,p.x-13.08),max(-p.z,p.z-9.10));
   float porch=max(max(7.04-p.x,p.x-12.06),max(8.65-p.z,p.z-10.45));
   if(porch<=.03&&p.y<3.64)return 0.;
   float edge=min(room,porch);
   float apron=1.-smoothstep(.05,.87,porch);
   return max(smoothstep(.02,.31,edge)*(1.-apron),smoothstep(3.21,3.38,p.y));
 }
 vec3 nightLight(vec3 light,float zone){
   if(zone<=0.||nightLevel==0.)return light;
   float lum=dot(light,vec3(.2126,.7152,.0722));
   vec3 tint=mix(light,vec3(lum),.23*nightLevel)*pow(vec3(.69,.85,1.08),vec3(nightLevel));
   return mix(light,tint*exp2(-1.04*nightLevel),zone);
 }

 // P9 sockets run clockwise from the top left. The live sheet uses
 // 56 sockets but advances by 60 slots per 72-frame cycle.
 float poster(vec3 p){
   int id=p.x<8.?0:p.x<11.?1:2;
   float x=(p.x-(id==0?5.517:id==1?8.917:11.917))/.073;
   float y=(1.513-p.y)/.080106;
   vec2 cell=round(vec2(x,y));
   if(any(lessThan(cell,vec2(0.)))||any(greaterThan(cell,vec2(12.,16.))))return -1.;
   if(length(vec2(x,y)-cell)>.16)return -1.;
   float j;
   if(cell.y==0.)j=cell.x;
   else if(cell.x==12.)j=12.+cell.y;
   else if(cell.y==16.)j=40.-cell.x;
   else if(cell.x==0.)j=56.-cell.y;
   else return -1.;
   float frame=posters[id];
   return frame<0.?-1.:mod(j-frame*60./72.,12.)<3.?1.:.2;
 }

 #if defined(FINISH_asphalt) || defined(FINISH_walksnow)
 uniform vec4 motorists[8]; // ground position, signed half length, brake
 uniform vec2 signals[8];   // indicator and signed police flasher
 uniform int motorCount;
 float ripple(vec2 p){
   vec3 a=fract(p.xyx*vec3(.1031,.103,.0973));
   a+=dot(a,a.yzx+33.33);
   return fract((a.x+a.y)*a.z);
 }
 // Interpolate in ground space so individual stones never turn into
 // rectangular steps in the reflected lights.
 uniform mat4 projectionMatrix;
 float aggregate(vec2 p){
   vec2 i=floor(p),f=fract(p);
   f=f*f*(3.-2.*f);
   return mix(mix(ripple(i),ripple(i+vec2(1.,0.)),f.x),
              mix(ripple(i+vec2(0.,1.)),ripple(i+1.),f.x),f.y)-.5;
 }
 vec3 street(vec3 p,vec3 base){
   // Mirror the eye ray in the wet wheel tracks. Project light from
   // shop fronts, sill bulbs and canopy onto patches of broken water.
   vec3 axis=vec3(viewMatrix[0][2],viewMatrix[1][2],viewMatrix[2][2]);
   vec3 eye=mix(normalize(cameraPosition-p),axis,parallelView);
   float slope=eye.x/max(.18,eye.z);
   float z=p.z;
   vec2 st=vec2(p.x-z,p.x+z);
   float patchy=sin(5.*st.x+sin(7.*z))+sin(16.*z+2.*sin(4.*p.x));
   // The lobby's vertical projection scale is .157 at 1x. Keep the
   // original distant shimmer and resolve the pebbles as we zoom in.
   float detail=smoothstep(.18,.36,projectionMatrix[1][1]);
   float grit=ripple(floor(p.xz*vec2(16.,122.)))-.5;
   float stone=0.;
   if(detail>0.){
     vec2 q=mat2(.8,.6,-.6,.8)*p.xz;
     float coarse=aggregate(q*47.);
     float fine=aggregate(p.xz*137.);
     stone=detail*(.62*coarse+.91*fine+.59*aggregate(q*239.));
     grit=mix(grit,.86*coarse+.67*fine,detail);
   }
   float r=sin(91.*z+3.*patchy)+sin(57.*p.x+sin(39.*z));
   float wet=max(.08,.59+.07*patchy+.062*r+.32*grit);
   float u=p.x-slope*(z-10.17)+.023*r+.067*grit+.035*patchy;
   float pane=u-1.1*slope;
   float gate=smoothstep(6.88,7.53,u)*(1.-smoothstep(11.57,12.25,u));
   float shop=smoothstep(-6.3,-5.7,pane)*(1.-smoothstep(-1.3,-.88,pane));
   float bay=smoothstep(3.,3.55,pane)*(1.-smoothstep(12.6,13.,pane));
   float bulbsAt=(u-7.35)*(23./4.30);
   float gapToBulb=fract(bulbsAt+.5)-.5;
   float strand=exp(-19.*gapToBulb*gapToBulb);
   float lamp=exp(-3.9*abs(u-5.06))+exp(-4.3*abs(u+4.35));
   float sill=exp(-11.*abs(fract((pane-3.)/.83)-.5));
   float edge=exp(-.51*(z-10.6));
   float sky=exp(-1.8*abs(z-12.));
   vec3 light=vec3(.032,.054,.096)*(.48+.65*sky);
   light+=vec3(1.,.51,.19)*(.38*lamp+bay*(.051+.16*sill)+shop*(.096+.082*strand));
   light+=vec3(1.,.117,.23)*(.21*exp(-3.5*abs(pane+.43))+.14*exp(-6.*abs(pane-7.8)));
   light+=vec3(.06,.48,.65)*.45*exp(-3.2*abs(pane+2.34));
   float chase=bulbs[int(mod(round(bulbsAt),4.))];
   light+=vec3(1.,.47,.125)*gate*(.15+.18*strand*chase)*canopyReturn(u);
   float glint=smoothstep(.81,1.02,wet)*strand;
   light+=vec3(1.,.64,.35)*glint*(.56*gate+.42*shop+.09);
   // The foreground festoon is on the other side of the road. Only a
   // broad grazing return reaches the near track from its low bulbs.
   float festoon=fract((u+6.81*slope+5.8)/1.04+.5)-.5;
   light+=vec3(1.,.46,.21)*smoothstep(12.,13.55,z)*(.052+.21*exp(-23.*festoon*festoon));
   vec3 beamLight=vec3(0.);
   float shade=1.;
   for(int i=0;i<8;i++){
     if(i>=motorCount)break;
     vec4 car=motorists[i];
     vec2 q=p.xz-car.xy;
     float len=abs(car.z),w=len>1.?.418:.354;
     float d=q.x*sign(car.z);
     float side=abs(q.y);
     if(side>1.65||abs(d)>len+3.4)continue;
     // Broad underbody penumbra, tight contact at both axles.
     vec2 gap=max(abs(q)-vec2(len-.04,w),0.);
     vec2 tire=(abs(q)-vec2(len*.62,w-.03))*vec2(8.,14.);
     shade*=(1.-.98*exp(-18.*dot(gap,gap)))*(1.-.94*exp(-dot(tire,tire)));
     float a=d-len,b=-d-len;
     float cone=max(0.,a);
     float ray=(side-w*.69)/(.09+.24*cone);
     float beam=smoothstep(-.05,.33,a)*exp(-ray*ray-.72*cone*cone);
     float rear=exp(-3.8*abs(b-.09)-6.*abs(side-w*.68));
     vec2 bulbs=abs(vec2(a,b)-.06);
     vec2 contact=exp(-8.*bulbs-14.*abs(side-w*.69));
     beamLight+=vec3(1.,.69,.32)*(.95*beam+2.5*contact.x);
     beamLight+=vec3(1.,.017,.006)*(.33+1.12*car.w)*(rear+contact.y);
     beamLight+=vec3(1.,.31,.009)*signals[i].x*(contact.x+contact.y);
     beamLight+=(signals[i].y>0.?vec3(.013,.18,1.):vec3(1.,.011,.013))*
        abs(signals[i].y)*exp(-dot(q,q)*1.75);
   }
   float surface=.66;
   #ifdef FINISH_asphalt
     // Polished wet tracks follow the two wheel pairs. Keep the light
     // returns narrow in the tracks and break up the snow between them.
     float run=z+.014*sin(3.*p.x)+.009*patchy+.014*grit;
     float lane=min(abs(run-11.),abs(run-12.75));
     float track=1.-smoothstep(.082,.18,abs(lane-.32));
     float center=(run-11.96-.034*patchy)*mix(5.,10.,.5+.25*patchy);
     float shoulder=(run-11.)*10.;
     float outer=(run-12.75)*12.;
     float slush=exp(-center*center)+.46*exp(-shoulder*shoulder)+.52*exp(-outer*outer);
     float crushed=slush*(1.-track)*smoothstep(-.94,.76,patchy+.65*grit+.18*r);
     base*=mix(.45,.14,track);
     base+=crushed*(vec3(.060,.061,.071)+.18*light)*(.78+.36*grit);
     float pool=smoothstep(-.55,1.42,patchy+.22*r+.65*grit);
     wet=mix(.63*wet,.39+.36*pool+.12*grit,track);
     surface=mix(.46,.51+.48*pool,track)*(1.-.56*crushed);
     light*=vec3(1.,.86,.68);
     light+=vec3(1.,.54,.21)*(.32*lamp+.19*exp(-6.*abs(u-1.42)));
     light*=.66+.34*pool;
     // Cool the broad amber wash on the rough bands. The polished ruts
     // retain the lamp colors, as do the red and blue vehicle returns.
     float amber=smoothstep(.005,.056,light.r-light.b)*smoothstep(.0,.034,light.g-light.b);
     float stain=amber*(.81-.59*track);
     vec3 brown=vec3(1.13,.97,.82);
     light=mix(light,brown*dot(light,vec3(.27,.59,.14)),stain);
     base=mix(base,brown*dot(base,vec3(.27,.59,.14)),stain);
     // Fine dark pits and isolated wet highlights inside the same pools.
     base*=1.+.64*stone;
     surface*=1.+.34*stone+.45*smoothstep(.27,.58,stone);
     surface*=1.+(.05+.22*pool)*track+.12*pool;
     beamLight*=.73+.63*track;
   #endif
   #ifdef FINISH_walksnow
     // Dry snow banks receive spill and shadows, without a polished reflection.
     surface=.19;
   #endif
   return shade*(base+surface*wet*edge*smoothstep(.02,.45,eye.z)*light)+
          beamLight*(.22+.78*wet)*mix(.48,1.,surface);
 }
 #endif
 // Light returned from the glass lobby, entrance bulbs, shop windows
 // and two lampposts. Each source dies away independently along the curb.
 float spillAt(float delta,float spread){
   float t=delta/spread;
   return exp(-t*t);
 }
 vec3 frontage(float x,float z){
   float glass=smoothstep(2.48,3.8,x)*(1.-smoothstep(12.55,13.7,x));
   float window=.82+.18*spillAt(fract((x-3.)/.83)-.5,.28);
   float shop=spillAt(x+3.69,2.32)+.72*spillAt(x+6.05,1.14);
   float post=spillAt(x+4.35,1.17)+.77*spillAt(x-5.07,1.18);
   float porch=spillAt(x-9.48,2.17)*canopyReturn(x);
   float rim=spillAt(fract((x-7.35)*23./4.30+.5)-.5,.23);
   float sill=spillAt(z-9.18,1.73);
   return vec3(1.,.693,.441)*sill*(glass*window+.75*shop)
        + vec3(1.,.81,.55)*post*spillAt(z-10.11,1.13)
        + vec3(1.,.635,.35)*porch*(.67+.12*rim)*spillAt(z-10.14,.91);
 }
 // Sparse grains in surface coordinates. Widen subpixel crystals while
 // reducing their energy at wide, keeping them fixed through a zoom.
 float crystals(vec2 coords){
   vec2 st=coords*12.;
   vec3 k=fract(floor(st).xyx*vec3(.1031,.103,.0973));
   k+=dot(k,k.yzx+33.33);
   vec3 h=fract((k.xxy+k.yzz)*k.zyx);
   float pixel=clamp(length(fwidth(st)),.045,.52);
   vec2 d=fract(st)-.25-.5*h.xy;
   return smoothstep(.82,.99,h.z)*exp(-dot(d,d)/(.009+.32*pixel*pixel))/(1.+14.*pixel*pixel);
 }
 vec3 powderLight(vec3 p,vec3 light,vec3 n,float grain){
   // The shaded sides retain the blue sky. A broad scattering lobe
   // wraps over the top of each mound, with a tighter grazing sheen.
   float cap=smoothstep(-.28,.97,n.y-.24*n.z);
   float soft=.22+.72*cap+.10*sin(16.*p.x+19.*p.z+sin(28.*p.z));
   vec3 a=abs(n);
   vec2 plane=a.y>=max(a.x,a.z)?p.xz:(a.x>a.z?p.zy:p.xy);
   float sparkle=crystals(plane)*grain;
   return light*(soft+sparkle)+vec3(.48,.57,.81)*light.r*(.21+sparkle);
 }
 vec3 illuminate(vec3 bounce,vec3 glow){
   vec3 p=site;
   float x=p.x,y=p.y,z=p.z;
   float zone=outdoors(p);
   if(fixture==1.){
     float j=z>10.1?round((x-7.35)*23./4.30):24.+round((10.05-z)/.18);
     if(y<2.55)j+=30.;
     float level=bulbs[int(mod(j,4.))];
     float initial=mod(j,4.)==0.?1.:mod(j,4.)==2.?.35:.675;
     // Keep the baked filament response at phase zero. The other
     // groups rise and fall relative to their own baked exposure.
     glow*=level/initial;
     glow+=vec3(5.,2.4,.62)*max(0.,level-initial);
   }else if(fixture==9.){
     float along=z>10.1?(x-7.29)/4.42:(z-9.09)/1.02;
     float pane=clamp(min(along,1.-along)*14.,0.,1.)*smoothstep(.0,.08,.33-abs(y-2.555));
     glow=max(glow,vec3(1.65,1.18,.81)*(.66+.34*pane));
   }else if(fixture==2.||fixture==3.){
     bool pink=fixture==2.;
     float power=pink?props.x:props.y;
     // Both tubes are already on in the idle bake.
     if(min(props.x,props.y)<1.)glow=max(glow,pink?vec3(3.6,.17,1.2):vec3(.11,2.7,2.6))*power*power;
   }else if(fixture==4.){
     glow*=props.z;
   }else if(fixture>=5.&&fixture<=8.){
     float power=claw[int(fixture)-5];
     glow=max(glow,vec3(3.9,1.42,.3))*power*power;
   }else if(abs(z-.128)<.0105&&y<1.53&&x>5.5){
     float level=poster(p);
     if(level>=0.)glow=vec3(8.,3.55,.81)*level*level;
   }
   if(z<-.58&&z>-.663&&x>3.55&&x<12.70&&y>3.57&&y<5.90){
     // D13 perimeter. The corners belong to the following run.
     float u=round((x-3.6)*31./9.05),v=round((5.8516-y)*8./2.2318);
     vec2 d=vec2(x-3.6-u*9.05/31.,y-5.8516+v*2.2318/8.);
     if(length(d)<.034&&(v==0.||u==31.||v==8.||u==0.)){
       float j=v==0.?u:u==31.?31.+v:v==8.?70.-u:78.-v;
       float a=bulbs[int(mod(j,4.))];
       glow=vec3(9.,4.7,1.5)*a*a;
     }
   }
   if(x<0.&&z>8.69&&z<9.5){
     if(z<8.78&&x>-3.97&&x<-1.73){
       int col=int(round((x+3.70)/.85)),row=int(round((2.7353-y)/.74845));
       float dx=abs(x+3.70-float(col)*.85),dy=abs(y-2.7353+float(row)*.74845);
       int k=row==0?(col==0?3:col-1):row==1?(col==0?2:col==1?4:-1):row==2&&col==1?5:-1;
       if(dx<.256&&dy<.219&&k>=0){
         float t=windows[k];
         if(k<3){glow*=1.-t;bounce*=1.-.91*t;}
         else if(z<=8.761)glow+=t*vec3(1.65,.63,.123);
       }
     }
     if(abs(z-9.324)<.0045&&x>-.81&&x<-.10&&y>2.09&&y<2.81)
       glow=max(glow,vec3(4.4,.22,1.45));
     if(x>-.93&&z>9.11&&y>1.91&&y<3.22){
       glow*=1.-dips.x;bounce*=1.-.8*dips.x;
     }
     if(x>-4.84&&x<-2.62&&y>.58&&y<1.01){
       if(abs(z-9.025)<.001)glow=max(glow,vec3(2.4,1.5,.58));
       glow*=1.-dips.y;bounce*=1.-.8*dips.y;
     }
   }
   // Preserve the pools of warm light at the display, the street lamp
   // and the entrance. Leave the intervening pavement in blue shade.
   vec3 ambient=nightLight(bounce,zone);
   #ifdef ROAD_FLAKES
     if(z>10.62&&z<13.51&&y>.013&&y<.026){
       float top=smoothstep(.013,.024,y);
       float spark=crystals(p.xz);
       ambient+=vec3(.24,.25,.263)*(.37+.85*top+5.*spark);
       ambient+=frontage(x,z)*(.08+.27*top);
     }
   #endif
   #if defined(FINISH_asphalt) || defined(FINISH_walksnow)
     if(z>=10.59&&z<=13.51)ambient=street(p,ambient);
   #endif
   // Light returned from the sign housing onto both dark brass lips.
   if(x>7.12&&x<11.93&&z>8.91&&z<10.42&&y>2.86&&y<3.12){
     float band=exp(-19.*abs(y-2.978));
     ambient+=vec3(.39,.169,.052)*band*canopyReturn(x);
   }
   #ifdef WET_PAVING
   // Only the two rows of sidewalk slabs receive mirrored light.
   if(x>3.&&x<13.&&abs(y)<.002&&z>9.15&&z<10.5){
     // Trace the mirrored view to the glass and to the two rim rows.
     // The director lens is orthographic. Flights can blend to perspective.
     vec3 axis=vec3(viewMatrix[0][2],viewMatrix[1][2],viewMatrix[2][2]);
     vec3 eye=mix(normalize(cameraPosition-p),axis,parallelView);
     float facing=smoothstep(.04,.44,eye.z);
     float slope=eye.x/max(.12,eye.z);
     float dz=z-9.08;
     float water=sin(17.*z+3.*sin(8.*x))+cos(13.*x-9.*z+sin(28.*z));
     float grain=sin(81.*z+water*2.)*cos(47.*x-51.*z);
     float warp=.017*water+.016*grain+.012*sin(41.*z+33.*x);
     float u=x-slope*dz+warp;
     float glass=smoothstep(3.,3.2,u)*(1.-smoothstep(12.85,13.,u));
     float bay=smoothstep(8.42,8.85,u)*(1.-smoothstep(10.43,10.81,u));
     float mullion=smoothstep(.018,.12,abs(fract((u-3.)/.83+.5)-.5));
     float pane=glass*(1.-bay)*mullion;
     float line=fract(u*5.+.3)-.5;
     float sill=exp(-19.*line*line-2.85*dz)*pane;
     vec2 port=mix(x,u,.42)-vec2(9.04,10.25);
     float doors=dot(exp(-10.*port*port),vec2(1.));
     // Elongated rough reflection of the lower and upper marquee bulbs.
     float socket=(x-(z-10.1685)*slope+warp-7.35)*(23./4.30);
     float j=clamp(round(socket),0.,23.);
     float d=socket-j;
     float rim=exp(-27.*d*d-1.42*abs(z-10.16));
     float level=.64*bulbs[int(mod(j+30.,4.))]+.36*bulbs[int(mod(j,4.))];
     // Broken puddles leave a few sharply reflected cores in the soft band.
     float fleck=smoothstep(.84,1.2,grain+.24*water)*smoothstep(-.5,.9,water);
     float wet=clamp(.66+.14*water+.12*grain,.06,1.35);
     float grout=smoothstep(.018,.093,bounce.r);
     float apron=smoothstep(6.91,7.53,x)*(1.-smoothstep(11.61,12.1,x));
     float mask=facing*grout*smoothstep(9.05,9.16,z)*(1.-smoothstep(10.15,10.55,z));
     vec3 returnLight=vec3(1.,.308,.034)*(.14*pane+2.6*doors)*exp(-1.52*dz);
     returnLight+=vec3(1.,.53,.152)*(.29*sill+.31*rim*level);
     returnLight+=vec3(1.,.61,.28)*fleck*(1.28*sill+1.18*rim*level+.36*doors);
     // Water darkens the diffuse stone underneath each reflection.
     ambient*=1.-mask*apron*vec3(.67,.723,.63);
     returnLight+=vec3(.39,.038,.041)*apron*exp(-7.*abs(u-7.5));
     ambient+=mask*wet*returnLight*mix(1.,canopyReturn(x),apron);
   }
   #endif
   if(zone>0.&&z>8.5&&z<13.){
     vec3 lamp=(p-vec3(5.07,1.,10.37))*vec3(.77,.37,.87);
     vec3 shop=(p-vec3(-3.74,.35,8.85))*vec3(.73,1.35,1.26);
     float warm=.67*exp(-dot(lamp,lamp))+.76*exp(-dot(shop,shop));
     ambient=mix(ambient,bounce,warm*zone);
     if(y<.15){
       float gate=exp(-.30*(x-9.5)*(x-9.5)-.93*(z-10.)*(z-10.));
       ambient+=zone*vec3(.084,.033,.009)*gate*canopyReturn(x);
     }
   }
   #if defined(FINISH_walksnow) || defined(WET_PAVING) || defined(FINISH_asphalt)
     if(x>-8.&&x<14.&&z>8.85&&z<16.31&&y>-.025&&y<.421){
       vec3 warm=frontage(x,z);
       #ifdef FINISH_asphalt
         ambient+=warm*.052*(1.-smoothstep(10.6,11.05,z));
       #else
         if(z<10.52&&y<.038){
           // Taper individual lamp footprints before they can form stripes.
           float u=(x-3.1)/.187;
           float sill=spillAt(u-round(u),.28)*spillAt(z-9.145,.093);
           float under=spillAt(z-9.155,.24);
           float post=spillAt(x-5.07,.62)*spillAt(z-9.79,.49);
           float front=smoothstep(2.99,3.15,x)*(1.-smoothstep(12.81,13.,x));
           float glass=front*(1.-smoothstep(8.33,8.54,x)+smoothstep(10.55,10.77,x));
           float near=spillAt(x-9.55,2.3);
           float grout=smoothstep(.012,.09,bounce.r+bounce.b);
           float curb=smoothstep(9.71,10.46,z);
           vec3 light=warm*vec3(1.,.85,.61)*(.08+.058*front+.23*curb*near);
           light+=vec3(1.,.45,.115)*(glass*(under*.17+.68*sill)+.26*post);
           light+=vec3(.21,.079,.026)*near*spillAt(z-9.52,.34);
           ambient+=grout*(light+warm*crystals(p.xz)*1.7);
         }else if(z>13.64){
           float lamps=spillAt(x-4.3,.62)+spillAt(x+2.,.62)+spillAt(x-10.2,.62);
           float chain=spillAt(fract((x+.08)/.29)-.5,.3)*spillAt(z-16.11,.16);
           float band=spillAt(z-15.67,.88);
           ambient+=vec3(.105,.066,.037)*band*(.32+.59*chain+lamps+3.*crystals(p.xz));
         }
       #endif
     }
   #endif
   #if defined(FINISH_ridge) || defined(FINISH_snow) || defined(FINISH_sculpt)
     if(z>8.85&&z<10.45&&y>1.27&&y<1.84&&x>-.34&&x<3.14){
       float ends=spillAt(x-2.59,.48)+.48*spillAt(x-.08,.49);
       float cord=spillAt(z-9.23,.56);
       float lip=smoothstep(1.31,1.51,y);
       vec3 light=vec3(.28,.19,.79)*(1.-.52*ends)+vec3(1.,.285,.12)*(1.73*ends+.32*cord);
       ambient+=powderLight(p,light,normalize(cross(dFdx(p),dFdy(p))),8.)*(.35+.65*lip);
     }else if(z>16.24&&z<17.87&&y>1.06&&y<2.48){
       float contact=spillAt(z-16.68,.46)*(.81+.19*cos(3.2*x));
       ambient+=powderLight(p,vec3(.8,.24,.21)*contact,normalize(cross(dFdx(p),dFdy(p))),7.);
     }else if(x<-.17&&x>-6.7&&z>8.1&&z<9.46&&y>.5&&y<3.72){
       float edge=spillAt(z-8.94,.51);
       float lights=.68+.32*sin(7.*x+1.4);
       ambient+=powderLight(p,vec3(.56,.216,.269)*edge*lights,normalize(cross(dFdx(p),dFdy(p))),8.);
     }
   #endif
   if(z>-.18&&z<0.&&y>3.938&&y<3.98&&min(abs(x-.629),abs(x-2.4392))<.084)
     glow=max(glow,vec3(4.5,5.,6.));
   if(x>5.1&&x<6.2&&z>3.32&&z<4.2){
     vec3 screen=(p-vec3(5.65,.73,3.54))*vec3(4.,5.,4.);
     ambient+=vec3(.10,.19,.36)*exp(-dot(screen,screen))*(props.z-.92);
   }
   float peak=max(glow.r,max(glow.g,glow.b));
   bloomMask=smoothstep(2.6,3.25,peak);
   return ambient+glow;
 }
`;

// Reuse the same practicals and vehicle shadows as the surrounding street.
export function driftMaterial(lights){
  return new T.ShaderMaterial({
    uniforms:{...lights.uniforms,fixture:{value:0}},
    defines:{FINISH_walksnow:1},
    vertexShader:`
      varying vec3 site,slope;
      varying vec2 bank;
      attribute vec2 shelter;
      attribute float loose;
      uniform float quake,quakeTime;
      varying float sunk;
      void main(){
        site=position;
        slope=normal;
        bank=shelter;
        // Reveal a narrow apron at the asphalt plane. Keep the original
        // height for shading the wet contact, and leave the crests alone.
        vec3 point=position;
        if(bank.y<-.5){
          float lift=bank.y<-1.5?.0018:.006;
          point.y+=lift*(1.-smoothstep(.01332,.034,site.y));
        }
        // what lies on a slab goes down with it (three-rift.js)
        sunk=0.;
        if(quake>0.&&loose>0.){float s=max(0.,quakeTime-loose);sunk=.11*(1.-exp(-s*7.))+(s>.42?1.75*(s-.42)*(s-.42):0.);point.y-=sunk;}
        if(quake>0.&&loose<0.){float stays=mix(1.,fract(-loose)/.9,smoothstep(0.,.6,quakeTime-floor(-loose)*.1));point.y=point.y*stays-.02*(1.-stays);}   // (the bank beside it slides after it)
        gl_Position=projectionMatrix*modelViewMatrix*vec4(point,1.);
      }`,
    fragmentShader:nightShader+`
      uniform float blizzard;
      varying vec3 slope;
      varying vec2 bank;
      varying float sunk;
      void main(){
        if(sunk>.5)discard;
        vec3 p=site;
        float x=p.x,z=p.z;
        float ao=bank.x;
        bool clump=bank.y<-.5;
        bool farBank=z>=13.2;
        vec3 n=normalize(slope);
        float fold=sin(23.*x+7.*z+2.*sin(16.*z))+sin(31.*z+3.*sin(14.*x+p.y*8.));
        vec2 uv=vec2(x-.53*z,p.y-.58*z);
        float grit=ripple(floor(uv*193.))-.5;
        float cap=smoothstep(-.12,.93,n.y+.066*fold);
        // StreetDrifts marks small flecks with -2, larger ridges with -1.
        // Measure the wet rim from the actual asphalt surface.
        float bed=clump?smoothstep(.01332,bank.y<-1.5?.028:.041,p.y)
                       :smoothstep(.006,.21,p.y+.012*fold);
        // Use the fine face grain on steep banks. A horizontal texel
        // stretches into a vertical stripe down the blade cut.
        float salt=clump?.5+aggregate(p.xz*108.):.5+grit;
        float facing=max(0.,farBank?-n.z:n.z);
        // Spray soils the road face above the compacted lower band.
        // Leave the cap clean, including where a lamp hits the crest.
        float level=bank.y+.041*fold+.028*grit;
        float crushed=1.-smoothstep(.28,.44,level);
        float skirt=1.-smoothstep(.34,.85,level);
        float spray=smoothstep(.04,.77,facing)*(1.-smoothstep(.69,.98,level));
        float dirt=clump?.91*(1.-bed):clamp(.91*skirt+.62*spray+.19*(1.-cap),0.,1.);
        float dust=1.+.069*fold+.22*grit+.18*(salt-.5);
        float key=smoothstep(-.39,.92,dot(n,vec3(.37,.74,-.55))+.063*fold);
        vec3 sky=vec3(.15,.18,.239)*(.64+.54*cap);
        vec3 warm=frontage(x,z);
        if(farBank){
          float lamp=spillAt(x-4.3,1.12)+spillAt(x+2.,1.12)+spillAt(x-10.2,1.12);
          sky*=.58;
          warm=vec3(.239,.127,.046)*(.59+.23*cos(1.63*x)+.44*lamp);
          key=smoothstep(-.08,.97,dot(n,vec3(-.44,.85,.19))+.056*fold);
        }else{
          warm*=vec3(1.28,.88,.29)*mix(1.,1.32,1.-smoothstep(-1.,1.,x));
        }
        vec3 color=sky+warm*(.046+.93*key);
        if(clump){
          color=.72*sky+vec3(.155,.105,.069)*key+warm*(.024+.32*key);
          color*=mix(.42,1.,bed)*(.69+.31*cap);
          color=street(p,color);
        }
        float glint=crystals(uv)*(.46+key+cap);
        // A dirty compressed base, cooler broken faces and a clean cap.
        color*=dust*ao*mix(vec3(1.23,1.19,1.21),vec3(.39,.29,.19),dirt);
        if(clump){
          // A band of grit settles just above the darker film of melt.
          // Keep the edge cool even in the middle of an amber reflection.
          float h=(p.y-.01332)*(bank.y<-1.5?1.7:1.)+.002*(salt-.5);
          float rim=1.-smoothstep(.005,.015,h);
          float contact=1.-smoothstep(-.003,.003,h);
          vec3 silt=vec3(.102,.083,.065)*(.83+.31*salt+.21*grit);
          vec3 film=vec3(.018,.016,.015)+.22*color+.008*salt;
          color=mix(color,mix(silt*ao,film,contact),rim);
          glint*=1.-rim;
        }else{
          vec3 soil=vec3(.088,.064,.047)*(.96+.32*grit+.104*fold);
          soil+=warm*vec3(.069,.052,.034)*key;
          color=mix(color,soil*ao,.92*dirt);
          color*=1.-.66*crushed;
          glint*=1.-dirt;
        }
        color+=vec3(1.,.93,.84)*glint*(.27+.62*warm.r)*bed;
        // Fresh powder also buries the exposed faces of the plow banks.
        if(blizzard>0.){
          vec3 fresh=mix(vec3(.098,.18,.38),vec3(1.66,1.98,2.65),key*cap);
          color=mix(color,ao*dust*fresh+.04*color,blizzard);
        }
        if(quake>0.)color=quakeLight(color,clump?vec3(.16,.15,.15)*ao:mix(vec3(.62,.66,.74),vec3(.16,.12,.09),.85*dirt)*ao,p,parallelView);
        gl_FragColor=vec4(color,1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`
  });
}
