import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path

FAIL = re.compile(r"helper_unknown_error:\s*setup refresh had errors", re.I)
def scan(root: Path):
    files = list(root.rglob("*.jsonl"))
    failures, successes = [], []
    for file in files:
        try:
            for line in file.open(encoding="utf-8", errors="replace"):
                try:
                    obj = json.loads(line)
                except json.JSONDecodeError:
                    continue
                raw = obj.get("timestamp") or obj.get("time")
                try:
                    when = datetime.fromisoformat(raw.replace("Z", "+00:00")) if isinstance(raw, str) else None
                except ValueError:
                    when = None
                payload = json.dumps(obj, ensure_ascii=False)
                if FAIL.search(payload): failures.append(when)
                elif when and ("tool_call_output" in payload or "custom_tool_call_output" in payload):
                    successes.append(when)
        except OSError:
            continue
    failures = sorted(x for x in failures if x)
    successes = sorted(successes)
    outage_count = 0
    recovery_durations = []
    active = None
    for failure in failures:
        if active is None: active = failure
        elif (failure-active).total_seconds() > 300:
            outage_count += 1
            later = [s for s in successes if s >= active]
            if later: recovery_durations.append((later[0]-active).total_seconds())
            active = failure
    if active is not None:
        outage_count += 1
        later = [s for s in successes if s >= active]
        if later: recovery_durations.append((later[0]-active).total_seconds())
    ordered = sorted(recovery_durations)
    return {"format":"codex-env-observer/1", "files_scanned":len(files),
      "failure_records":len(failures), "outage_groups":outage_count,
      "recovered_groups":len(ordered), "observed_recovery_seconds":ordered,
      "median_recovery_seconds":ordered[len(ordered)//2] if ordered else None,
      "current_state":"recovered" if successes and failures and successes[-1] > failures[-1] else "unknown",
      "future_recovery_eta":"unavailable"}

def main():
    p=argparse.ArgumentParser(description="Read-only local Codex session startup failure observer")
    p.add_argument("--sessions",type=Path,default=Path.home()/".codex"/"sessions")
    a=p.parse_args()
    print(json.dumps(scan(a.sessions),indent=2))
if __name__=="__main__": main()
