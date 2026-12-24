// Height map of both rooms from above, 5 cm a cell. Run it in the page's console (or over CDP) with the rooms loaded, save the text as ras.json.
(async()=>{const R=__threeRoom;const G=.05;
function raster(root,[x0,x1,z0,z1],off,ymax,skip){const W=Math.round((x1-x0)/G),H=Math.round((z1-z0)/G),A=new Float32Array(W*H).fill(-9);root.updateMatrixWorld(true);const V=root.position.constructor,a=new V,b=new V,c=new V;
 root.traverse(o=>{if(!o.isMesh||o.isInstancedMesh||!o.geometry.attributes.position)return;for(let n=o;n;n=n.parent)if(/^(Cataclysm|Car |City|Sky|Cloud|Snowfall|BlizzardRoad|Corridor)/.test(n.name))return;if(o.name==='Screen')return;
  const g=o.userData.fullGeometry||o.geometry,p=g.attributes.position,ix=g.index,M=o.matrixWorld;const n=ix?ix.count:p.count;
  for(let i=0;i<n;i+=3){const I=ix?[ix.array[i],ix.array[i+1],ix.array[i+2]]:[i,i+1,i+2];a.fromBufferAttribute(p,I[0]).applyMatrix4(M);b.fromBufferAttribute(p,I[1]).applyMatrix4(M);c.fromBufferAttribute(p,I[2]).applyMatrix4(M);for(const q of [a,b,c]){q.x-=off[0];q.z-=off[1];}
   if(Math.min(a.y,b.y,c.y)>ymax)continue;const mx=Math.min(a.x,b.x,c.x),Mx=Math.max(a.x,b.x,c.x),mz=Math.min(a.z,b.z,c.z),Mz=Math.max(a.z,b.z,c.z);if(Mx<x0||mx>x1||Mz<z0||mz>z1)continue;
   const d=(b.z-c.z)*(a.x-c.x)+(c.x-b.x)*(a.z-c.z);if(Math.abs(d)<1e-9)continue;
   for(let j=Math.max(0,Math.floor((mz-z0)/G));j<=Math.min(H-1,Math.floor((Mz-z0)/G));j++)for(let k=Math.max(0,Math.floor((mx-x0)/G));k<=Math.min(W-1,Math.floor((Mx-x0)/G));k++){const x=x0+(k+.5)*G,z=z0+(j+.5)*G,l=((b.z-c.z)*(x-c.x)+(c.x-b.x)*(z-c.z))/d,m=((c.z-a.z)*(x-c.x)+(a.x-c.x)*(z-c.z))/d;if(l<-.01||m<-.01||l+m>1.01)continue;const y=l*a.y+m*b.y+(1-l-m)*c.y;if(y<ymax&&y>A[j*W+k])A[j*W+k]=y;}}});
 return {W,H,x0,z0,d:[...A].map(v=>v<-1?-1:Math.round(v*100)/100)};}
return JSON.stringify({lobby:raster(R.lobbyRoot,[-1,14,0,11],[0,0],2.4),hall:raster(R.audRoot,[0,17.5,0,24],[3.35,-21.7473488],2.9)});})()
