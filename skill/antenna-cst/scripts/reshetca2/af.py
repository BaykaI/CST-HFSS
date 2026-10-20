import numpy as np
xy = [(4,20),(-4,20),(4,12),(-4,12)] + [(x,y) for y in (4,-4) for x in (20,12,4,-4,-12,-20)] + [(4,-12),(-4,-12),(4,-20),(-4,-20)]
amp = [0.347,0.347,0.726,0.726] + [0.347,0.726,0.943,0.943,0.726,0.347]*2 + [0.726,0.726,0.347,0.347]
xy = np.array(xy, float); w = np.array(amp)
for f in (32, 33.5, 35):
    k = 2*np.pi*f/299.792458
    th = np.radians(np.arange(0, 90.01, 0.25)); out = []
    for phc in (0, 45, 90):
        ph = np.radians(phc)
        u, v = np.sin(th)*np.cos(ph), np.sin(th)*np.sin(ph)
        AF = np.abs((w[None,:]*np.exp(1j*k*(np.outer(u, xy[:,0]) + np.outer(v, xy[:,1])))).sum(1))
        q = 16.7; EP = np.cos(th)**(q/2)       # поле одиночного стержня (ширина ≈33° по мощности)
        for name, F in (("AF", AF), ("AF*EP", AF*EP)):
            g = 20*np.log10(F/F.max()+1e-12)
            i = 1
            while i < len(g)-1 and not (g[i] < g[i-1] and g[i] <= g[i+1]): i += 1
            out.append("%s φ%d: УБЛ %.1f" % (name, phc, g[i:].max()))
    # КНД множителя с ДН элемента (интегрирование по полусфере)
    TH, PH = np.meshgrid(np.radians(np.arange(0, 90, 0.5)), np.radians(np.arange(0, 360, 2)), indexing="ij")
    u, v = np.sin(TH)*np.cos(PH), np.sin(TH)*np.sin(PH)
    AF = (w[None,None,:]*np.exp(1j*k*(u[...,None]*xy[:,0] + v[...,None]*xy[:,1]))).sum(-1)
    U = np.abs(AF)**2*np.cos(TH)**16.7
    D = 4*np.pi*U[0,0]/(U*np.sin(TH)*np.radians(0.5)*np.radians(2)).sum()
    A = 20*64 + 0; Dap = 4*np.pi*A/(299.792458/f)**2
    print(f, "ГГц:", "; ".join(out), "| КНД оценка %.1f дБи, предел апертуры 20×8×8 мм %.1f дБи" % (10*np.log10(D), 10*np.log10(Dap)))
