import numpy as np
z = np.load(r"C:\WORK\viv\work\arr8q_S.npz")
f, S = z["f"], z["S"]
i0 = np.argmin(abs(f - 14.25))
A = S[i0]
err = np.abs(A - A.T)
big = np.abs(A) > 10 ** (-40 / 20)
print("частот %d, %.2f..%.2f ГГц" % (len(f), f[0], f[-1]))
print("взаимность на 14.25: макс |Smn-Snm| = %.4f, относит. (где |S|>-40 дБ) = %.3f" % (err.max(), (err[big] / np.abs(A[big])).max()))
# энергия: сумма |S|^2 по столбцу <= 1
p = (np.abs(S) ** 2).sum(axis=1)
print("сумма |S_m,n|^2 по m (отраж.+связь): мин %.3f макс %.3f (должно быть < 1)" % (p.min(), p.max()))
