import sys,json; sys.path.insert(0,__import__("os").environ.get("CLOVER4_ROOT", __import__("os").path.dirname(__import__("os").path.abspath(__file__)))); from crun import *
k=int(sys.argv[1]); tag=sys.argv[2]; step=int(sys.argv[3]) if len(sys.argv)>3 else 30
L=[json.loads(l) for l in open(f'runs/{tag}.jsonl')]; b=min(L,key=lambda r:r['c']); P=b['P']
print('лучшая #',b['n'],{x:P[x] for x in ('Lx','Ly','Wx','Wy','rr','wr','hr','kap')})
p=os.path.join(ROOT,f'clover_A{k}_{tag}.cst')
T='1D Results\Probes\E-Farfield\E_Field (Farfield) (Spherical) (0 0 10000)(Theta) [1]'
f,s=read(p,S11,P); fe,t=read(p,T,P); _,ph=read(p,T.replace('(Theta)','(Phi)'),P)
m=metrics(k,f,s,fe,t,ph)
for i in range(0,len(f),step):
  j=min(range(len(fe)),key=lambda q:abs(fe[q]-f[i]))
  z=50*(1+s[i])/(1-s[i]); print(f'{f[i]:.3f} VSWR {m["_vs"][i]:5.2f} Z {z.real:6.1f}{z.imag:+6.1f}j  AR {m["_ar"][j]:5.1f}')
