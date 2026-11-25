# Quasi-static finite-volume solver for N coplanar strips on a microstrip substrate (units: h = 1)
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as spl
ETA=376.730
def cheb(a,b,n):
    i=np.arange(n+1); return a+(b-a)*(1-np.cos(np.pi*i/n))/2
def grow(x0,d0,xmax,r=1.18,dmax=0.5):
    xs=[]; x=x0; d=d0
    while x<xmax:
        x+=d; xs.append(min(x,xmax)); d=min(d*r,dmax)
    if xs[-1]-(xs[-2] if len(xs)>1 else x0) < 0.3*d0: xs.pop(-2) if len(xs)>1 else None
    return np.array(xs)
def grid(N,w,s,t,n=14,box=12.0):
    edges=[]; x=-(N*w+(N-1)*s)/2
    xs=[np.array([x])]; strips=[]
    for k in range(N):
        seg=cheb(x,x+w,n); strips.append((x,x+w)); xs.append(seg[1:]); x+=w
        if k<N-1:
            seg=cheb(x,x+s,n); xs.append(seg[1:]); x+=s
    core=np.concatenate(xs); d0=core[1]-core[0]
    right=grow(core[-1],d0,core[-1]+box); left=-grow(-core[0],d0,-core[0]+box)[::-1]
    X=np.concatenate([left,core,right])
    # y: substrate 0..1 graded to top, then strip thickness, then air
    dy0=min(d0*2, 0.02)
    down=1-grow(0,dy0,1.0,r=1.18,dmax=0.08)[::-1]   # nodes from 0.. below 1
    down[0]=0.0
    Y=[down,np.array([1.0])]
    ytop=1.0
    if t>0:
        Y.append(1+cheb(0,t,6)[1:]); ytop=1+t
    Y.append(grow(ytop,dy0,ytop+box))
    Y=np.concatenate(Y)
    return X,Y,strips
def solve(N,w,s,er,t=0.0,volts=None,n=14):
    X,Y,strips=grid(N,w,s,t,n)
    nx,ny=len(X),len(Y); dx=np.diff(X); dy=np.diff(Y)
    yc=(Y[:-1]+Y[1:])/2
    res={}
    idx=np.arange(nx*ny).reshape(nx,ny)
    # conductor mask
    fixed=np.zeros((nx,ny),bool); val={}
    fixed[0,:]=fixed[-1,:]=True; fixed[:,0]=fixed[:,-1]=True
    cond=np.zeros((nx,ny),int)-1
    eps_=1e-9
    for k,(a,b) in enumerate(strips):
        ix=np.where((X>=a-eps_)&(X<=b+eps_))[0]; iy=np.where((Y>=1-eps_)&(Y<=1+t+eps_))[0]
        cond[np.ix_(ix,iy)]=k
    fixed|=cond>=0
    out={}
    for name,e_sub in (("d",er),("a",1.0)):
        e=np.where(yc<1.0,e_sub,1.0)[None,:]*np.ones((nx-1,ny-1))
        # horizontal edges (i,j)-(i+1,j), j=1..ny-2
        gx=np.zeros((nx-1,ny)); gx[:,1:-1]=(e[:,:-1]*dy[None,:-1]+e[:,1:]*dy[None,1:])/(2*dx[:,None])
        gy=np.zeros((nx,ny-1)); gy[1:-1,:]=(e[:-1,:]*dx[:-1,None]+e[1:,:]*dx[1:,None])/(2*dy[None,:])
        r1=idx[:-1,:].ravel(); c1=idx[1:,:].ravel(); v1=gx.ravel()
        r2=idx[:,:-1].ravel(); c2=idx[:,1:].ravel(); v2=gy.ravel()
        r=np.concatenate([r1,c1,r2,c2]); c=np.concatenate([c1,r1,c2,r2]); v=-np.concatenate([v1,v1,v2,v2])
        K=sp.coo_matrix((v,(r,c)),shape=(nx*ny,nx*ny)).tocsr()
        K=K-sp.diags(np.asarray(K.sum(axis=1)).ravel())
        free=~fixed.ravel(); Kff=K[free][:,free].tocsc(); Kfd=K[free][:,~free]
        lu=spl.splu(Kff)
        out[name]=(K,lu,Kfd,free)
    def cap(volt):
        cs=[]
        for name in ("d","a"):
            K,lu,Kfd,free=out[name]
            phi=np.zeros(nx*ny); pv=np.zeros((nx,ny))
            for k in range(N): pv[cond==k]=volt[k]
            phi[~free]=pv.ravel()[~free]
            phi[free]=lu.solve(-Kfd@phi[~free])
            cs.append(phi@(K@phi))
        return cs
    return cap
def modes(N,w,s,er,t=0.0,n=14):
    cap=solve(N,w,s,er,t,n=n)
    ce=cap([1]*N); co=cap([(-1)**k for k in range(N)])
    # per line: energy phiKphi = 2*C_line (two lines)
    Ze=ETA/np.sqrt(ce[0]/2*ce[1]/2); Zo=ETA/np.sqrt(co[0]/2*co[1]/2)
    return Ze,Zo,ce[0]/ce[1],co[0]/co[1]
def single(w,er,t=0.0,n=20):
    cap=solve(1,w,0.1,er,t,n=n); c=cap([1]); return ETA/np.sqrt(c[0]*c[1]), c[0]/c[1]
if __name__=="__main__":
    for n in (10,14,20):
        print("single w/h=1 er=9.9 n=%d:"%n, single(1.0,9.9,n=n))
    print("single w/h=0.1 er=9.9:", single(0.1,9.9))
    # UCL surface case: er 7.8, h 1.26, w .15, s .10
    for n in (10,14,20): print("UCL pair n=%d"%n, modes(2,0.15/1.26,0.10/1.26,7.8,n=n), "expect 179.17 51.69 4.633 4.554")
