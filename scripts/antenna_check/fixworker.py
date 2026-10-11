p = r"C:\WORK\antenna_check\parrun.py"
s = open(p, encoding="utf-8").read()
old = '''def worker(wid, cases, out, results):
    path = make_copy(wid)
    de = ci.DesignEnvironment()
    prj = de.open_project(str(path))'''
new = '''copy_lock = threading.Lock()

def worker(wid, cases, out, results):
    """Startup used to sit outside the try: a failed copy or open killed the thread
    silently and its whole chunk of cases vanished from the results."""
    try:
        with copy_lock:                      # concurrent copies of one source collide
            path = make_copy(wid)
        de = ci.DesignEnvironment()
        prj = de.open_project(str(path))
    except Exception as e:
        with lock:
            print("[w%d] ЗАПУСК НЕ УДАЛСЯ: %s" % (wid, str(e).strip().splitlines()[-1][:140]), flush=True)
            print("[w%d] потеряны варианты: %s" % (wid, ", ".join(n for n, _ in cases)), flush=True)
        for n, o in cases:
            results[n] = dict(error="worker startup failed", params=o)
        return'''
if "ЗАПУСК НЕ УДАЛСЯ" not in s:
    s = s.replace(old, new)
    open(p, "w", encoding="utf-8").write(s)
t = open(p, encoding="utf-8").read()
print("startup guarded:", "ЗАПУСК НЕ УДАЛСЯ" in t, "| copy serialised:", "copy_lock" in t)
