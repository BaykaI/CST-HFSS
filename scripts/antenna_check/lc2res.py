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
for n, what in (("E_ref","опора"),("E_trap80","трапеция 80"),("E_trap85","трапеция 85"),
                ("E_trap95","трапеция 95"),("E_arm18","плечи 18"),("E_arm22","плечи 22"),
                ("E_arm32","плечи 32"),("E_cap3.5","ёмкость 3.5"),("E_cap6.5","ёмкость 6.5"),("E_ind2.5","индукт 2.5"),("E_ind6.0","индукт 6.0")):
    f = Path(r"C:\WORK\antenna_check\cst_run\lc2")/("%s_S11.txt"%n)
    if not f.exists(): continue
    d = load(f)
    res=[round(d[i][0]*1000) for i in range(1,len(d)-1)
         if d[i][1]<d[i-1][1] and d[i][1]<=d[i+1][1] and d[i][1]<-5]
    print("%-12s %-28s %s" % (n, str(res), what))
