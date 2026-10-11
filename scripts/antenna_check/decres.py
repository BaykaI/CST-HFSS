from pathlib import Path
def load(p):
    d=[]
    for line in Path(p).read_text(errors="replace").splitlines():
        t=line.replace(',','.').split()
        if len(t)>=2:
            try: d.append((float(t[0]),float(t[1])))
            except ValueError: pass
    return d
print("%-12s %-28s %s" % ("вариант","резонансы, МГц","что менялось"))
for n, what in (("D_ref","опора"),("D_arm14","плечи 14"),("D_arm20","плечи 20"),
                ("D_arm34","плечи 34"),("D_trap70","трапеция 70"),("D_trap80","трапеция 80"),
                ("D_trap100","трапеция 100"),("D_mea3","меандр 3"),("D_mea9","меандр 9")):
    f = Path(r"C:\WORK\antenna_check\cst_run\dec")/("%s_S11.txt"%n)
    if not f.exists(): continue
    d = load(f)
    res=[round(d[i][0]*1000) for i in range(1,len(d)-1)
         if d[i][1]<d[i-1][1] and d[i][1]<=d[i+1][1] and d[i][1]<-5]
    print("%-12s %-28s %s" % (n, str(res), what))
