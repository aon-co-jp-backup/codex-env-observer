import json
import sys
from pathlib import Path

def normalize_cursor(payload):
    name=str(payload.get("hook_event_name","unknown"))
    status=str(payload.get("status",""))
    state="failure" if status.lower() in ("error","failed","failure","aborted") else "healthy" if status.lower() in ("completed","success","healthy") else "unknown"
    return {"schema":"open-easy-diag/1","provider":"cursor","event":name,"state":state,
            "workspace_count":len(payload.get("workspace_roots",[])),
            "message":str(payload.get("error",""))[:300]}

def main():
    try: payload=json.load(sys.stdin)
    except (json.JSONDecodeError,UnicodeDecodeError):
        print("invalid Cursor hook JSON",file=sys.stderr); return 2
    event=normalize_cursor(payload)
    path=Path.home()/".open-easy-diag"/"events.rjson"
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("a",encoding="utf-8") as f: f.write(json.dumps(event,ensure_ascii=False)+"\n")
    return 0
if __name__=="__main__": raise SystemExit(main())
