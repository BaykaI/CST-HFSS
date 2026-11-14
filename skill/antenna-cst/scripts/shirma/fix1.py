p=open('p_meas.py',encoding='utf-8').read()
def rep(a,b):
    global p
    assert a in p, a[:50]
    p=p.replace(a,b)
rep("ex, ey = 176, yc + 100","ex, ey = 176, yc + 94")
rep("d.text(ex + a_ * 0.56 * ct + 5, ey + a_ * 0.56 * st + 16, 'a', 16, 'bi', NAVY, check=False)","d.text(ex + a_ * 0.8 * ct - 12, ey + a_ * 0.8 * st - 7, 'a', 16, 'bi', NAVY, check=False)")
rep("d.text(ex + 56, ey - 9, 'τ', 14, 'i', NAVY, check=False)","d.text(ex + 55, ey - 9, 'τ', 14, 'i', NAVY, check=False)")
rep("mfit(ex, yc + 216,","mfit(ex, yc + 203,")
rep("d.text(ex, yc + 246, 'коэффициент эллиптичности и осевое отношение, дБ', d.fit('коэффициент эллиптичности и осевое отношение, дБ', 262, 11.5), 'r', GREY, 'm')","d.text(ex, yc + 236, 'коэффициент эллиптичности, осевое отношение', d.fit('коэффициент эллиптичности, осевое отношение', 250, 11.5), 'r', GREY, 'm')")
rep("d.text(kx + kw / 2 - 10, flo - 5,","d.text(kx + kw / 2 - 50, flo - 5,")
open('p_meas.py','w',encoding='utf-8').write(p)
