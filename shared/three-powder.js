import * as T from 'three';

// Restore the powder that was painted into the Christmas camera material.
// Follow the actual coping and rails, including the three stepped street roofs.
export function snowCaps(){
  const positions=[],colors=[],indices=[];
  function drift(x,z,h,dx,dz,r){
    const len=Math.hypot(dx,dz),steps=Math.ceil(len*32),sides=14;
    const start=positions.length/3;
    for(let i=0;i<=steps;i++){
      const t=i/steps,u=t*len;
      const lump=.87+.13*Math.sin(u*8+x)+.08*Math.sin(u*17+z)+.035*Math.sin(u*42);
      const k=r*lump*Math.sqrt(Math.min(1,Math.min(t,1-t)*len/r));
      for(let j=0;j<=sides;j++){
        const a=Math.PI*2*j/sides,up=Math.sin(a),side=Math.cos(a);
        const ridge=k*(1+.07*Math.sin(a*3+9*u)+.05*Math.cos(21*u-a*4));
        positions.push(x+t*dx-side*ridge*dz/len,h+up*ridge*.69,z+t*dz+side*ridge*dx/len);
        const sky=.075+.18*Math.max(0,up);
        const lamp=Math.pow(Math.max(0,side*.8+up*.6),3)*(.48+.24*Math.sin(5.5*u+x));
        const texture=.92+.13*Math.sin(u*14+side*2)+.066*Math.cos(43*u+up*4);
        colors.push((sky+lamp)*texture,(sky*1.08+lamp*.41)*texture,(sky*1.95+lamp*.29)*texture);
        if(i&&j){
          const n=start+i*(sides+1)+j,b=n-sides-1;
          indices.push(n,n-1,b,b,n-1,b-1);
        }
      }
    }
  }
  drift(-.11,8.7,3.28,0,-8.89,.24);
  drift(-5,8.68,3.27,4.96,0,.20);
  drift(-.11,-.22,3.36,17,0,.25);
  drift(3.62,-.69,5.91,9,0,.155);
  drift(-.94,3.55,5.015,0,4,.119);
  drift(-.74,.44,4.515,0,2.71,.105);
  drift(-.16,10.14,1.42,3.04,0,.191);
  drift(2.84,10.16,1.415,0,-1.06,.14);
  drift(-2,16.55,1.31,5.2,0,.17);
  drift(3.2,16.55,1.43,4.9,0,.17);
  drift(8.1,16.55,1.53,5.9,0,.17);
  drift(15.06,1.73,.859,0,7.36,.174);
  drift(15,9.045,.851,2.5,0,.165);
  drift(18.04,-.96,2.71,0,7.4,.155);
  const geo=new T.BufferGeometry();
  geo.setAttribute('position',new T.Float32BufferAttribute(positions,3));
  geo.setAttribute('color',new T.Float32BufferAttribute(colors,3));
  geo.setIndex(indices);
  const mesh=new T.Mesh(geo,new T.MeshBasicMaterial({vertexColors:true,side:T.DoubleSide}));
  mesh.name='RoofPowder';
  return mesh;
}
