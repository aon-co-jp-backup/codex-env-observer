"""Run diagnostic recommendation tests and emit an AI-readable result."""
import json
import subprocess
import sys

def run():
    p=subprocess.run([sys.executable,"-m","unittest","test_recommendations","test_diag"],capture_output=True,text=True)
    return {"schema":"open-easy-diag-test/1","status":"passed" if p.returncode==0 else "failed",
            "exit_code":p.returncode,"command":["python","-m","unittest","test_recommendations","test_diag"],
            "summary":next((x.strip() for x in (p.stderr+p.stdout).splitlines() if x.startswith("Ran ")), ""),
            "details":(p.stderr+p.stdout)[-4000:]}
def main():
    result=run(); print(json.dumps(result,ensure_ascii=False,indent=2))
    raise SystemExit(result["exit_code"])
if __name__=="__main__": main()
