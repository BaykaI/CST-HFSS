import hashlib, zipfile, os
from pathlib import Path
D=Path(r"C:\Users\Константин\Desktop\Антенны в продакшн\Vivaldi_2.4GHz_91x171")
P=Path(r"C:\WORK\prod\viv24\pkg\Vivaldi_2.4GHz_91x171")
Z=Path(r"C:\WORK\prod\out\Vivaldi_2.4GHz_91x171.zip")
def h(b): return hashlib.md5(b).hexdigest()
def tree(root):
    r={}
    for p in root.rglob("*"):
        if p.is_file(): r[str(p.relative_to(root)).replace("\\","/")]=h(p.read_bytes())
    return r
d=tree(D); p=tree(P)
z={}
with zipfile.ZipFile(Z) as zf:
    names=zf.namelist()
    print("zip first names:", names[:3], "count", len(names))
    for n in names:
        if n.endswith("/"): continue
        z[n]=h(zf.read(n))
# strip prefix
pref=os.path.commonprefix(list(z.keys()))
print("zip prefix:", pref)
zz={}
for k,v in z.items():
    kk=k.split("/",1)[1] if k.startswith("Vivaldi_2.4GHz_91x171/") else k
    zz[kk]=v
for name,a,b in [("desk vs pkg",d,p),("desk vs zip",d,zz),("pkg vs zip",p,zz)]:
    only_a=set(a)-set(b); only_b=set(b)-set(a)
    diff=[k for k in set(a)&set(b) if a[k]!=b[k]]
    print(name, "count",len(a),len(b),"onlyA",sorted(only_a)[:10],"onlyB",sorted(only_b)[:10],"diff",diff[:10])
