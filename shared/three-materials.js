import * as T from 'three';
import {KTX2Loader} from 'three/addons/loaders/KTX2Loader.js';
import {EXRLoader} from 'three/addons/loaders/EXRLoader.js';
import {HDRLoader} from 'three/addons/loaders/HDRLoader.js';

// The original P1 GLB omitted alpha and fade flags. These material and node
// indices apply only to that immutable 814-material, 44-node export.
const p1Glass=new Set([0,1,50,62,197,405,420,421,431,434,435,587,589,591,605,606]);
const p1Fade=new Set([10,20,26,27]);

// P1 packed the canopy's snow into a city-wide mesh. Partition the
// indices only. The vertex buffers and unrelated roof snow stay shared.
function separateCanopy(model,refs){
  const parts=[];
  model.traverse(o=>{
    if(!o.isMesh||refs.get(o.parent)?.nodes!==9)return;
    const id=refs.get(o.material)?.materials;
    if(id===514||id===556)parts.push(o);
  });
  for(const mesh of parts){
    const g=mesh.geometry,p=g.attributes.position;
    const fixed=[],roof=[];
    for(let i=0;i<g.index.count;i+=3){
      const a=g.index.getX(i),b=g.index.getX(i+1),c=g.index.getX(i+2);
      const x=(p.getX(a)+p.getX(b)+p.getX(c))/3;
      const z=(p.getZ(a)+p.getZ(b)+p.getZ(c))/3;
      const y=(p.getY(a)+p.getY(b)+p.getY(c))/3;
      (x>7&&x<12&&z>8.85&&z<10.4&&y>2.9?roof:fixed).push(a,b,c);
    }
    if(!roof.length)continue;
    if(!fixed.length){mesh.userData.fade=true;continue;}
    const geo=new T.BufferGeometry();
    for(const [name,attr] of Object.entries(g.attributes))geo.setAttribute(name,attr);
    geo.setIndex(roof);
    g.setIndex(fixed);g.computeBoundingSphere();
    const cap=new T.Mesh(geo,mesh.material);
    cap.name='CanopySnow';cap.userData.fade=true;
    mesh.parent.add(cap);
  }
}

export function materialLibrary(renderer,root){
  const ktx=new KTX2Loader().setTranscoderPath('vendor/three/addons/libs/basis/').detectSupport(renderer);
  const png=new T.TextureLoader(),exr=new EXRLoader(),hdr=new HDRLoader();
  const anisotropy=renderer.capabilities.getMaxAnisotropy(),maps=new Map();
  function texture(path,space,channel,packed,repeat){
    if(!path)return null;
    const key=[path,space,channel,packed,repeat].join('|');
    if(!maps.has(key)){
      const extension=path.split(/[?#]/)[0].split('.').pop().toLowerCase();
      const loader=({ktx2:ktx,exr,hdr})[extension]||png;
      maps.set(key,loader.loadAsync(root+path).then(tex=>{
        tex.flipY=false;tex.channel=channel;tex.colorSpace=space;
        if(!channel||channel===2)tex.anisotropy=anisotropy;
        if(repeat)tex.wrapS=tex.wrapT=T.RepeatWrapping;
        if(packed){tex.generateMipmaps=false;tex.minFilter=T.LinearFilter;}
        return tex;
      }));
    }
    return maps.get(key);
  }

  async function bind(gltf){
    const model=gltf.scene,data=model.userData,variants=new Map(),fade=[],tasks=[];
    const parser=gltf.parser,refs=parser?.associations;
    const preview=!data.baked&&parser?.json.materials?.length===814&&parser.json.nodes.length===44;
    if(preview)separateCanopy(model,refs);
    let missing=0;
    async function build(source,spec,o,flags){
      const attrs=o.geometry.attributes,name=source.name;
      const map=attrs.uv?source.map:null;
      if(map)map.anisotropy=anisotropy;
      if(preview){
        // Keep the vertex-only preview legible without any baked lighting.
        const emissive=source.color.clone().multiplyScalar(.035).addScalar(.0004);
        return new T.MeshStandardMaterial({...flags,color:source.color,map,emissive,flatShading:!attrs.normal,roughness:.84});
      }
      const encoding=String(spec.encoding??data.encoding??'').toLowerCase();
      const packed=encoding==='linear sqrt';
      const cs=spec.lightMapColorSpace??spec.colorSpace??data.lightMapColorSpace??data.colorSpace??encoding;
      const space=String(cs).toLowerCase()==='srgb'?T.SRGBColorSpace:T.NoColorSpace;
      const scales={...data.scales,...spec.scales};
      const colorSpace=packed?T.NoColorSpace:T.SRGBColorSpace;
      const [base,light,gloss,emit,ink]=await Promise.all([
        texture(spec.baseColor,colorSpace,0,packed),
        texture(spec.lightMap,space,1,packed),
        texture(spec.glossy,T.NoColorSpace,1,packed),
        texture(spec.emissive,colorSpace,packed?1:0,packed),
        attrs.uv2?texture(spec.sourcePrint,T.SRGBColorSpace,2,false,spec.wrap==='REPEAT'):null
      ]);
      if(!packed){
        return new T.MeshStandardMaterial({...flags,name,color:base?0xffffff:source.color,map:base||map,
          emissive:emit?0xffffff:source.emissive||0,emissiveMap:emit||source.emissiveMap||null,
          lightMap:light||source.lightMap,lightMapIntensity:spec.intensity??Math.PI,flatShading:!attrs.normal});
      }
      // Job 46 stores square roots of linear irradiance, gloss and emission.
      return new T.ShaderMaterial({...flags,toneMapped:true,
        defines:{HAS_PRINT:+!!ink,HAS_EMIT:+!!emit,HAS_GLOSS:+!!gloss,HAS_BASE:+!!base},
        uniforms:{alpha:{value:flags.opacity},base:{value:base},light:{value:light},gloss:{value:gloss},
          emit:{value:emit},ink:{value:ink},scale:{value:new T.Vector4(scales.baseColor??1,scales.lightMap??4,scales.glossy??4,scales.emissive??16)}},
        vertexShader:`
          attribute vec2 uv1;
          attribute vec2 uv2;
          varying vec2 albedoUV,lightUV,printUV;
          void main(){
            albedoUV=uv; lightUV=uv1; printUV=uv2;
            gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
          }`,
        fragmentShader:`
          uniform float alpha;
          uniform vec4 scale;
          uniform sampler2D base,light,gloss,emit,ink;
          varying vec2 albedoUV,lightUV,printUV;
          vec3 decodeMap(sampler2D t,vec2 coord){
            vec3 c=texture2D(t,coord).rgb;
            return c*c;
          }
          void main(){
            vec3 color=vec3(1.);
            #if HAS_BASE
              color=decodeMap(base,albedoUV)*scale.x;
            #endif
            #if HAS_PRINT
              vec4 p=texture2D(ink,printUV);
              if(p.a<.1)discard;
              color=mix(color,p.rgb,p.a);
            #endif
            color*=scale.y*decodeMap(light,lightUV);
            #if HAS_GLOSS
              color+=scale.z*decodeMap(gloss,lightUV);
            #endif
            #if HAS_EMIT
              color+=scale.w*decodeMap(emit,lightUV);
            #endif
            gl_FragColor=vec4(color,alpha);
            #include <tonemapping_fragment>
            #include <colorspace_fragment>
          }`
      });
    }
    if(data.encoding==='linear sqrt')renderer.toneMapping=T.AgXToneMapping;
    model.traverse(o=>{
      if(!o.isMesh)return;
      const source=o.material,name=source.name,attrs=o.geometry.attributes;
      const spec={...data.materials?.[name],...source.userData};
      let fades=spec.fade===true;
      for(let node=o;node&&node!==model;node=node.parent){
        if(node.userData.fade||preview&&p1Fade.has(refs.get(node)?.nodes))fades=true;
      }
      const pane=preview&&p1Glass.has(refs.get(source)?.materials);
      const opacity=spec.opacity??(pane?.18:source.opacity);
      const flags={name,side:T.DoubleSide,transparent:fades||!!spec.transparent||source.transparent||opacity<1,
        opacity,depthWrite:opacity>=1&&!source.transparent&&!spec.transparent};
      function fallback(reason){
        console.warn('Room material fallback',o.name,name,reason);
        const color=source.color.clone();
        if(Math.max(color.r,color.g,color.b)<.02)color.setHex(0x9d94a0);
        const mat=new T.MeshBasicMaterial({...flags,color,map:attrs.uv?source.map:null});
        if(fades)fade.push([mat,opacity]);
        o.material=mat;
      }
      // Validate before consulting the material cache. The same source
      // material can be shared by meshes with different UV attributes.
      if(!attrs.uv1||!attrs.uv||!(spec.lightMap||source.lightMap)){
        if(preview)missing++;
        else{
          fallback(!attrs.uv1?'missing UV2':!attrs.uv?'missing UV1':'missing lightmap');return;
        }
      }
      const id=[source.uuid,fades,!!attrs.normal,!!attrs.uv2].join(':');
      if(!variants.has(id)){
        variants.set(id,build(source,spec,o,flags).then(mat=>{
          if(fades)fade.push([mat,opacity]);
          return mat;
        }));
      }
      tasks.push(variants.get(id).then(mat=>{o.material=mat;},err=>fallback(err.message)));
    });
    if(missing)console.warn('P1 preview: '+missing+' meshes without baked UVs or lightmaps, using emissive preview materials');
    await Promise.all(tasks);
    return fade;
  }
  return {ktx,bind};
}
