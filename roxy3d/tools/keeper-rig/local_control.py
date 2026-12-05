"""QA-only transport to OBS's official local request API, with the native public listener off."""
import base64
import ctypes as C
import hashlib
import hmac
import json
import os
from pathlib import Path
import secrets
import sys
import threading
import queue

job = Path(os.environ["A24_PRIVATE"])
sys.path.insert(0, str(job / "obs-python-lib"))
from websockets.sync.server import serve
from websockets.exceptions import ConnectionClosed

class Call(C.Structure):
    _fields_ = [("stack", C.c_void_p), ("size", C.c_size_t), ("capacity", C.c_size_t), ("fixed", C.c_bool)]

class Response(C.Structure):
    _fields_ = [("code", C.c_uint), ("comment", C.c_void_p), ("data", C.c_void_p)]

lib = C.CDLL("obs.dll")
def api(name, result, *args):
    func = getattr(lib, name)
    func.restype, func.argtypes = result, args
    return func

ptr, string, data = C.c_void_p, C.c_char_p, C.POINTER(Call)
handler = api("obs_get_proc_handler", ptr)
invoke = api("proc_handler_call", C.c_bool, ptr, string, data)
put = api("calldata_set_data", None, data, string, ptr, C.c_size_t)
get = api("calldata_get_data", C.c_bool, data, string, ptr, C.c_size_t)
release = api("bfree", None, ptr)
allowed = set("""
GetStats GetVersion GetCurrentProgramScene GetSceneCollectionList GetProfileList GetStreamStatus
GetRecordStatus GetRecordDirectory StartRecord StopRecord GetInputSettings GetInputList
GetSceneItemList GetSceneItemId GetGroupSceneItemList GetSceneList GetCurrentSceneTransition GetVideoSettings
GetSourceFilterList SetSourceFilterEnabled SetSceneItemIndex SetSourceFilterSettings GetSourceScreenshot
GetSceneItemEnabled GetSceneItemTransform SetSceneItemTransform SetSceneItemEnabled SetCurrentProgramScene
SetCurrentSceneTransition CreateSceneItem RemoveSceneItem GetSourceFilter SetInputSettings SetCurrentSceneCollection
""".split())
def native(req):
    method = req["requestType"]
    if method not in allowed:
        return {"requestType":method,"requestStatus":{"result":False,"code":204,"comment":"Outside A24 QA controls"}}
    cd, ph = Call(), ptr()
    try:
        if not invoke(handler(), b"obs_websocket_api_get_ph", C.byref(cd)) or not get(C.byref(cd), b"ph", C.byref(ph), C.sizeof(ph)):
            raise RuntimeError("OBS request API unavailable")
    finally:
        release(cd.stack)
    cd, raw = Call(), ptr()
    try:
        for key, value in [(b"request_type",method.encode()),(b"request_data",json.dumps(req.get("requestData",{})).encode())]:
            put(C.byref(cd),key,value,len(value)+1)
        if not invoke(ph,b"call_request",C.byref(cd)) or not get(C.byref(cd),b"response",C.byref(raw),C.sizeof(raw)) or not raw.value:
            raise RuntimeError("OBS request failed")
        ans=C.cast(raw,C.POINTER(Response)).contents
        try:
            result={"requestType":method,"requestStatus":{"result":ans.code==100,"code":ans.code}}
            if ans.comment: result["requestStatus"]["comment"]=C.string_at(ans.comment).decode()
            if ans.data: result["responseData"]=json.loads(C.string_at(ans.data))
            return result
        finally:
            release(ans.comment);release(ans.data);release(raw)
    finally:
        release(cd.stack)

def digest(s):
    return base64.b64encode(hashlib.sha256(s.encode()).digest()).decode()

def client(ws):
    if ws.remote_address[0]!="127.0.0.1": return
    salt,challenge=secrets.token_urlsafe(24),secrets.token_urlsafe(24)
    def send(op,d): ws.send(json.dumps({"op":op,"d":d},separators=(",",":")))
    try:
        send(0,{"obsWebSocketVersion":"5","rpcVersion":1,"authentication":{"salt":salt,"challenge":challenge}})
        msg=json.loads(ws.recv(timeout=5))
        if msg.get("op")!=1 or not hmac.compare_digest(msg["d"].get("authentication",""),digest(digest(os.environ["A24_AUTH"]+salt)+challenge)):
            ws.close(4009);return
        send(2,{"negotiatedRpcVersion":1})
        subscriptions[ws] = msg["d"].get("eventSubscriptions",0)
        for payload in ws:
            msg=json.loads(payload); d=msg["d"]
            if msg["op"]==6:
                send(7,{**native(d),"requestId":d["requestId"]})
            elif msg["op"]==8:
                results=[]
                variables={}
                for req in d["requests"]:
                    for field,key in req.get("inputVariables",{}).items():
                        req.setdefault("requestData",{})[field]=variables[key]
                    result=native(req);results.append(result)
                    if result["requestStatus"]["result"]:
                        for field,key in req.get("outputVariables",{}).items():
                            variables[key]=result["responseData"][field]
                    if d.get("haltOnFailure") and not result["requestStatus"]["result"]:break
                send(9,{"requestId":d["requestId"],"results":results})
    except ConnectionClosed:
        pass
    finally:
        subscriptions.pop(ws,None)

# Native OBS events with the same subscription bits and body as obs-websocket.
# Queue outside the OBS callback so a stalled client cannot block the UI thread.
subscriptions = {}
events = queue.Queue()
EventFn = C.CFUNCTYPE(None, C.c_uint64, string, string, ptr)
@EventFn
def capture(intent, event_type, payload, _):
    if event_type in (b'SceneTransitionStarted', b'SceneTransitionEnded', b'InputSettingsChanged', b'CurrentSceneCollectionChanged',
                      b'CurrentSceneCollectionChanging', b'SceneItemCreated', b'SceneItemRemoved', b'SceneItemEnableStateChanged'):
        events.put((intent,event_type.decode(),json.loads(payload or b'{}')))

class EventHook(C.Structure):
    _fields_ = [('callback',EventFn),('priv_data',ptr)]

hook = EventHook(capture,None)
def set_hook(method):
    cd, ph = Call(), ptr()
    try:
        if not invoke(handler(),b'obs_websocket_api_get_ph',C.byref(cd)) or not get(C.byref(cd),b'ph',C.byref(ph),C.sizeof(ph)):
            raise RuntimeError('Missing native event API')
    finally:
        release(cd.stack)
    cd, cb = Call(), C.cast(C.pointer(hook),ptr)
    try:
        put(C.byref(cd),b'callback',C.byref(cb),C.sizeof(cb))
        if not invoke(ph, method, C.byref(cd)): raise RuntimeError('Missing native event registration')
    finally:
        release(cd.stack)

def forward():
    while True:
        entry = events.get()
        if entry is None: return
        intent, kind, payload = entry
        for ws, mask in list(subscriptions.items()):
            if mask & intent:
                try: ws.send(json.dumps(dict(op=5,d=dict(eventType=kind,eventIntent=intent,eventData=payload))))
                except ConnectionClosed: pass

server=None
def script_load(settings):
    global server
    if os.environ.get("A24_ARM") not in ("A","B"): return
    server=serve(client,"127.0.0.1",18787,subprotocols=["obswebsocket.json"],origins=[None],compression=None)
    set_hook(b'register_event_callback')
    threading.Thread(target=forward,daemon=True).start()
    threading.Thread(target=server.serve_forever,daemon=True).start()

def script_unload():
    if server:
        set_hook(b'unregister_event_callback')
        events.put(None)
        server.shutdown()
