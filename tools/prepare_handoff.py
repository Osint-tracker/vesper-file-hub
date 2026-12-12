#!/usr/bin/env python3
"""Stage explicitly cleared files for the public Vesper handoff workflow."""
import argparse, hashlib, json, pathlib, re
p=argparse.ArgumentParser(description=__doc__)
p.add_argument("tag")
p.add_argument("files", nargs="+", type=pathlib.Path)
p.add_argument("--confirm-public-redistribution", action="store_true", required=True)
a=p.parse_args()
if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}",a.tag): p.error("Invalid tag")
if not 1<=len(a.files)<=50: p.error("Choose 1–50 files")
root=pathlib.Path("handoff")
if root.exists(): p.error("handoff already exists; use a clean branch/worktree")
names=set(); total=0
for f in a.files:
    if not f.is_file() or f.is_symlink() or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,199}",f.name) or f.name in names or f.name=="SHA256SUMS.txt": p.error("Invalid or duplicate file: "+str(f))
    names.add(f.name)
    size=f.stat().st_size
    if not 0<size<2*1024**3: p.error("Each file must be below 2 GiB")
    total+=size
if total>4*1024**3: p.error("Batch exceeds 4 GiB; split into separate releases")
(root/"parts").mkdir(parents=True)
manifest={"tag":a.tag,"redistribution_verified":True,"files":[]}
for f in a.files:
    h=hashlib.sha256(); size=0; parts=[]
    with f.open("rb") as src:
        while b:=src.read(80*1024**2):
            name=f"{f.name}.part{len(parts):04d}"
            (root/"parts"/name).write_bytes(b)
            parts.append(name); size+=len(b); h.update(b)
    manifest["files"].append({"name":f.name,"size":size,"sha256":h.hexdigest(),"parts":parts})
(root/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
print("Prepared",len(a.files),"files for",a.tag)
print("Review manifest and staged file contents BEFORE git push.")
