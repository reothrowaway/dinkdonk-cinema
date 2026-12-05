"""Apply the approved Christmas manifest fields while assembling the final pack."""
import argparse
import copy
import json
from pathlib import Path

ART=Path(__file__).resolve().parent
REVIEW=ART/'xmas'/'fixes05'

def christmas_fields():
    wiring=json.loads((ART/'xmas/tree04/wiring.json').read_bytes())
    tree=copy.deepcopy(wiring['xmas']['tree'])
    drops=[m for m in tree['moves'] if m['kind']=='gnome' and m['from']==[12.2,6.1]]
    if len(drops)!=1:raise ValueError('Expected exactly one native bench gnome')
    drops[0].pop('to',None);drops[0].pop('route',None)
    tree['obstacles']=wiring['routeAnchors']['obstacles']
    if len(tree['obstacles'])!=12:raise ValueError('Expected the 12 tested crown strips')
    return {'weather':'snow','xmas':{'tree':tree,'items_pack':'out10xitems'}}

def apply(manifest,tree06=False):
    fields=json.loads((ART/'xmas/tree06/wiring.json').read_bytes()) if tree06 else christmas_fields()
    manifest['weather']=fields['weather']
    manifest['xmas']={**manifest.get('xmas',{}),**fields['xmas']}
    if tree06:
        manifest['claw']={**manifest['claw'],**fields['claw']}
        layer=json.loads((ART/'xmas/tree06/layer.json').read_bytes())
        indices=[i for i,row in enumerate(manifest['render_layers']) if row.get('name')=='christmas_tree']
        if len(indices)!=1:raise ValueError('Assemble exactly one independent winter tree layer first')
        manifest['render_layers'][indices[0]]={**manifest['render_layers'][indices[0]],**layer}
    return manifest

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--final-manifest',type=Path)
    parser.add_argument('--tree06',action='store_true',help='Install the reviewed full-size tree and the west claw approach.')
    args=parser.parse_args()
    if args.final_manifest:
        p=args.final_manifest
        manifest=json.loads(p.read_bytes())
        if not (manifest.get('base') and manifest.get('render_layers')):raise ValueError('Assemble runtime layers first')
        tmp=p.with_suffix('.partial');tmp.write_text(json.dumps(apply(manifest,args.tree06),indent=2));tmp.replace(p)
    else:
        if args.tree06:parser.error('--tree06 requires an assembled --final-manifest')
        REVIEW.mkdir(exist_ok=True,parents=True)
        (REVIEW/'manifest-fields.json').write_text(json.dumps(apply({}),indent=2))
if __name__=='__main__':main()
