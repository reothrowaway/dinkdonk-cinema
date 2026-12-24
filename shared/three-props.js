// Props added after the room models were baked (queue 128, 22 Dec 2026): the d.gg SUBWAY entrance on the sidewalk in
// front of Video Rental and the JANNY cleaning cart on the auditorium's front floor. Built and baked in Blender inside
// each room's own lit scene (roxy3d/objects108), so they take the room's light. Their contact shadow and lamp glow on
// the existing floor come from a ratio map (floor with the prop / floor without it) that multiplies the picture.
// ?props108=0 leaves them out.
import * as T from 'three';

// Stairwell in lobby coordinates: open end at u1, steps going down towards u0, the passage under the paving behind it.
const STAIRS={u0:-4.11,u1:-2.70,v0:9.34,v1:9.92,run:.162,drop:[0,.07,.16,.265,.375,.485,.595,.7,.8],passage:.75};
export const subway={
  mouth:[-2.42,9.66],bottom:[-4.62,9.63],
  // Height of the steps under a point, or null outside the stairwell.
  height(x,z){
    if(z<STAIRS.v0||z>STAIRS.v1||x>STAIRS.u1||x<STAIRS.u0-STAIRS.passage)return null;
const k=Math.min(8,Math.max(0,(STAIRS.u1-.012-x)/STAIRS.run)),i=Math.min(7,Math.floor(k));
    return -T.MathUtils.lerp(STAIRS.drop[i],STAIRS.drop[i+1],k-i);
  }
};
const FLOORS={subway:[-4.66,-1.80,9.16,10.10,.0025],cart:[1.95,4.25,.95,2.35,.3285]};
// Where the cart was built in the auditorium: its middle and the height of the floor there.
const CART={u:3.07,v:1.64,y:.3265};
// The cart is drawn at just over half its built size (owner, 24 Dec 2026: "like 45% smaller, otherwise the emotes look way too small next
// to it"). About its own middle, on the floor; the janny's reach in both rooms follows from it (CART_REACH, REACH).
const CART_SIZE=.55;

// Cut the paving, the settled snow and the marks on it out of the stairwell. Triangles that cross its edge are split.
function cutHole(root){
  const {u0,u1,v0,v1}=STAIRS,meshes=[];
  root.updateMatrixWorld(true);
  root.traverse(o=>{if(o.isMesh&&!o.isInstancedMesh&&o.geometry.index)meshes.push(o);});
  const planes=[[0,u0,-1],[0,u1,1],[2,v0,-1],[2,v1,1]];   // axis, value, side that stays
  let cut=0;
  for(const o of meshes){
    const g=o.geometry,p=g.attributes.position,idx=g.index.array,e=o.matrixWorld.elements;
    // The room's own meshes sit at the origin. A moved part is never paving.
    if(Math.abs(e[12])+Math.abs(e[13])+Math.abs(e[14])>1e-6||Math.abs(e[0]-1)>1e-6)continue;
    const hit=[];
    for(let i=0;i<idx.length;i+=3){
      const a=idx[i],b=idx[i+1],c=idx[i+2];
      const xa=p.getX(a),xb=p.getX(b),xc=p.getX(c);
      if(Math.max(xa,xb,xc)<=u0||Math.min(xa,xb,xc)>=u1)continue;
      const za=p.getZ(a),zb=p.getZ(b),zc=p.getZ(c);
      if(Math.max(za,zb,zc)<=v0||Math.min(za,zb,zc)>=v1)continue;
      const ya=p.getY(a),yb=p.getY(b),yc=p.getY(c);
      if(Math.min(ya,yb,yc)<-.14||Math.max(ya,yb,yc)>.05)continue;
      hit.push(i);
    }
    if(!hit.length)continue;
    const names=Object.keys(g.attributes),sizes=names.map(n=>g.attributes[n].itemSize),pos=names.indexOf('position');
    const read=i=>names.map((n,k)=>Array.from({length:sizes[k]},(_,j)=>g.attributes[n].getComponent(i,j)));
    const mix=(a,b,t)=>a.map((v,k)=>v.map((x,j)=>x+(b[k][j]-x)*t));
    const added=[],extra=[];
    const emit=poly=>{
      const first=p.count+added.length;
      added.push(...poly);
      for(let j=2;j<poly.length;j++)extra.push(first,first+j-1,first+j);
    };
    for(const i of hit){
      let poly=[read(idx[i]),read(idx[i+1]),read(idx[i+2])];
      for(const [axis,value,side] of planes){
        const out=[],rest=[];
        for(let j=0;j<poly.length;j++){
          const a=poly[j],b=poly[(j+1)%poly.length];
          const da=(a[pos][axis]-value)*side,db=(b[pos][axis]-value)*side;
          (da>=0?out:rest).push(a);
          if(da>=0!==db>=0){const m=mix(a,b,da/(da-db));out.push(m);rest.push(m);}
        }
        if(out.length>2)emit(out);
        poly=rest;
        if(poly.length<3)break;
      }
    }
    const geo=new T.BufferGeometry();
    names.forEach((n,k)=>{
      const from=g.attributes[n],size=sizes[k],arr=new Float32Array((p.count+added.length)*size);
      if(from.array instanceof Float32Array&&!from.isInterleavedBufferAttribute)arr.set(from.array);
      else for(let i=0;i<p.count;i++)for(let j=0;j<size;j++)arr[i*size+j]=from.getComponent(i,j);
      added.forEach((v,i)=>arr.set(v[k],(p.count+i)*size));
      geo.setAttribute(n,new T.BufferAttribute(arr,size));
    });
    const gone=new Set(hit),index=new Uint32Array(idx.length-hit.length*3+extra.length);
    let n=0;
    for(let i=0;i<idx.length;i+=3)if(!gone.has(i)){index[n++]=idx[i];index[n++]=idx[i+1];index[n++]=idx[i+2];}
    index.set(extra,n);
    geo.setIndex(new T.BufferAttribute(index,1));
    geo.computeBoundingBox();geo.computeBoundingSphere();
    o.geometry=geo;cut+=hit.length;
  }
  return cut;
}

function floorMap(kind,map){
  const [u0,u1,v0,v1,y]=FLOORS[kind];
  const geo=new T.BufferGeometry();
  geo.setAttribute('position',new T.Float32BufferAttribute([u0,y,v1,u1,y,v1,u1,y,v0,u0,y,v0],3));
  geo.setAttribute('uv',new T.Float32BufferAttribute([0,1,1,1,1,0,0,0],2));
  geo.setIndex([0,1,2,0,2,3]);
  const hole=kind==='subway'?new T.Vector4(STAIRS.u0,STAIRS.u1,STAIRS.v0,STAIRS.v1):new T.Vector4(9,9,9,9);
  const mesh=new T.Mesh(geo,new T.ShaderMaterial({
    transparent:true,depthWrite:false,toneMapped:false,side:T.DoubleSide,
    // 2 x map x what is there. The alpha keeps its glow mark.
    blending:T.CustomBlending,blendEquation:T.AddEquation,blendSrc:T.DstColorFactor,blendDst:T.SrcColorFactor,
    blendSrcAlpha:T.ZeroFactor,blendDstAlpha:T.OneFactor,
    uniforms:{map:{value:map},hole:{value:hole}},
    vertexShader:'varying vec2 at;varying vec2 st;void main(){at=position.xz;st=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader:`uniform sampler2D map;uniform vec4 hole;varying vec2 at;varying vec2 st;
      void main(){
        if(at.x>hole.x&&at.x<hole.y&&at.y>hole.z&&at.y<hole.w)discard;
        vec3 k=texture2D(map,st).rgb;
        gl_FragColor=vec4(k*k,1.);
      }`
  }));
  mesh.name='Prop108Floor';mesh.renderOrder=1;
  return mesh;
}

// lobby: the auditorium's cart once more, for the lobby's corridor (22 Dec 2026, queue 135). It turns about its own middle: move and
// turn the group that comes back (x = u, z = v).
export async function addProp(kind,{root,library,loader,url,lights,lobby=false}){
  const dir=url('props108/');
  const spec=await fetch(new URL('props.json',dir),{cache:'no-store'}).then(r=>{if(!r.ok)throw Error('props108 list');return r.json();});
  const file=spec[kind];
  const [gltf,floor]=await Promise.all([loader.loadAsync(new URL(file.model,dir).href),
    new T.TextureLoader().loadAsync(new URL(file.floor,dir).href)]);
  floor.flipY=false;floor.generateMipmaps=false;floor.minFilter=T.LinearFilter;
  const aud=kind==='cart'&&!lobby,name=(aud?'aud-':'')+'prop108-'+kind;
  gltf.scene.userData={baked:true,encoding:'linear sqrt',...(aud?{}:{phaseZero:true}),materials:{[name]:{...(lobby?{baseColor:file.maps.baseColor,emissive:file.maps.emissive,lightMap:file.maps.lightMap,glossy:file.maps.glossy}:file.maps),...(aud?{finish:'cart'}:{})}}};
  gltf.scene.traverse(o=>{if(o.isMesh){o.material.name=name;o.name='Prop108 '+kind;o.frustumCulled=true;}});
  await library.bind(gltf,dir.href,aud?null:lights,aud?'aud':'lobby');
  const group=new T.Group();
  group.name='Prop108';
  if(lobby){
    const inner=new T.Group();
    inner.add(gltf.scene,floorMap(kind,floor));
    inner.scale.setScalar(CART_SIZE);
    inner.position.set(-CART.u*CART_SIZE,-CART.y*CART_SIZE+.001,-CART.v*CART_SIZE);
    group.add(inner);
    root.add(group);
    return group;
  }
  if(aud){
    const inner=new T.Group(),k=1-CART_SIZE;
    inner.add(gltf.scene,floorMap(kind,floor));
    inner.scale.setScalar(CART_SIZE);inner.position.set(CART.u*k,CART.y*k+.001,CART.v*k);
    group.add(inner);
  }else group.add(gltf.scene,floorMap(kind,floor));
  const holes=aud?0:cutHole(root);
  if(!aud&&lights?.uniforms.stairwell)lights.uniforms.stairwell.value.set(-4.16,-2.7,9.29,9.97);
  root.add(group);
  console.info('[three-props]',kind,holes?holes+' paving triangles cut':'');
  return group;
}
