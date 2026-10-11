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
for n, what in (("T_ref","опора"),("T_trap60","трапеция 60"),("T_trap80","трапеция 80"),
                ("T_brB76","ветвь B 76"),("T_brB96","ветвь B 96"),("T_cap6","ёмкость 6"),
                ("T_cap12","ёмкость 12"),("T_wb3","линия 3"),("T_wb10","линия 10")):
    f = Path(r"C:\WORK\antenna_check\cst_run\two2")/("%s_S11.txt"%n)
    if not f.exists(): continue
    d = load(f)
    res=[round(d[i][0]*1000) for i in range(1,len(d)-1)
         if d[i][1]<d[i-1][1] and d[i][1]<=d[i+1][1] and d[i][1]<-5]
    print("%-12s %-28s %s" % (n, str(res), what))
