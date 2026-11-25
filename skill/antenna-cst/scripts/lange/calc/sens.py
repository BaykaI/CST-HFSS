import numpy as np, sys
sys.path.insert(0, sys.argv[1])
from fd import modes
from scipy.special import ellipk
from scipy.optimize import brentq
def rep(tag,N,w,s,h,er,t):
    Ze,Zo,ee,eo=modes(N,w/h,s/h,er,t/h,n=16)
    print(f"{tag}: w={w*1e3:.1f} s={s*1e3:.1f} um -> Z0={np.sqrt(Ze*Zo):.1f} C={-20*np.log10((Ze-Zo)/(Ze+Zo)):.2f} dB ee={ee:.2f} eo={eo:.2f}",flush=True)
print("alumina 0.381, Au 4 um, N=4")
for d in (0,+0.0025,-0.0025):   # over/under-etch: width +d, gap -d
    rep(f"dw={d*1e3:+.1f}",4,0.034+d,0.031-d,0.381,9.9,0.004)
print("alumina 0.254, Au 4 um, N=4")
for d in (0,+0.0025,-0.0025):
    rep(f"dw={d*1e3:+.1f}",4,0.022+d,0.022-d,0.254,9.9,0.004)
for er in (9.6,9.9,10.2): rep(f"er={er}",4,0.034,0.031,0.381,er,0.004)
for h in (0.361,0.381,0.401): rep(f"h={h}",4,0.034,0.031,h,9.9,0.004)
print("RO4350B 0.508 Cu35 N=4 and N=6, underetch")
for d in (0,-0.02,-0.03):
    rep(f"N4 dw={d*1e3:+.0f}",4,0.145+d,0.061-d,0.508,3.55,0.035)
    rep(f"N6 dw={d*1e3:+.0f}",6,0.053+d,0.096-d,0.508,3.55,0.035)
print("PCB by-request rules 80/80 um, RO4350B 0.508 Cu35")
rep("N4 80/80",4,0.08,0.08,0.508,3.55,0.035); rep("N6 80/80",6,0.08,0.08,0.508,3.55,0.035); rep("N8 80/80",8,0.08,0.08,0.508,3.55,0.035)
rep("N6 100/100 h=0.762",6,0.1,0.1,0.762,3.55,0.035); rep("N4 100/100 h=0.762",4,0.1,0.1,0.762,3.55,0.035)
def cohn(Ze,Zo,er):
    k=brentq(lambda k: 188.3/np.sqrt(er)*ellipk(1-k*k)/ellipk(k*k)-Ze,1e-9,1-1e-12)
    sb=Zo*np.sqrt(er)*np.arctanh(k)/296.1; R=np.sqrt((k-sb)/(1/k-sb)); return sb,2/np.pi*(np.arctanh(R)-sb*np.arctanh(R/k))
for er in (3.0,3.55):
    sb,wb=cohn(122.94,20.33,er); print("Cohn 2.9 dB er",er,"s/b=%.3f w/b=%.3f; s=0.1: b=%.2f w=%.3f ; s=0.064: b=%.2f w=%.3f"%(sb,wb,0.1/sb,wb*0.1/sb,0.064/sb,wb*0.064/sb))
    # sensitivity to s (prepreg thickness) at fixed w,b : analysis via forward Cohn
    def fwd(w_b,s_b,er):
        # solve k from w/b
        f=lambda k: (2/np.pi*(np.arctanh(np.sqrt((k-s_b)/(1/k-s_b)))-s_b*np.arctanh(np.sqrt((k-s_b)/(1/k-s_b))/k)))-w_b
        k=brentq(f,s_b+1e-9,1-1e-12)
        Ze=188.3/np.sqrt(er)*ellipk(1-k*k)/ellipk(k*k); Zo=296.1*s_b/(np.sqrt(er)*np.arctanh(k)); return Ze,Zo
    b=0.1/sb; w=wb*b
    for s in (0.085,0.1,0.115):
        Ze,Zo=fwd(w/b,s/b,er); print("   s=%.3f: Z0=%.1f C=%.2f dB"%(s,np.sqrt(Ze*Zo),-20*np.log10((Ze-Zo)/(Ze+Zo))))
