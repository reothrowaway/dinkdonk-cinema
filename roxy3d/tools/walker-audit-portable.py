"""Prepare or restore only the A21 portable OBS profile and collection."""
import json
import re
import shutil
import sys
from pathlib import Path

root = Path("../standby/roxy3d/qa-night/obs-portable").resolve()
cfg = root / "config/obs-studio"
out = Path("roxy3d/qa-night/a21").resolve()
profile = cfg / "basic/profiles/A21"
scene = cfg / "basic/scenes/A21.json"
back = out / "portable-backup"
if sys.argv[1] == "restore":
    for name in ("global.ini", "user.ini", "plugin_config/obs-websocket/config.json"):
        shutil.copyfile(back / name, cfg / name)
        assert (back / name).read_bytes() == (cfg / name).read_bytes()
    for p in (scene, scene.with_suffix(".json.bak")):
        p.unlink(missing_ok=True)
    if profile.exists():
        assert profile.resolve() == cfg / "basic/profiles/A21"
        shutil.rmtree(profile)
    print("Restored portable INIs and websocket config.")
    sys.exit()
assert not (scene.exists() or profile.exists() or back.exists())
for name in ("global.ini", "user.ini", "plugin_config/obs-websocket/config.json"):
    (back/name).parent.mkdir(exist_ok=True,parents=True)
    shutil.copyfile(cfg/name,back/name)
conn = json.loads((back/"plugin_config/obs-websocket/config.json").read_text())
conn.update(server_port=18787, server_enabled=True)
assert not conn["auth_required"]
(cfg/"plugin_config/obs-websocket/config.json").write_text(json.dumps(conn))
shutil.copytree(cfg / "basic/profiles/QA", profile)
ini = profile / "basic.ini"
settings = ini.read_text(encoding="utf-8-sig")
for key,val in {"Name":"A21","OutputCX":"1920","OutputCY":"1080","FPSNum":"30","FPSDen":"1","FPSInt":"30","FPSCommon":"30","FilePath":out.as_posix(),"RecFilePath":out.as_posix(),"FFFilePath":out.as_posix()}.items():
    settings = re.sub(rf"^{key}=.*",lambda _:key+"="+val,settings,flags=re.M)
ini.write_text(settings,encoding="utf-8")
s = json.loads((cfg / "basic/scenes/OwnerCopy2.json").read_text(encoding="utf-8-sig"))
s["name"] = "A21"
for x in s["sources"]:
    if x["id"] == "browser_source":
        room = {"Browser":"lobby","Browser 3":"auditorium"}[x["name"]]
        x["settings"].update(url=f"http://127.0.0.1:18788/{room}.html?everyone=1&fit=cover&relay=127.0.0.1%3A18781&bridge=127.0.0.1%3A18782&flybridge=127.0.0.1%3A18782&walk=ref",width=2560,height=1440,fps_custom=True,fps=30,shutdown=False)
    if x["id"] == "ffmpeg_source":
        assert Path(x["settings"]["local_file"]).is_file()
scene.write_text(json.dumps(s),encoding="utf-8")
