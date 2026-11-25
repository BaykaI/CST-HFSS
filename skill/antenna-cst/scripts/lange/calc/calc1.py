import numpy as np
from scipy.special import ellipk
from scipy.optimize import brentq
c0=299.792458
def ou_fwd(Ze,Zo,N):
    Z0=np.sqrt(Ze*Zo*(Ze+Zo)**2/((Ze+(N-1)*Zo)*(Zo+(N-1)*Ze)))
    C=(N-1)*(Ze**2-Zo**2)/((N-1)*(Ze**2+Zo**2)+2*Ze*Zo)
    return Z0,C
def ou_inv(C,Z0,N):
    q=np.sqrt(C**2+(1-C**2)*(N-1)**2)
    Zo=Z0*np.sqrt((1-C)/(1+C))*(N-1)*(1+q)/((C+q)+(N-1)*(1-C))
    Ze=Zo*(C+q)/((N-1)*(1-C))
    return Ze,Zo
def pozar4(C,Z0):
    Ze=Z0*(4*C-3+np.sqrt(9-8*C**2))/(2*C*np.sqrt((1-C)/(1+C)))
    Zo=Z0*(4*C+3-np.sqrt(9-8*C**2))/(2*C*np.sqrt((1+C)/(1-C)))
    return Ze,Zo
print("== synthesis")
for dB in (3.0103,3.0,2.9,2.8,2.7,2.5):
    C=10**(-dB/20)
    for N in (2,4,6,8):
        Ze,Zo=ou_inv(C,50,N); Z0,Cc=ou_fwd(Ze,Zo,N)
        kp=(Ze-Zo)/(Ze+Zo)
        print(f"{dB:6.3f} dB C={C:.4f} N={N}: Z0e={Ze:7.2f} Z0o={Zo:6.2f}  back Z0={Z0:.3f} C={Cc:.4f}  pair k={kp:.4f} ({-20*np.log10(kp):.2f} dB) sqrt={np.sqrt(Ze*Zo):.1f}")
    print("   pozar N=4:", "%.2f %.2f"%pozar4(C,50))
print("== capacitance model check (N conductors, adjacent coupling only)")
# pair: Ce=Cex, Co=Cex+2Cm ; N-line: each line has N/2 strips; total: 2 outer strips, N-2 inner
def capmodel(Ze,Zo,N):
    # normalised capacitances ~ 1/Z (equal velocities)
    Ce=1/Ze; Co=1/Zo; Cex=Ce; Cm=(Co-Ce)/2; Cin=Cex-Cex*Cm/(Cex+Cm)
    CeN=Cex+(N/2-1)*Cin; CoN=CeN+2*(N-1)*Cm
    return 1/CeN,1/CoN
for N in (4,6):
    Ze,Zo=ou_inv(2**-0.5,50,N); zeN,zoN=capmodel(Ze,Zo,N)
    print(N, "ZeN=%.2f ZoN=%.2f Z0=%.3f C=%.4f"%(zeN,zoN,np.sqrt(zeN*zoN),(zeN-zoN)/(zeN+zoN)), " formula:", Ze*(Ze+Zo)/((N-1)*Zo+Ze), Zo*(Ze+Zo)/((N-1)*Ze+Zo))
print("== bandwidth of single section")
def bw(C0dB,lim):
    C=10**(-C0dB/20); f=np.linspace(0.3,1.7,140001); th=np.pi/2*f
    s31=C**2*np.sin(th)**2/(1-C**2*np.cos(th)**2); s21=(1-C**2)/(1-C**2*np.cos(th)**2)
    cdb=-10*np.log10(s31); tdb=-10*np.log10(s21)
    ok=f[cdb<=lim]; imb=np.abs(cdb-tdb)
    return (ok.max()-ok.min())*100
def imb_band(C0dB,f1=10.7,f2=14.5):
    C=10**(-C0dB/20); f0=(f1+f2)/2; f=np.linspace(f1,f2,2001); th=np.pi/2*f/f0
    s31=C**2*np.sin(th)**2/(1-C**2*np.cos(th)**2); s21=(1-C**2)/(1-C**2*np.cos(th)**2)
    d=-10*np.log10(s31)+10*np.log10(s21)   # coupled minus through (dB loss difference)
    return d.min(),d.max(), -10*np.log10(s31).max(), -10*np.log10(s31).min()
for c in (3.0103,3.0,2.9,2.8,2.7,2.5):
    print(c,"dB: BW(coupled<=3.3)=%.0f%% BW(<=3.5)=%.0f%%"%(bw(c,3.3),bw(c,3.5)), " Ku 10.7-14.5: (coupled-through) dB min/max %.2f %.2f ; coupled loss %.2f..%.2f"%imb_band(c))
print("== lengths 12.6 GHz")
for e in (6.5,7.5,2.9,3.0,2.6,3.55,2.75,3.66,2.2):
    print(e, "L=%.2f mm"%(c0/(4*12.6*np.sqrt(e))))
for f in (10.7,12.6,14.5): print(f,"stripline 3.55: %.2f"%(c0/(4*f*np.sqrt(3.55))))
print("== shortening (Hirota applied to modes)")
w0=2*np.pi*12.6e9
for (Ze,Zo,th) in ((120.71,20.71,45),(120.71,20.71,60),(120.71,20.71,30)):
    t=np.radians(th); print(th,"deg: Ze'=%.1f Zo'=%.1f Cg=%.3f pF Cm=%.3f pF"%(Ze/np.sin(t),Zo/np.sin(t),np.cos(t)/(w0*Ze)*1e12,np.cos(t)/(2*w0)*(1/Zo-1/Ze)*1e12))
L=(120.71+20.71)/(2*w0); print("lumped: L=%.3f nH Cg=%.3f pF Cm=%.3f pF"%(L*1e9,1/(w0*120.71)*1e12,(1/20.71-1/120.71)/(2*w0)*1e12))
# Podell check 9 GHz 17 ohm
w9=2*np.pi*9e9; Ze=17*np.sqrt((1+.7071)/(1-.7071)); Zo=17**2/Ze; t=np.radians(45)
print("Podell 17 ohm 9 GHz: Cm=%.3f Cg=%.3f pF"%(np.cos(t)/(2*w9)*(1/Zo-1/Ze)*1e12,np.cos(t)/(w9*Ze)*1e12))
print("== Cohn broadside")
def cohn(Ze,Zo,er):
    f=lambda k: 188.3/np.sqrt(er)*ellipk(1-k*k)/ellipk(k*k)-Ze
    k=brentq(f,1e-9,1-1e-12)
    sb=Zo*np.sqrt(er)*np.arctanh(k)/296.1
    R=np.sqrt((k-sb)/(1/k-sb)); wb=2/np.pi*(np.arctanh(R)-sb*np.arctanh(R/k))
    return k,sb,wb
for name,(Ze,Zo) in {"3dB":(120.71,20.71),"8.34dB":(74.78,33.43),"2.7dB":(127.3,19.64)}.items():
    for er in (2.2,3.0,3.55,5.9,9.9):
        k,sb,wb=cohn(Ze,Zo,er)
        print(name,er,"s/b=%.3f w/b=%.3f"%(sb,wb), " s=0.1mm: b=%.2f w=%.3f mm"%(0.1/sb,wb*0.1/sb))
print("== tandem", np.sin(2*np.arcsin(np.sin(np.radians(22.5)))), -20*np.log10(np.sin(np.radians(22.5))))
k=10**(-8.34/20); print("8.34: Ze=%.2f Zo=%.2f"%(50*np.sqrt((1+k)/(1-k)),50*np.sqrt((1-k)/(1+k))))
print("== XPD")
for (a,d) in ((1,3),(0.5,3),(0.5,1),(1,5),(0.3,2)):
    g=10**(-a/20); dl=np.radians(d); x=(1+g*g+2*g*np.cos(dl))/(1+g*g-2*g*np.cos(dl)); r=(np.sqrt(x)-1)/(np.sqrt(x)+1)
    print(a,"dB",d,"deg: XPD=%.1f dB, AR=%.2f dB"%(10*np.log10(x), 20*np.log10((1+ 1/np.sqrt(x))/(1-1/np.sqrt(x)))))
print("== wire L", 0.2*0.3*(np.log(4*0.3/0.025)-0.75), "X(0.13nH,12.6)=",w0*0.13e-9)
