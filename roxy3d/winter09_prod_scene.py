"""Prepare the owner-approved exterior practical and the actor-free production camera."""
import json
import sys
from pathlib import Path
import bpy
ART=Path(__file__).resolve().parent
sys.path.insert(0,str(ART))
from winter_render26 import Circuits,capture,setup
WORK=ART/'xmas/prod09'
SOURCE=ART.parents[1]/'standby/roxy3d/lobby104/bundle104/bundle/pipe/production.json'
GROUPS={'09_train','09_deer','09_santa','09_snowman','09_icicle'}

def alley(sc):
    pool=sc.objects['D3 alley service pool']
    lens=next(o for o in sc.objects if 'grimy bulkhead light glass' in o.name)
    before=pool.data.energy
    pool.data=pool.data.copy();pool.data.energy=before*.5
    # The door and bulkhead moved east during Brief 95. Keep the practical on its lens.
    pool.location.x=lens.matrix_world.translation.x
    for slot in lens.material_slots:
        mat=slot.material.copy();slot.material=mat
        for node in mat.node_tree.nodes:
            if node.type in ('BSDF_PRINCIPLED','EMISSION'):
                node.inputs['Emission Strength' if node.type=='BSDF_PRINCIPLED' else 'Strength'].default_value*=.5
    names=('cinema alley masonry','service alley','shutter','deliveries lettering','emergency exit','alley downpipe','drainpipe wall strap','exit landing','bulkhead light','doorstop brick','exit push bar','external exit','exit lit housing')
    receivers=[o for o in sc.objects if o.type in ('FONT','MESH','CURVE') and any(v in o.name.lower() for v in names)]
    # Restore the missing return wall for shadow rays at the cutaway. This keeps
    # interior sources out of the alley without consuming another Cycles link set.
    wall=bpy.data.meshes.new('Alley partition')
    wall.from_pydata([(13.09,y,z) for y,z in ((-9.16,-.08),(.20,-.08),(.20,2.60),(-9.16,2.60))],[],[(0,1,2,3)])
    blocker=bpy.data.objects.new('Production | cutaway alley shadow blocker',wall)
    sc.collection.objects.link(blocker)
    for prop in ('camera','glossy','diffuse','transmission','volume_scatter'):
        setattr(blocker,'visible_'+prop,False)
    sky=sc.objects['D3 alley bounced sky'];sky.data=sky.data.copy();sky.data.energy=75
    sky.data.color=(.22,.40,1.)
    # Neutralize the orange masonry albedo locally. Preserve the procedural mortar and roughness.
    for o in receivers:
        if not any(k in o.name.lower() for k in ('masonry','shutter','service alley','exit landing')):continue
        for slot in o.material_slots:
            if not slot.material or not slot.material.use_nodes:continue
            mat=slot.material.copy();slot.material=mat;nt=mat.node_tree
            for node in list(nt.nodes):
                if node.type!='BSDF_PRINCIPLED':continue
                pin=node.inputs['Base Color'];mix=nt.nodes.new('ShaderNodeMixRGB')
                mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(.42,.65,.95,1)
                if pin.is_linked:nt.links.new(pin.links[0].from_socket,mix.inputs[1])
                else:mix.inputs[1].default_value=pin.default_value
                nt.links.new(mix.outputs[0],pin)
    return dict(pool_watts_before=before,pool_watts_after=pool.data.energy,lens_emission_multiplier=.5,
                lens_world=list(lens.matrix_world.translation),exterior_receivers=len(receivers))

def main():
    sc=bpy.context.scene;setup(sc)
    circuits=Circuits(sc,json.loads(SOURCE.read_bytes())['brief104'])
    circuits.set(0)
    proof=alley(sc)
    from winter09_prod_east import finish
    finish(sc)
    cars=[o for o in sc.objects if o.get('cloud_group')=='09_train' and not o.hide_render]
    assert len(cars)==4
    for o in cars:
        for slot in o.material_slots:
            if slot.material and 'toy lit window' in slot.material.name:
                slot.material.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=12
    proof['four_train_cars']=[o.name for o in cars]
    hide={}
    for o in sc.objects:
        g=o.get('cloud_group')
        if g in GROUPS and not o.hide_render:
            o.hide_render=True;hide[g]=hide.get(g,0)+1
        if g in ('xmas_tree','corridor_standee_1','corridor_standee_2','xmas_festoon') and o.type!='LIGHT':
            o.visible_camera=False
    proof['page_actors_removed']=hide
    assert hide=={'09_deer':2,'09_santa':1,'09_snowman':1,'09_icicle':4,'09_train':4},hide
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(WORK/'production.blend'),compress=True)
    (WORK/'scene-proof.json').write_text(json.dumps(proof,indent=2))
    dest=WORK/'draft';dest.mkdir(exist_ok=True)
    for i in range(49):
        circuits.set(i);capture(sc,'phase-%02d'%i,dest,384,12)
if __name__=='__main__':main()
