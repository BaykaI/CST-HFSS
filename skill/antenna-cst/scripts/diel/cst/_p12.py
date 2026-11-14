# -*- coding: utf-8 -*-
"""analyze4: брать только серию R_ (плотная частотная сетка), добавить группы занижения и смещений."""
from pathlib import Path

p = Path(r"C:\WORK\diel\cst\analyze4.py")
s = p.read_text(encoding="utf-8")
old = 'M = {d.name: load(d.name) for d in sorted(RUNS.iterdir()) if d.is_dir() and not d.name.startswith("t_")}'
assert old in s
s = s.replace(old, 'M = {d.name[2:]: load(d.name) for d in sorted(RUNS.iterdir()) if d.is_dir() and d.name.startswith("R_")}')
old = '''         ("Перекос стыка 1 (клин)",'''
assert old in s
s = s.replace(old, '''         ("Щель по пояску: глубина занижения вне пояска", ["gU002", "gL002", "gL005", "gL005_r10", "gL005_r200",
                                                         "gL010_r10", "gL010", "gL010_r200", "gL010_w3", "gL020_r10"]),
         ("Перекос стыка 1 (клин)",''')
s = s.replace('''("Смещение пластины", ["dx050", "dx100", "dy050", "dy100", "dy100e"]),''',
              '''("Смещение пластины", ["dx020", "dx025", "dx050", "dx100", "dy050", "dy100", "dy100e", "dx050_e98", "dy050_e98"]),''')
s = s.replace('''"gU002": None''', '')
old = '''"gU005": "5 мкм",'''
s = s.replace(old, '''"gU002": "2 мкм, плоский торец", "gL002": "2 мкм, занижение 0,03", "gL005": "5 мкм, занижение 0,03",
        "gL005_r10": "5 мкм, занижение 0,01", "gL005_r200": "5 мкм, занижение 0,2", "gL010_r10": "10 мкм, занижение 0,01",
        "gL010_r200": "10 мкм, занижение 0,2", "gL010_w3": "10 мкм, поясок 3 мм", "gL020_r10": "20 мкм, занижение 0,01",
        "dx020": "x 0,02", "dx025": "x 0,025", "dx050_e98": "x 0,05, ε 9,8", "dy050_e98": "y 0,05, ε 9,8",
        "gU005": "5 мкм",''')
# в таблицу - ещё пиковые ошибки (важно для запертых мод)
old = '''lines = ["| Группа | Вариант | max\\\\|S11\\\\| пустой, дБ | потери+утечка max, дБ | Δε′, % | ΔtgΔ·10³ | после поправки | L1 оценка / факт, мм |",
         "|---|---|---|---|---|---|---|---|"]'''
assert old in s, "hdr"
s = s.replace(old, '''lines = ["| Группа | Вариант | max\\\\|S11\\\\| пустой, дБ | потери+утечка max, дБ | Δε′ медиана / пик, % | ΔtgΔ·10³ медиана / пик | после поправки | L1 оценка / факт, мм |",
         "|---|---|---|---|---|---|---|---|"]


def peaks(m):
    e = m["_eps"]
    n = len(e)
    sl = slice(n // 20, n - n // 20)
    de = 100 * (e.real / m["params"]["eps"] - 1)
    dt = 1e3 * (-e.imag / e.real - m["params"]["tand"])
    i, j = np.argmax(np.abs(de[sl])), np.argmax(np.abs(dt[sl]))
    return de[sl][i], dt[sl][j]''')
old = '''            m["loss_max_dB"], fmt(m.get("err_eps_pct")) if smp else "", fmt(1e3 * m["err_tand"], "%+.2f") if smp else "",'''
assert old in s, "row"
s = s.replace(old, '''            m["loss_max_dB"],
            ("%s / %s" % (fmt(m.get("err_eps_pct")), fmt(peaks(m)[0]))) if smp else "",
            ("%s / %s" % (fmt(1e3 * m["err_tand"], "%+.2f"), fmt(peaks(m)[1], "%+.2f"))) if smp else "",''')
p.write_text(s, encoding="utf-8")
print("ok")
