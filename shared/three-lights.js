import * as T from 'three';

// Only the linked winter lobby has these fixtures. Keep the simulation's
// original clocks and switches, including spontaneous dips and dance beats.
const levels={subtle:1,clear:2,strong:3};
const groups=['MarqueeBulbs','JukeboxPink','JukeboxTeal','TVScreen',
  'ClawChase0','ClawChase1','ClawChase2','ClawChase3'];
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

export function lobbyLights(root,q,art){
  const night=Object.hasOwn(levels,q.get('night'))?q.get('night'):'clear';
  const loop=q.get('loop')!=='0',fps=art.fps||24;
  const windows=new Float32Array(6),posters=new Float32Array(3).fill(-1);
  const bulbs=new Float32Array(4),claw=new Float32Array(4).fill(1);
  const props=new T.Vector3(1,1,1),dips=new T.Vector2();
  const uniforms={nightLevel:{value:levels[night]},windows:{value:windows},posters:{value:posters},
    bulbs:{value:bulbs},claw:{value:claw},props:{value:props},dips:{value:dips},raised:{value:0}};
  const sky=q.get('sky')!=='0';
  let left,right;
  function mount(split){
    // B95 predates the deep winter parapet. Lift the buried rigs and
    // shafts together, keeping their original x/z and relative aim.
    const rigs=new T.Group();
    rigs.name='RoofLamps';rigs.position.y=1.38;
    root.getObjectByName('HouseLights')?.traverse(o=>{
      if(o.isMesh)split(o,rigs,'LampPart',(x,h,z)=>
        Math.min(Math.abs(x-.62),Math.abs(x-2.45))<.108&&h>2.335&&h<2.61&&z>-.222&&z<.012);
    });
    root.add(rigs);
    left=sky&&searchlight(rigs,.629,2.5804,-.0955,360);
    right=sky&&searchlight(rigs,2.4392,2.5802,-.0956,390);
  }
  let page,curve,loops=[],switches=[];
  function connect(state,ease){
    page=state;curve=ease;
    loops=state.loops.filter(l=>/^poster_bulbs_\d+_chase$/.test(l.p.name));
    switches=state.overlays.filter(o=>o.dip||o.layers[0]?.kind==='window');
  }
  function sweep(t){
    return curve(1-Math.abs(1-t%2));
  }
  function update(ms,camera){
    const phase=loop?Math.floor(ms*fps/1000)%48:0;
    uniforms.raised.value=Math.floor(phase/12)%2;
    for(let i=0;i<4;i++)bulbs[i]=.675+.325*Math.cos(phase*Math.PI/24-i*Math.PI/2);
    if(!page)return;
    const a=page.lights;
    props.set(a.tube_pink??1,a.tube_teal??1,a.tv_glow??1);
    for(let i=0;i<4;i++)claw[i]=a['chase_'+i]??1;
    for(const l of loops)posters[Number(l.p.name.split('_')[2])-1]=l.off?-1:l.frame;
    for(const o of switches){
      const dt=Math.max(0,ms-o.at),layer=o.layers[0];
      if(o.dip){
        o.alpha=page.dipKeys.findLast(k=>k[0]<=dt/950)?.[1]||0;
        if(layer.name==='neon_pink_off')dips.x=o.alpha;
        else dips.y=o.alpha;
      }else{
        o.alpha=o.from+(o.to-o.from)*curve(Math.min(1,dt/o.ms));
        windows[layer.window-1]=o.alpha;
      }
    }
    if(sky){
      left(-58+36*sweep(ms/13000),camera);
      right(19+36*sweep((ms+5000)/16000),camera);
    }
  }
  update(0);
  return {night,uniforms,mount,connect,update};
}

export const nightShader=`
 uniform float nightLevel,raised,fixture;
 uniform float windows[6],posters[3],bulbs[4],claw[4];
 uniform vec3 props;
 uniform vec2 dips;
 varying vec3 site;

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
   // The two D6 poses share a mounting point. The raised glass was
   // unpowered when the phase-zero emission map was baked.
   if(abs(z+.554)<.0125&&x>4.825&&x<5.38&&y>4.28&&y<5.50&&
      (x>4.995||y>5.35||(y<4.91&&x>4.89))){
     bool up=y>4.68||(x<4.99&&y>4.58);
     float on=up?raised:1.-raised;
     vec3 tube=y<4.41||y>4.95?vec3(5.,2.9,.26):vec3(.69,4.7,1.1);
     glow=max(glow,tube)*on;
     bounce*=.12+.88*on;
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
   if(zone>0.&&z>8.5&&z<13.){
     vec3 lamp=(p-vec3(5.07,1.,10.37))*vec3(.77,.37,.87);
     vec3 shop=(p-vec3(-3.74,.35,8.85))*vec3(.73,1.35,1.26);
     float warm=.67*exp(-dot(lamp,lamp))+.76*exp(-dot(shop,shop));
     ambient=mix(ambient,bounce,warm*zone);
     if(y<.15){
       float gate=exp(-.30*(x-9.5)*(x-9.5)-.93*(z-10.)*(z-10.));
       ambient+=zone*vec3(.084,.033,.009)*gate;
     }
   }
   if(z>-.18&&z<0.&&y>3.938&&y<3.98&&min(abs(x-.629),abs(x-2.4392))<.084)
     glow=max(glow,vec3(4.5,5.,6.));
   if(x>5.1&&x<6.2&&z>3.32&&z<4.2){
     vec3 screen=(p-vec3(5.65,.73,3.54))*vec3(4.,5.,4.);
     ambient+=vec3(.10,.19,.36)*exp(-dot(screen,screen))*(props.z-.92);
   }
   return ambient+glow;
 }
`;
