// The phone lights in the cataclysm (queue 149, owner 25 Dec 2026: "make the lighting from all the emotes more prominent and
// better looking"). One list per room: [x,y,z, to x,y,z, power, half width at the end, tint 0..1, how far it is drawn in front (seated people: over their seat's back)]. The strongest light the room itself (torchLight in
// both rooms' shaders) and the people near them; all of them are drawn as soft cones over the picture, people included.
import * as T from 'three';
export const TORCHES=12;
export const torchUniforms=()=>({torchA:{value:Array.from({length:TORCHES},()=>new T.Vector4())},torchB:{value:Array.from({length:TORCHES},()=>new T.Vector4(0,0,1,.3))},torchMoved:{value:0}});
export const torchShader=`
 uniform vec4 torchA[${TORCHES}],torchB[${TORCHES}];
 // on a face: cards have no side of their own, so only how near and how far inside
 float torchFace(vec3 p){
   float sum=0.;
   for(int i=0;i<${TORCHES};i++){
     float w=torchA[i].w;if(w<=0.)break;
     vec3 v=p-torchA[i].xyz;float q=dot(v,v);if(q>12.)continue;
     vec3 a=torchB[i].xyz-torchA[i].xyz;float L=max(length(a),.05),s=dot(v,a)/L;
     sum+=w*.80/(1.+7.*q);
     if(s>0.){float rad=.22+torchB[i].w*s/L,off=length(v-a*(s/L))/rad;sum+=w*.75*(1.-smoothstep(.15,1.3,off))/(1.+.42*q);}
   }
   return min(sum,1.05);
 }
`;
// The room's share is added once to every pixel of the finished picture (three-post.js), from its depth: in the materials
// themselves the same light was worked out for every hidden surface too and cost 7-10 ms a frame (25 Dec 2026).
export const torchScreen=`
 uniform int torches;uniform vec4 torchA[${TORCHES}],torchB[${TORCHES}];   // in the camera's space
 // what they throw on a surface: a pool with a soft rim, and a little round the hand that holds it
 vec3 torchLight(vec3 p,vec3 n){
   float sum=0.;
   for(int i=0;i<torches;i++){
     float w=torchA[i].w;
     vec3 v=p-torchA[i].xyz;float q=dot(v,v);if(q>16.)continue;
     vec3 a=torchB[i].xyz-torchA[i].xyz;float L=max(length(a),.05),s=dot(v,a)/L;
     float face=.18+.82*max(0.,dot(n,-v/sqrt(q+1e-5)));
     sum+=w*.16*face/(1.+14.*q);
     if(s>0.){float rad=.07+torchB[i].w*s/L,off=length(v-a*(s/L))/rad;sum+=w*face*(1.-smoothstep(.25,1.25,off))/(.55+.75*q)*(1.-smoothstep(9.,16.,q));}
   }
   return sum*vec3(1.,.96,.80);   // (warm: on the red carpets a cold light turns magenta)
 }
`;
export const torchPicture={torches:{value:0},torchA:{value:Array.from({length:TORCHES},()=>new T.Vector4())},torchB:{value:Array.from({length:TORCHES},()=>new T.Vector4())}};
const spot=new T.Vector3();
export function aimTorches(u,camera,root){   // u: the room's own set, or null
  let n=0;
  if(u)for(let i=0;i<TORCHES&&u.torchA.value[i].w>0;i++,n++)for(const k of ['torchA','torchB']){
    const v=u[k].value[i];spot.set(v.x,v.y,v.z);if(root)spot.applyMatrix4(root.matrixWorld);spot.applyMatrix4(camera.matrixWorldInverse);
    torchPicture[k].value[i].set(spot.x,spot.y,spot.z,v.w);
  }
  torchPicture.torches.value=n;
}
export function setTorches(u,list){
  // well apart: a dozen lights in one crowd burn out there and the rest of the place stays dark
  const far=[];for(const l of list){if(far.length===TORCHES)break;if(far.every(o=>Math.hypot(o[0]-l[0],o[2]-l[2])>1.15))far.push(l);}
  list=far;const n=list.length;
  for(let i=0;i<TORCHES;i++){const l=i<n?list[i]:null;if(l){u.torchA.value[i].set(l[0],l[1],l[2],l[6]);u.torchB.value[i].set(l[3],l[4],l[5],l[7]);}else u.torchA.value[i].w=0;}
  u.torchMoved.value=(u.torchMoved.value+1)%1e6;   // (tells the resting auditorium, three-post.js, that a light has moved)
}
// for the people's own programs: the two arrays as plain numbers
const A=new Float32Array(TORCHES*4),B=new Float32Array(TORCHES*4);
export function torchArrays(u){u.torchA.value.forEach((v,i)=>v.toArray(A,i*4));u.torchB.value.forEach((v,i)=>v.toArray(B,i*4));return [A,B];}

// The cones and the little lamps, drawn after the people: soft light in the air, added like a screen so nothing burns out.
const MAX=48,F=13;
export function torchPass(gl){
  const make=(type,src)=>{const s=gl.createShader(type);gl.shaderSource(s,src);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));return s;};
  const prog=gl.createProgram();
  gl.attachShader(prog,make(gl.VERTEX_SHADER,`#version 300 es
    in vec2 st;in vec4 from,to;in vec3 kind;uniform mat4 view,proj;out vec2 q;flat out float power,lamp,seed;out vec3 site;
    void main(){q=st;power=from.w;lamp=kind.x;seed=kind.y;
      vec4 a=view*vec4(from.xyz,1.),b=view*vec4(to.xyz,1.),p;vec2 d=b.xy-a.xy;float L=length(d);d=L>1e-4?d/L:vec2(1.,0.);
      if(lamp>.5){p=a;p.xy+=st*.24;p.z+=kind.z;}
      else{p=mix(a,b,st.x);p.xy+=vec2(-d.y,d.x)*st.y*mix(.075,to.w*1.15,st.x);p.z+=kind.z;}
      site=mix(from.xyz,to.xyz,st.x);
      power*=smoothstep(.7,2.,-(view*vec4(from.xyz,1.)).z+step(.5,abs(proj[3][3]))*9.);   // (not into the lens of a flight)
      gl_Position=proj*p;}`));
  gl.attachShader(prog,make(gl.FRAGMENT_SHADER,`#version 300 es
    precision highp float;in vec2 q;in vec3 site;flat in float power,lamp,seed;uniform float time,strength;out vec4 color;
    float h(vec3 p){p=fract(p*.3183+vec3(.1,.2,.3));p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
    float n3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h(i),h(i+vec3(1,0,0)),f.x),mix(h(i+vec3(0,1,0)),h(i+vec3(1,1,0)),f.x),f.y),mix(mix(h(i+vec3(0,0,1)),h(i+vec3(1,0,1)),f.x),mix(h(i+vec3(0,1,1)),h(i+vec3(1,1,1)),f.x),f.y),f.z);}
    void main(){vec3 c;vec3 tint=mix(vec3(.80,.90,1.),vec3(1.,.95,.84),seed);
      if(lamp>.5){float r=length(q);if(r>1.)discard;float e=1.-r;c=tint*(1.25*(1.-smoothstep(.05,.13,r))+.50*e*e*e*e+.13*e*e);}
      else{float y=abs(q.y),x=q.x,across=exp(-3.6*y*y)*(1.-smoothstep(.45,1.,y)),along=pow(max(0.,1.-x),1.6)*smoothstep(-.08,.30,x);
        float air=.72+.56*n3(site*3.1+vec3(time*.11,-time*.05,seed*7.));c=tint*across*along*air*.60;}
      c*=power*strength;c=min(c,vec3(1.));if(max(c.r,c.b)<.003)discard;color=vec4(c,0.);}`));
  gl.linkProgram(prog);if(!gl.getProgramParameter(prog,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(prog));
  const U=n=>gl.getUniformLocation(prog,n),view=U('view'),proj=U('proj'),time=U('time'),strength=U('strength'),vao=gl.createVertexArray(),buf=gl.createBuffer(),data=new Float32Array(MAX*12*F);
  gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,buf);let o=0;
  for(const [name,n] of [['st',2],['from',4],['to',4],['kind',3]]){const l=gl.getAttribLocation(prog,name);if(l>=0){gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,n,gl.FLOAT,false,F*4,o*4);}o+=n;}
  gl.bindVertexArray(null);
  const cone=[[0,-1],[1,-1],[0,1],[0,1],[1,-1],[1,1]],lamp=[[-1,-1],[1,-1],[-1,1],[-1,1],[1,-1],[1,1]];
  // list as above; V, P: the view and projection the people were drawn with (Matrix4)
  return (list,V,P,seconds,level)=>{
    const n=Math.min(MAX,list.length);if(!n||!(level>0))return;
    let k=0;
    for(let i=0;i<n;i++){const l=list[i],seed=(l[8]??i*.618)%1;for(const [set,flag] of [[cone,0],[lamp,1]])for(const [x,y] of set){data[k++]=x;data[k++]=y;data[k++]=l[0];data[k++]=l[1];data[k++]=l[2];data[k++]=l[6];data[k++]=l[3];data[k++]=l[4];data[k++]=l[5];data[k++]=l[7];data[k++]=flag;data[k++]=seed;data[k++]=l[9]??.12;}}
    gl.useProgram(prog);gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,buf);gl.bufferData(gl.ARRAY_BUFFER,data.subarray(0,k),gl.STREAM_DRAW);
    gl.uniformMatrix4fv(view,false,V.elements);gl.uniformMatrix4fv(proj,false,P.elements);gl.uniform1f(time,seconds);gl.uniform1f(strength,level);
    gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);gl.depthMask(false);gl.disable(gl.CULL_FACE);gl.enable(gl.BLEND);gl.blendEquation(gl.FUNC_ADD);gl.blendFuncSeparate(gl.ONE,gl.ONE_MINUS_SRC_COLOR,gl.ZERO,gl.ONE);
    gl.drawArrays(gl.TRIANGLES,0,k/F);gl.bindVertexArray(null);
  };
}
