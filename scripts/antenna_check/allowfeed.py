p = r"C:\WORK\antenna_check\parrun.py"
s = open(p, encoding="utf-8").read()
old = '    p["L_feed"] = round(max(49.0, need), 1)'
new = ('    # L_feed is a FREE parameter when given explicitly; the rule is only a fallback\n'
       '    if "L_feed" not in p:\n'
       '        p["L_feed"] = round(max(49.0, need), 1)')
if 'if "L_feed" not in p' not in s:
    s = s.replace(old, new); open(p, "w", encoding="utf-8").write(s)
print("L_feed override allowed:", 'if "L_feed" not in p' in open(p, encoding="utf-8").read())
