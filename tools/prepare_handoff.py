#!/usr/bin/env python3
"""Stage public or privately encrypted files for the Vesper handoff workflow."""
import argparse, hashlib, json, pathlib, re
p=argparse.ArgumentParser(description=__doc__)
p.add_argument("tag")
p.add_argument("files", nargs="+", type=pathlib.Path)
mode=p.add_mutually_exclusive_group(required=True)
mode.add_argument("--confirm-public-redistribution", action="store_true", help="public files have cleared redistribution rights")
mode.add_argument("--private-encrypted", action="store_true", help="stage one pre-encrypted 7z archive; no license clearance is asserted")
a=p.parse_args()
if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}",a.tag): p.error("Invalid tag")
if not 1<=len(a.files)<=50: p.error("Choose 1–50 files")
if a.private_encrypted and len(a.files)!=1: p.error("Private mode requires exactly one encrypted 7z archive")
root=pathlib.Path("handoff")
if root.exists(): p.error("handoff already exists; use a clean branch/worktree")
names=set(); total=0
for f in a.files:
    if not f.is_file() or f.is_symlink() or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,199}",f.name) or f.name in names or f.name=="SHA256SUMS.txt": p.error("Invalid or duplicate file: "+str(f))
    if a.private_encrypted:
        with f.open("rb") as src:
            signature=src.read(6)
        if f.suffix.lower() != ".7z" or signature != b"7z\xbc\xaf'\x1c":
            p.error("Private mode requires a 7z archive with the standard signature: "+str(f))
    names.add(f.name)
    size=f.stat().st_size
    if not 0<size<2*1024**3: p.error("Each file must be below 2 GiB")
    total+=size
if total>4*1024**3: p.error("Batch exceeds 4 GiB; split into separate releases")
(root/"parts").mkdir(parents=True)
if a.private_encrypted:
    manifest={
        "tag":a.tag,
        "mode":"private",
        "private_handoff":True,
        "redistribution_verified":False,
        "encryption":{"format":"7z","cipher":"AES-256","names_encrypted":True},
        "files":[]
    }
else:
    manifest={"tag":a.tag,"mode":"public","private_handoff":False,"redistribution_verified":True,"files":[]}
for f in a.files:
    h=hashlib.sha256(); size=0; parts=[]
    with f.open("rb") as src:
        while b:=src.read(80*1024**2):
            name=f"{f.name}.part{len(parts):04d}"
            (root/"parts"/name).write_bytes(b)
            parts.append(name); size+=len(b); h.update(b)
    manifest["files"].append({"name":f.name,"size":size,"sha256":h.hexdigest(),"parts":parts})
(root/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
print("Prepared",len(a.files),"files for",a.tag,"mode="+manifest["mode"])
print("Review manifest and staged file contents BEFORE git push.")
