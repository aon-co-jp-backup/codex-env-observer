import argparse, subprocess
from pathlib import Path

EXCLUDE_PARTS={".git","__pycache__",".tmp"}
EXCLUDE_SUFFIXES={".pyc",".tmp",".log"}
def eligible(path):
    p=Path(path)
    return not any(x in p.parts for x in EXCLUDE_PARTS) and not p.name.startswith(".tmp") and p.suffix.lower() not in EXCLUDE_SUFFIXES and p.name not in {".env","secrets.json","research-result.json"}
def candidates(root):
    r=subprocess.run(["git","-C",str(root),"status","--porcelain","-z"],capture_output=True,check=True)
    out=[]
    for entry in r.stdout.decode("utf-8","surrogateescape").split("\0"):
        if entry.startswith("?? "):
            name=entry[3:]
            if eligible(name): out.append(name)
    return out
def main():
    p=argparse.ArgumentParser(description="Find and optionally stage eligible untracked project files")
    p.add_argument("--root",type=Path,default=Path.cwd())
    p.add_argument("--stage",action="store_true",help="stage eligible files")
    a=p.parse_args(); root=a.root.resolve(); files=candidates(root)
    print("\n".join(files) if files else "No eligible untracked files.")
    if a.stage and files: subprocess.run(["git","-C",str(root),"add","--",*files],check=True)
if __name__=="__main__": main()

