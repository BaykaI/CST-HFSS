p = r"C:\WORK\antenna_check\parrun.py"
s = open(p, encoding="utf-8").read()
if "L_par" not in s:
    s = s.replace('gap_cpw=0.9, w_feed=1.6, w_gnd=2.0, feed_gap=0.5)',
                  'gap_cpw=0.9, w_feed=1.6, w_gnd=2.0, feed_gap=0.5,\n'
                  '            L_par=48.0, alpha_par=35.0, w_par=2.5)')
    s = s.replace('L_feed=55.9', 'L_feed=55.9')
    open(p, "w", encoding="utf-8").write(s)
print("parasite params in FULL:", "L_par" in open(p, encoding="utf-8").read())
