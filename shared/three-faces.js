// Swap only between draws. UVs, streamed poses and the texture they
// address always belong to one generation. Keep at most two sheets alive.
export function faceBank(gl,create){
  function sheet(){
    const bank=create();
    bank.ensure('NiceMeMe');
    return bank;
  }
  let current=sheet(), warming=null, retired=null, cycles=0, retryAt=0;
  let misses=0, failures=0;
  const pending=bank=>{
    for(const entry of bank.entries.values())if(entry==='pending')return true;
    return false;
  };
  function update(cast,keyOf){
    misses=failures=0;
    if(retired){
      // A late decode still writes to the old sheet.
      if(pending(retired))return;
      gl.deleteTexture(retired.tex);
      retired=null;
    }
    const {full,used}=current.stats();
    if(!warming){
      if((!full && used<current.side*.85)||performance.now()<retryAt)return;
      warming=sheet();
    }
    for(const actor of cast){
      const key=keyOf(actor);
      if(key)warming.ensure(key);
    }
    if(pending(warming))return;
    warming.flushMips();
    retired=current;
    current=warming;
    warming=null;
    cycles++;
    // If even the live cast is large, keep showing the reserved face
    // instead of continually allocating sheets.
    retryAt=performance.now()+15000;
  }
  function face(key){
    const value=current.info(key);
    if(value?.frames)return value;
    if(value===null)failures++;
    else misses++;
    return current.info('NiceMeMe');
  }
  return {update,face,get current(){return current;},
    stats:()=>({...current.stats(),cycles,warming:!!warming,misses,failures})};
}
