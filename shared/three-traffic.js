// The Christmas route vehicle rigs in local coordinates (+X forward).
// Geometry is shared. Each instance owns only the materials that change.
import * as T from 'three';

export function vehicles(scene,extras,traffic,sirens,groundHeight,preview){
  const active=new Map(),idle=[];
  const trim=extras.getObjectByName('Trim');
  if(preview&&trim)scene.add(trim);
  // Share the fleet markings even when a pooled sedan changes duty.
  const labels=new Map();
  function sign(root,text,w,h,x,y,z,angle){
    if(!labels.has(text)){
      const cv=document.createElement('canvas');
      cv.width=256;cv.height=64;
      const ctx=cv.getContext('2d');
      ctx.fillStyle=text==='TAXI'?'#ffcd52':text==='POLICE'?'#eeeeea':'#181918';
      ctx.fillRect(0,0,256,64);
      ctx.fillStyle=/TAXI|POLICE/.test(text)?'#151a22':'#ffb548';
      ctx.font='bold 54px sans-serif';ctx.textAlign='center';
      ctx.fillText(text,128,52,244);
      const map=new T.CanvasTexture(cv);
      map.colorSpace=T.SRGBColorSpace;
      labels.set(text,new T.MeshBasicMaterial({map}));
    }
    const panel=new T.Mesh(new T.PlaneGeometry(w,h),labels.get(text));
    panel.position.set(x,y,z);panel.rotation.y=angle;
    root.add(panel);
  }
  function instance(bus){
    const root=extras.getObjectByName(bus?'Bus':'Car').clone();
    const parts={root,bus};
    function part(id,x,y,z=0){
      const o=extras.getObjectByName(id).clone();
      root.add(o);o.position.set(x,y,z);
      return o;
    }
    const r=bus?.115:.091;
    parts.axles=[part(bus?'BusFront':'CarFront',bus?.82:.5376,r),
      part(bus?'BusRear':'CarRear',bus?-.83:-.5376,r)];
    if(bus)parts.doors=[part('BusDoorFront',1.21,0,-.415),part('BusDoorRear',.88,0,-.415)];
    root.traverse(o=>{
      if(!o.isMesh)return;
      const name=o.material.name;
      if(['paint','amber','tail','headlamp','sign'].includes(name)){
        o.material=parts[name]??=o.material.clone();
        if(name==='headlamp')o.material.emissive.set(0xffedc2);
        if(name==='sign')o.material.emissive.set(0xe4a352);
      }
    });
    const bar=new T.Group();
    for(const x of [-1,1]){
      const light=new T.Mesh(new T.BoxGeometry(.115,.055,.17),new T.MeshStandardMaterial({color:x<0?0xc51017:0x1655dc}));
      light.position.set(0,.448,x*.093);bar.add(light);
    }
    root.add(bar);parts.bar=bar;
    if(bus){
      for(const side of [-1,1]){
        sign(root,side>0?'05 DINK DONK':'DGG 05',.49,.083,side*1.345,.789,0,side*Math.PI/2);
        sign(root,'d.gg TRANSIT',.92,.133,-.13,.37,side*.426,side>0?0:Math.PI);
      }
    }else{
      parts.taxi=new T.Group();parts.patrol=new T.Group();
      root.add(parts.taxi,parts.patrol);
      const box=new T.Mesh(new T.BoxGeometry(.27,.088,.14),new T.MeshStandardMaterial({color:0xffba24}));
      box.position.set(0,.46,0);parts.taxi.add(box);
      for(const side of [-1,1]){
        const yaw=side>0?0:Math.PI;
        sign(parts.taxi,'TAXI',.266,.083,0,.46,.072*side,yaw);
        sign(parts.patrol,'POLICE',.49,.115,0,.214,.349*side,yaw);
      }
    }
    parts.color=parts.paint.color.clone();
    return parts;
  }
  return t=>{
    for(const [v,car] of active)if(v.gone||!traffic.includes(v)){
      scene.remove(car.root);idle.push(car);active.delete(v);
    }
    for(const v of traffic){
      if(v.gone)continue;
      let car=active.get(v);
      if(!car){
        const bus=v.type==='bus',i=idle.findIndex(c=>c.bus===bus);
        car=i<0?instance(bus):idle.splice(i,1)[0];
        active.set(v,car);scene.add(car.root);
        car.variant=null;
      }
      const {root,tail,amber,bar}=car;
      const variant=sirens.some(s=>s.v===v)?'patrol':v.type;
      if(variant!==car.variant){
        car.variant=variant;
        car.paint.color.copy(car.color);
        if(variant==='taxi')car.paint.color.set(0xffb019);
        if(variant==='sedan_a')car.paint.color.set(0x953644);
        if(variant==='patrol')car.paint.color.set(0x182338);
        if(car.taxi)car.taxi.visible=variant==='taxi';
        if(car.patrol)car.patrol.visible=variant==='patrol';
      }
      root.position.set(v.u,groundHeight(v.u,v.lane)+.008,v.lane);
      root.rotation.y=v.sign<0?Math.PI:0;
      for(const axle of car.axles)axle.rotation.z=-v.sign*v.u/axle.position.y;
      if(car.doors){
        const angle=v.open?1.38:0;
        car.doors[0].rotation.y=angle;
        car.doors[1].rotation.y=-angle;
      }
      tail.emissive.set(v.lightMode==='brake'?0xff1610:0x620606);
      amber.emissive.set((v.signalling||v.lightMode==='ind')&&Math.floor(t/400)%2===0?0xff9600:0x351202);
      bar.visible=variant==='patrol';
      if(bar.visible)bar.children.forEach((lamp,i)=>{
        lamp.material.emissive.copy(lamp.material.color).multiplyScalar(Math.floor(t/250)%2===i?3:.1);
      });
    }
  };
}
