"""Join the two CDP snapshots to PNG headers and the layer packs' placement records."""
import gzip
import json
from pathlib import Path
import re
import struct
from urllib.parse import unquote, urlsplit

ART = Path("roxy3d")
OUT = ART/"qa-night/a19"
PACKS = {"out10t":"manifest.json", "out10tm":"marquee.json", "out10tl":"leader.json",
         "out10tps":"props.json", "out10titems":"manifest.json", "out10tpoll":"manifest.json"}


def dims(file):
    with file.open("rb") as f:
        header=f.read(24)
    assert header[:8]==b"\x89PNG\r\n\x1a\n"
    return list(struct.unpack(">II",header[16:24]))


def catalogue():
    result={}
    for pack,manifest in PACKS.items():
        root=ART/pack
        def walk(v,keys):
            if isinstance(v,list):
                for i,item in enumerate(v): walk(item,keys+[str(i)])
            if not isinstance(v,dict):return
            file=v.get("file")
            if isinstance(file,str) and file.endswith(".png") and (root/file).is_file():
                two=v.get("file_2x",file[:-4]+"@2x.png")
                selected=root/two if isinstance(two,str) and (root/two).is_file() else root/file
                rec=result.setdefault((root/file).as_posix(),{"source":selected.as_posix(),"native":dims(selected),"placements":[]})
                props={k:v[k] for k in ["name","parent","x","y","w","h","rect","z_index","depth","blend","frames","fps","phase","grid","columns","rows","anim"] if k in v}
                rec["placements"].append({"key":".".join(keys),**props})
            for k,val in v.items():walk(val,keys+[k])
        walk(json.loads((root/manifest).read_bytes()),[])
        # Some manifests reference alternate plates or individual files by bare path.
        for file in sorted(root.rglob("*@2x.png")):
            key=file.as_posix().replace("@2x.png",".png")
            result.setdefault(key,{"source":file.as_posix(),"native":dims(file),"placements":[]})
    return result


def group(row,parents):
    chain=[]
    while row:
        chain.append(" ".join([row["name"],row.get("id",""),row.get("cls",""),row.get("src",""),row.get("item","")]).lower())
        row=parents.get(row.get("parent"))
    s=" / ".join(chain)
    for pattern,label in [(r"bubbles|bubble |tether","screen-space chat"),
        (r"proploop","stepped sheet"),(r"mqfade|marquee_body|mqband","camera-faded or depth-banded marquee/glass"),
        (r"rain2|rainfg|video loop|mist ","weather or light video"),(r"\bw (?:|street)|\bwalker\b|\bbod\b|\bnpc\b","actor or accessory"),
        (r"walltop|occ_|bgimg|mqdry","static room plate or depth crop"),(r"poll-|pscr|projector","poll state or hardware"),
        (r"pigeon|beam-a|beam-b|tv-flicker|street_states|lifefx","street animation"),
        (r"soda|nachos|led|marq|poster","sign, lamp or poster"),(r"out10titems","item pack"),
        (r"vehicle|veh|spray|taxi|sedan|bus_","traffic"),(r"skyfx|wetfx","weather or sky")]:
        if re.search(pattern,s):return label
    return "page paint"


def register(name,catalog):
    with gzip.open(OUT/("inventory-"+name+".json.gz"),"rt",encoding="utf-8") as f:
        scene=json.load(f)
    rows=scene["rows"]
    parents={r["bid"]:r for r in rows}
    layers={}
    for layer in scene["layers"]:
        layers.setdefault(layer.get("backendNodeId"),[]).append(layer["layerId"])
    orders=sorted({r["order"] for r in rows})
    neighbours={order:((orders[i-1] if i else None),(orders[i+1] if i+1<len(orders) else None)) for i,order in enumerate(orders)}
    for row in rows:
        css=row["css"]
        row["family"]=group(row,parents)
        row["ccLayerIds"]=layers.get(row["bid"],[])
        row["precedingFollowingPaintGroups"]=neighbours[row["order"]]
        paths=[row["src"]]+re.findall(r'url\(["\']?([^)"\']+)',css.get("background-image") or "")
        images=[]
        for uri in filter(None,paths):
            filename=unquote(urlsplit(uri).path).lstrip("/")
            if not filename.startswith("roxy3d/"):continue
            local=Path(filename).resolve()
            if not local.is_relative_to(ART.resolve()) or not local.is_file():continue
            key=local.relative_to(Path.cwd()).as_posix().replace("@2x.png",".png")
            if key in catalog: images.append({"use":uri,"nativeAtHighDensity":catalog[key]["native"],"key":key})
        row["images"]=images
    with gzip.open(OUT/("paint-register-"+name+".json.gz"),"wt",encoding="utf-8") as f:
        json.dump(scene,f,separators=(",",":"))


if __name__=="__main__":
    catalog=catalogue()
    (OUT/"pack-register.json").write_text(json.dumps(catalog,indent=2),encoding="utf-8")
    for mode in ["0-wide","0-follow","1-wide","1-follow"]:register(mode,catalog)
    print(len(catalog),"PNG variants; four paint and compositor registers")
