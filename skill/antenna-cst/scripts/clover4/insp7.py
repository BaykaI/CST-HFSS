import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from crun import *
path = os.path.abspath(sys.argv[1]); P = json.load(open(sys.argv[2]))["P"]
f, s = read(path, S11, P)
for i in range(0, len(f), len(f)//10):
    z = 50*(1+s[i])/(1-s[i]); print(round(f[i],3), f"{z.real:8.1f} {z.imag:+8.1f}j")
