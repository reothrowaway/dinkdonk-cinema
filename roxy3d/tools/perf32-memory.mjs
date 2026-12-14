import fs from 'node:fs';
export function summarize(events,out,label){
  const names={},samples={},alloc={},modes={},states={},limits={},dumpIDs=new Set();
  let scarce=0,partial=0,missing=0,checkRaster=0,checkRecord=0,drawn=0;
  const last=events.findLast(e=>e.ph==='v'&&e.args?.dumps?.allocators)?.id;
  for(const e of events){
    if(e.ph==='v'&&e.args?.dumps?.allocators){
      dumpIDs.add(e.id);
      if(e.id!==last)continue;
      const a=e.args.dumps.allocators;
      if(a['cc/tile_memory']&&!Object.keys(a).some(k=>k.includes('DesktopNativeWidgetAura')||k.includes('LocationBarView'))){
        alloc.pagePool=(alloc.pagePool||0)+parseInt(a['cc/tile_memory'].attrs.size.value,16);
      }
      for(const [k,obj] of Object.entries(a)){
        for(const [attr,v] of Object.entries(obj.attrs||{}))if(/limit|budget|usage|bytes_used/i.test(attr)&&/cc|gpu/.test(k)){
          const key=k.replace(/0x[0-9a-f]+|[0-9a-f]{8,}/gi,'#')+'/'+attr;
          limits[key]=Math.max(limits[key]||0,parseInt(v.value,16)||0);
        }
        if(!/cc\/|gpu|skia|image|tile|canvas|texture|discardable/i.test(k))continue;
        const key=k.replaceAll(/0x[0-9a-f]+|[0-9a-f]{8,}/gi,'#');
        const size=parseInt(obj.attrs?.size?.value||'0',16);
        alloc[key]=(alloc[key]||0)+size;
      }
    }
    if(e.args?.had_enough_memory_to_schedule_tiles_needed_now===false)scarce++;
    if(e.name==='DroppedFrame'&&e.args?.hasPartialUpdate)partial++;
    if(e.name==='DrawFrame')drawn++;
    if(e.name==='PipelineReporter'&&e.args?.frame_reporter){
      const f=e.args.frame_reporter;
      states[f.state]=(states[f.state]||0)+1;
      if(f.has_missing_content)missing++;
      if(f.checkerboarded_needs_raster)checkRaster++;
      if(f.checkerboarded_needs_record)checkRecord++;
    }
    if(!/TileManager|tile|missing|checker|budget|memory|cache|evict|FrameSequence|DroppedFrame|FrameReport|PipelineReporter|PartialFrame|LostContext|LayerTreeHostImpl::PrepareToDraw|DrawFrame$|SubmitCompositorFrame/.test(e.name))continue;
    names[e.name]=(names[e.name]||0)+1;
    const a=e.args||{};
    if(!samples[e.name]||Object.keys(a).length>Object.keys(samples[e.name]).length)samples[e.name]=a;
    if(/DroppedFrame|PipelineReporter|FrameReport/.test(e.name)){
      const k=e.name+':'+JSON.stringify(a).slice(0,100);
      if(Object.keys(modes).length<40)modes[k]=(modes[k]||0)+1;
    }
  }
  if(label==='wide'||label==='poll1')fs.writeFileSync(out+'-'+label+'-keys.json',JSON.stringify({names,samples,alloc,modes}));
  return {names,states,limits:Object.fromEntries(Object.entries(limits).filter(([k])=>k.includes('tile_manager'))),scarce,drawn,partial,missing,checkRaster,checkRecord,dumps:dumpIDs.size,alloc:Object.fromEntries(Object.entries(alloc).filter(([k,v])=>['gpu','pagePool','cc/image_memory','cc/tile_memory','cc/resource_memory','canvas','cc/image_memory/cache_#/gpu'].includes(k)||(k.startsWith('cc/tile_memory/')&&k.split('/').length<=4&&v>1048576)))};
}
