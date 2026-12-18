// East approach. Interpolate each channel with a shared tangent at each
// key. Flatten only at extrema so the dolly keeps moving through the turns.
function sample(keys){
  const slopes=keys.map((key,i)=>key.map((v,j)=>{
    const a=keys[i-1],b=keys[i+1];
    if(!a||!b)return 0;
    const left=(v-a[j])/(key[0]-a[0]),right=(b[j]-v)/(b[0]-key[0]);
    return left*right>0?2*left*right/(left+right):0;
  }));
  let k=0;
  return row=>{
    while(row>keys[k+1][0])k++;
    const a=keys[k],b=keys[k+1],span=b[0]-a[0],t=(row-a[0])/span,s=1-t;
    return a.map((v,j)=>v+(b[j]-v)*t*t*(3-2*t)+
      span*t*s*(s*slopes[k][j]-t*slopes[k+1][j]));
  };
}

// Owner, 18 Dec 2026: play the opening, from the room view to the Christmas tree, 75% faster (1.75x). The path
// stays the same; only its playback speeds up, easing back to normal over the 30 rows either side of the tree.
let fast=0;
export function pace(row){
  if(!fast)return 1;
  const t=Math.min(1,Math.max(0,(row-(fast-30))/60));
  return 1+.75*(1-t*t*(3-2*t));
}

export function framePath(frames,T,{cut}){
  const pose=new T.Matrix4(),projection=new T.Matrix4(),angles=new T.Euler(0,0,0,'YXZ');
  const eye=new T.Vector3(),back=new T.Vector3(),original=new T.Vector3();
  const rad=Math.PI/180,mix=T.MathUtils.lerp;
  const source=row=>pose.fromArray(frames,48*(row-1)+7).invert();

  // Use the existing clock at the glass, the fir, the usher and Screen 1.
  // Read these cues before replacing any views. World axes are X, up, Z.
  function crossing(axis,value,from){
    let row=from,at=source(row).elements[axis];
    while(row>1&&at<value){
      const prev=source(--row).elements[axis];
      if(prev>=value)return row+(prev-value)/(prev-at);
      at=prev;
    }
    return row;
  }
  const front=crossing(14,9,cut),gate=crossing(14,3.7,cut);
  const fir=crossing(12,8.2,Math.floor(gate));
  fast=fir;
  const hall=crossing(14,2.45,cut),turn=crossing(14,1.4,cut);
  const screen=crossing(14,.078,cut),join=cut-20;

  // Represent the wide shot by a virtual eye five units from its focus
  // plane. Moving the real lens back by 5/p - 5 and scaling its focal
  // length by 1/p keeps that plane the same size even at the long end.
  source(1);
  eye.setFromMatrixPosition(pose);
  back.setFromMatrixColumn(pose,2).normalize();
  angles.setFromRotationMatrix(pose,'YXZ');
  const distance=(eye.y-1.9)/back.y,ortho=frames[38]===1;
  const width=2*(ortho?1:distance)/frames[23];
  const shiftX=ortho?-frames[35]:frames[31],shiftY=ortho?-frames[36]:frames[32];
  eye.addScaledVector(back,5-distance);
  const path=sample([
    // Row, virtual eye x/y/z, yaw left, pitch down, width at five units, p.
    [1,eye.x,eye.y,eye.z,angles.y/rad,-angles.x/rad,width,ortho?5/19000:5/distance],
    [135,10.15,4.62,9.12,47,33,15.2,.11],
    [245,12.23,4.77,11.25,52,32,8.6,.43],
    [345,13.26,4.10,12.65,49,21,6.35,.83],
    // Descend off the east corner. Hold the road side of the bus lane
    // until the bus passes, then round the fascia and duck under the bulbs.
    [430,12.92,2.99,12.48,48,11.6,5.62,1],
    [500,11.92,1.94,12.20,39,5,5.85,1],
    [545,11.14,1.47,11.98,30,4.3,6.05,1],
    [mix(545,front,.55),10.02,1.19,10.59,16,3.4,6.55,1],
    [front,9.5,1.10,9,11,3,7.15,1],
    // Lead the turn across the rope ends, then let the ticket counter
    // slide out of frame as the camera lines up with the gap by the usher.
    [mix(front,fir,.44),9.54,1.13,7.57,33,4,7.45,1],
    [mix(front,fir,.72),9.13,1.19,6.75,54,5,7.6,1],
    [fir,8.20,1.23,6.37,61,5.5,7.55,1],
    [mix(fir,gate,.36),6.55,1.24,5.97,49,5,7.25,1],
    [mix(fir,gate,.71),4.98,1.18,5.01,31,4,6.95,1],
    [gate,3.76,1.10,3.70,2,3,6.75,1],
    [hall,3.79,1.04,2.45,-21,3,6.65,1],
    [turn,4.47,.99,1.40,-13,4,6.4,1],
    [mix(turn,screen,.58),4.78,.96,.63,-2,4,6.2,1],
    [screen,4.8,.95,.078,0,3,6.15,1],
    [cut,4.8,.95,-.32,0,3,6.15,1]
  ]);

  for(let row=2;row<join;row++){
    const i=48*(row-1);
    const [,x,y,z,yaw,pitch,w,p]=path(row);
    const retreat=5/p-5,opening=1-T.MathUtils.smoothstep(row,1,245);
    const handoff=T.MathUtils.smoothstep(row,Math.min(hall,join-45),join);
    let near=.025+retreat*retreat/(20+retreat),far=200+retreat;
    let fx=10/(w*p),fy=fx*16/9,sx=shiftX*opening,sy=shiftY*opening;
    eye.set(x,y,z);
    angles.set(-pitch*rad,yaw*rad,0,'YXZ');
    if(handoff>0){
      source(row);
      eye.lerp(original.setFromMatrixPosition(pose),handoff);
      angles.setFromRotationMatrix(pose,'YXZ');
      angles.x=mix(-pitch*rad,angles.x,handoff);
      angles.y=mix(yaw*rad,angles.y,handoff);
      angles.z*=handoff;
      fx=mix(fx,frames[i+23],handoff);fy=mix(fy,frames[i+28],handoff);
      sx=mix(sx,frames[i+31],handoff);sy=mix(sy,frames[i+32],handoff);
      near=mix(near,frames[i+43],handoff);far=mix(far,frames[i+44],handoff);
    }
    pose.makeRotationFromEuler(angles);
    eye.addScaledVector(back.setFromMatrixColumn(pose,2),retreat);
    pose.setPosition(eye).invert().toArray(frames,i+7);
    projection.set(fx,0,sx,0, 0,fy,sy,0,
      0,0,-(far+near)/(far-near),-2*far*near/(far-near), 0,0,-1,0).toArray(frames,i+23);
    frames[i+40]=0;
    frames[i+43]=near;frames[i+44]=far;
  }
}
