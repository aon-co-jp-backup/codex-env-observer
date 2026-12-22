import argparse
import json
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path

def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00","Z")
def load(path):
    if not path.exists(): return {"format":"codex-env-observer/2","incidents":[]}
    data=json.loads(path.read_text(encoding="utf-8"))
    if data.get("format") not in ("codex-env-observer/1","codex-env-observer/2"): raise ValueError("unsupported state format")
    return {"format":"codex-env-observer/2","incidents":data.get("incidents",[])}
def save(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_suffix(path.suffix+".tmp")
    temp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    os.replace(temp,path)
def record_failure(path,message):
    data=load(path); item={"id":str(uuid.uuid4()),"started_at":now(),"status":"open","category":"environment","message":message[:500]}
    data["incidents"].append(item); save(path,data); return item
def record_recovery(path,incident_id):
    data=load(path); item=next((x for x in data["incidents"] if x["id"]==incident_id),None)
    if item is None: raise ValueError("incident ID not found")
    if item["status"]!="open": raise ValueError("incident is already closed")
    item["recovered_at"]=now(); item["status"]="recovered"; save(path,data); return item
def report(path):
    data=load(path); closed=[x for x in data["incidents"] if x["status"]=="recovered"]; durations=[]
    for x in closed:
        a=datetime.fromisoformat(x["started_at"].replace("Z","+00:00")); b=datetime.fromisoformat(x["recovered_at"].replace("Z","+00:00"))
        durations.append(round((b-a).total_seconds(),1))
    return {"format":"codex-env-observer/2","incidents":len(data["incidents"]),
      "open_incidents":sum(x["status"]=="open" for x in data["incidents"]),
      "observed_recovery_seconds":durations,"future_recovery_eta":"unavailable"}
def inspect_codex(home):
    sandbox=home/".sandbox"; result={"setup_error":None,"hints":[],"logs_scanned":0}
    try:
        d=json.loads((sandbox/"setup_error.json").read_text(encoding="utf-8"))
        result["setup_error"]={k:d.get(k) for k in ("code","message") if k in d}
    except FileNotFoundError: pass
    except (OSError,json.JSONDecodeError): result["hints"].append("setup_error_unreadable")
    terms={"sharing_violation":("os error 32","sharing violation","used by another process"),
           "access_denied":("os error 5","access denied","setnamedsecurityinfo")}
    try: logs=sorted(sandbox.glob("sandbox*.log"),key=lambda x:x.stat().st_mtime,reverse=True)[:5]
    except OSError: logs=[]
    result["logs_scanned"]=len(logs)
    for p in logs:
        try: body=p.read_text(encoding="utf-8",errors="replace").lower()
        except OSError: continue
        for label, needles in terms.items():
            if any(n in body for n in needles) and label not in result["hints"]: result["hints"].append(label)
    return result
def main():
    p=argparse.ArgumentParser(); p.add_argument("--state",type=Path,default=Path.home()/".codex-env-observer.rjson")
    sub=p.add_subparsers(dest="command",required=True)
    f=sub.add_parser("failure"); f.add_argument("message")
    r=sub.add_parser("recovery"); r.add_argument("incident_id")
    s=sub.add_parser("status"); s.add_argument("--codex-home",type=Path,default=Path.home()/".codex"); s.add_argument("--auto-test",action="store_true")
    a=p.parse_args()
    if a.command=="failure": out=record_failure(a.state,a.message)
    elif a.command=="recovery": out=record_recovery(a.state,a.incident_id)
    else:
        out={**report(a.state),"codex_local":inspect_codex(a.codex_home)}
        from recommendations import advise
        out.update(advise(out))
        if a.auto_test:
            from ai_autotest import run
            out["automatic_tests"]=run()
    print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=="__main__": main()


