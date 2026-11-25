import numpy as np, sys
from scipy.optimize import fsolve
sys.path.insert(0, sys.argv[1])
from fd import modes
NN=16
def synth(N,er,Ze_t,Zo_t,t=0.0,x0=(0.1,0.07)):
    def f(p):
        w,s=np.exp(p); Ze,Zo,ee,eo=modes(N,w,s,er,t,n=NN); return [Ze/Ze_t-1,Zo/Zo_t-1]
    p=fsolve(f,np.log(x0),xtol=1e-4); w,s=np.exp(p); return w,s,modes(N,w,s,er,t,n=NN)
def rep(tag,N,w,s,m):
    Ze,Zo,ee,eo=m; print(f"{tag}: N={N} w/h={w:.4f} s/h={s:.4f}  Ze={Ze:.1f} Zo={Zo:.1f} Z0={np.sqrt(Ze*Zo):.1f} C={-20*np.log10((Ze-Zo)/(Ze+Zo)):.2f} dB ee={ee:.2f} eo={eo:.2f} total W/h={N*w+(N-1)*s:.3f}",flush=True)
print("--- A. alumina 9.9, N=4, t=0")
w,s,m=synth(2,9.9,176.22,52.61); rep("pair target Ou (176.2/52.6)",2,w,s,m)
m4=modes(4,w,s,9.9,n=NN); rep("  same w,s as real 4-strip",4,w,s,m4)
w,s,m=synth(4,9.9,120.71,20.71); rep("direct 4-strip target 3.01 dB",4,w,s,m)
rep("Grebennikov W/h .107 S/h .071 er 9.6",4,0.107,0.071,modes(4,0.107,0.071,9.6,n=NN))
rep("Microwaves101 15 mil alumina 1.25/1.25 mil",4,1.25/15,1.25/15,modes(4,1.25/15,1.25/15,9.9,n=NN))
rep("Microwaves101 gap 1.0 mil",4,1.25/15,1.0/15,modes(4,1.25/15,1.0/15,9.9,n=NN))
print("--- B. He & Tentzeris RO4003C h=0.51 w=0.12 s=0.09 N=6")
for t in (0.0,0.017,0.035):
    rep(f"t={t} mm",6,0.12/0.51,0.09/0.51,modes(6,0.12/0.51,0.09/0.51,3.55,t/0.51,n=NN))
print("--- C. designs, direct N-strip target, 2.9 dB centre (122.94/20.33), t=0")
for er in (2.2,3.0,3.55,6.15,9.9):
    for N in (4,6):
        try:
            w,s,m=synth(N,er,122.94,20.33,x0=(0.15,0.08) if N==4 else (0.2,0.15)); rep(f"er={er}",N,w,s,m)
        except Exception as e: print("fail",er,N,e)
print("--- D. with metal thickness")
for (er,h,t,lab) in ((3.0,0.127,0.018,"er3.0 h0.127 Cu18"),(3.0,0.254,0.018,"er3.0 h0.254 Cu18"),(3.55,0.254,0.035,"er3.55 h0.254 Cu35"),(3.55,0.508,0.035,"er3.55 h0.508 Cu35"),(9.9,0.254,0.004,"er9.9 h0.254 Au4"),(9.9,0.381,0.004,"er9.9 h0.381 Au4"),(9.9,0.635,0.004,"er9.9 h0.635 Au4"),(3.78,0.254,0.004,"quartz3.78 h0.254 Au4")):
    for N in (4,6):
        try:
            w,s,m=synth(N,er,122.94,20.33,t/h,x0=(0.12,0.08) if N==4 else (0.2,0.15)); rep(lab,N,w,s,m); print(f"      -> w={w*h*1000:.0f} um, s={s*h*1000:.0f} um, total width={(N*w+(N-1)*s)*h*1000:.0f} um, L(12.6 GHz)={299.79/(4*12.6*(np.sqrt(m[2])+np.sqrt(m[3]))/2):.2f} mm",flush=True)
        except Exception as e: print("fail",lab,N,e)
