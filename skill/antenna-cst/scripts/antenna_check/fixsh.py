p = r"C:\WORK\antenna_check\lcf.py"
lines = open(p, encoding="utf-8").read().splitlines()
out = []
for ln in lines:
    if ln.startswith('H("shorting strip"'):
        out.append('H("shorting strip", br("Sh", "x_sh", "x_sh+w_sh", "0", "h_gap+2") +')
        out.append('  chr(10) + \'Solid.Add "L:Gnd", "L:Sh"\')')
        continue
    if ln.strip().startswith("chr(10)"):
        continue
    out.append(ln)
txt = "\n".join(out)
open(p, "w", encoding="utf-8").write(txt)
import ast; ast.parse(txt)
print("синтаксис ok")
