from pathlib import Path
p = Path(r"C:\WORK\diel\cst\batch.py"); s = p.read_text(encoding="utf-8")
s = s.replace("def worker(cases_path, wid):", "def worker(cases_path, wid, dc=False):")
s = s.replace("m = cl.run_case(de, tag, over)", "m = cl.run_case(de, tag, over, dc=dc)")
s = s.replace('''def main(cases_path, n):
    (ROOT / "runs").mkdir(exist_ok=True)
    procs = []
    for k in range(n):
        procs.append(subprocess.Popen([PY, "-u", __file__, "worker", cases_path, str(k)], cwd=str(ROOT)))
        time.sleep(3)''', '''def main(cases_path, n, ndc=0):
    """n локальных рабочих + ndc фронтендов кластера (каждый шлёт по одной точке на DC)."""
    (ROOT / "runs").mkdir(exist_ok=True)
    procs = []
    for k in range(ndc):
        procs.append(subprocess.Popen([PY, "-u", __file__, "worker", cases_path, "d%d" % k, "dc"], cwd=str(ROOT)))
        time.sleep(3)
    for k in range(n):
        procs.append(subprocess.Popen([PY, "-u", __file__, "worker", cases_path, str(k)], cwd=str(ROOT)))
        time.sleep(3)''')
s = s.replace('''        worker(sys.argv[2], sys.argv[3])
    else:
        main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 2)''', '''        worker(sys.argv[2], sys.argv[3], dc=len(sys.argv) > 4 and sys.argv[4] == "dc")
    else:
        # python batch.py cases.json N_local [N_dc]
        main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 2,
             int(sys.argv[3]) if len(sys.argv) > 3 else 0)''')
p.write_text(s, encoding="utf-8")
print(s.count("dc=dc"), s.count("ndc"))
