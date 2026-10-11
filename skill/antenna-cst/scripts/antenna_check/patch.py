import re
p = r"C:\WORK\antenna_check\sweep2.py"
s = open(p, encoding="utf-8").read()
if "def run_series" not in s:
    head, tail = s.split('print("=== feasibility pre-check ===", flush=True)', 1)
    tail = 'print("=== feasibility pre-check ===", flush=True)' + tail
    tail = "\n".join("    " + l if l.strip() else l for l in tail.splitlines())
    s = head + "def run_series(CASES, OUT):\n" + tail + "\n\nif __name__ == '__main__':\n    run_series(CASES, OUT)\n"
    # de-duplicate: connection must stay module level, that's fine
    open(p, "w", encoding="utf-8").write(s)
    print("sweep2.py made importable")
else:
    print("already patched")
