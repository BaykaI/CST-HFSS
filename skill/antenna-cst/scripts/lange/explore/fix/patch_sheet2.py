# -*- coding: utf-8 -*-
import io
p = r"C:/WORK/lange/sheet.py"
s = io.open(p, encoding="utf-8").read()


def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:60])
    s = s.replace(a, b)


rep('("самая мелкая сетка", "mask_fdxx")', '("третья сетка", "mask_fdxx")')
rep('("ε в плоскости +0,4", "mask_aniso")', '("ε вдоль платы +0,4", "mask_aniso")')
rep('("перемычка выше на 0,15 мм", "mask_jh30")', '("перемычка выше", "mask_jh30")')
rep('ax.set_yticklabels([lab for lab, _ in rows], fontsize=8.3)', 'ax.set_yticklabels([lab for lab, _ in rows], fontsize=8.0)')
rep('''        ax.text(zoom[0] + 0.15, zoom[3] - 0.2, "область связи по средней линии %s мм\\nвнутренний диаметр изгиба %s мм\\n"
                "4 перемычки" % (ru(ns["L"]), ru(ns["gi"])), ha="left", va="top", fontsize=8.5,''',
    '''        ax.text(zoom[0] + 0.15, zoom[2] + 0.2, "область связи по средней линии %s мм\\nвнутренний диаметр изгиба %s мм\\n"
                "4 перемычки" % (ru(ns["L"]), ru(ns["gi"])), ha="left", va="bottom", fontsize=8.5,''')
rep('''    add("Фаза минус 90°, град. (±5)",''',
    '''    fine = {"ref_fd": "ref_fdx", "mini_mask_fd": "mask_fdxx", "mini_short_fd": "short_fdx", "mini_fold_fd": "fold_fd"}
    fv, fo = [], []
    for d in D:
        r = N.get(fine.get(d["tag"], ""))
        fv.append(("%s / %s" % (ru(r["imb"][0], 2, True), ru(r["imb"][1], 2, True))) if r else "одна сетка")
        fo.append((max(abs(r["imb"][0]), abs(r["imb"][1])) <= 0.5) if r else None)
    add("То же на самой мелкой сетке, дБ (±0,5)", fv, fo)
    add("Фаза минус 90°, град. (±5)",''')
rep('"Сравнение на рабочей сетке частотного решателя (зелёное: требование выполнено, красное: нет)"',
    '"Сравнение, частотный решатель, рабочая сетка (зелёное: требование выполнено, красное: нет)"')
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
