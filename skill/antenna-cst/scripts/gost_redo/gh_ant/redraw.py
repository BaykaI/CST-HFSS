# -*- coding: utf-8 -*-
"""Перерисовка чертежей семейства gh_ant (ghpkg) по ЕСКД — без CST, из кэша work\\<id> (info.json, STL, state.json).

Запуск (python CST 2026, PYTHONIOENCODING=utf-8):
  python C:\\WORK\\gost_redo\\gh_ant\\redraw.py            все 31 пакет
  python C:\\WORK\\gost_redo\\gh_ant\\redraw.py <id> ...   выбранные (id = имя плагина ants\\<id>.py)
Рисуют функции ghpkg.drawings_pcb / ghpkg.drawings_metal (и свой drawings_metal плагина patch_1p575_cp_air через
_kdext). Пишет в «Антенны в продакшн\\<пакет>\\03_Чертежи»: PDF, PNG (110 dpi), DXF каждого листа, README.txt.
DXF 1:1 для станка (Плата_*_1-1.dxf, Разрез_*_1-1.dxf, Пластина_*_1-1.dxf) НЕ трогает (A['_redraw'] = True).
+ наглядный чертёж (simple_draw.simple_sheet: Наглядный_чертёж.pdf, Наглядный_лист1.png) и строка «03_Чертежи — …»
раздела ФАЙЛЫ в ПАСПОРТ.txt (обозначения МГТУ). Обозначения — code в плагинах (set_codes.py, codes.json).
Устаревшие листы (PNG/PDF прежнего состава) удаляет и пишет в removed_files.txt. Лог — redraw.log."""
import sys
import time
from pathlib import Path

sys.path.insert(0, r"C:\WORK\gh_ant")
import ghpkg as g  # noqa: E402
import sys as _s; _s.path.insert(0, r"C:\WORK\gostlib"); import libpath as _libpath  # noqa: E402,E702

HERE = Path(r"C:\WORK\gost_redo\gh_ant")
sys.path.insert(0, str(HERE))
import simple_draw  # noqa: E402
IDS = sorted(p.stem for p in (g.ROOT / "ants").glob("*.py") if not p.stem.startswith("_"))


def redraw(aid, log):
    A = g.load_ant(aid)
    A["_redraw"] = True
    st = g.load_state(A)
    PK = Path(st["package"]["path"])
    if not PK.is_dir():                                   # пакет перенесён в группу/переименован
        PK = _libpath.pkg_dir(PK.name)
    d = PK / "03_Чертежи"
    assert d.is_dir(), d
    name = PK.name
    inf = g.info(A)
    P = {k: v for k, _, v in inf["params"]}
    product = (A.get("product_ru") or A.get("title_ru") or name.replace("_", " "))[:34]
    t0 = time.time() - 1
    logl = []
    if A["kind"] == "pcb":
        G = g.pcb_geometry(A)
        g.drawings_pcb(A, G, P, d, logl, product)
    else:
        g.drawings_metal(A, P, d, logl, product)
    sbad = simple_draw.simple_sheet(aid, PK, log=lambda s: logl.append(s.strip()))
    if sbad:
        logl.append("НАГЛЯДНЫЙ ЛИСТ: ЗАМЕЧАНИЙ %d" % sbad)
    passport_files(A, PK)
    removed = []
    for f in sorted(d.iterdir()):
        if f.suffix.lower() in (".png", ".pdf", ".dxf") and not f.stem.endswith("_1-1") and f.stat().st_mtime < t0:
            f.unlink()
            removed.append(str(f))
    if removed:
        with open(HERE / "removed_files.txt", "a", encoding="utf-8") as fh:
            fh.write("\n".join(removed) + "\n")
    log.append("== %s  (%s)" % (aid, name))
    log += ["   " + x for x in logl]
    log += ["   удалён: " + x for x in removed]
    print("\n".join(log[-(len(logl) + len(removed) + 1):]), flush=True)
    return PK


def passport_files(A, PK):
    """ПАСПОРТ.txt, раздел ФАЙЛЫ: строка «03_Чертежи — …» с обозначениями МГТУ и наглядным чертежом."""
    import re
    f = PK / "ПАСПОРТ.txt"
    t = f.read_text(encoding="utf-8")
    vis = "наглядный чертёж (Наглядный_чертёж.pdf, Наглядный_лист1.png); README.txt — состав листов"
    if A["id"] == "patch_1p575_cp_air":
        s = ("03_Чертежи — чертёж общего вида %sВО (1 лист), чертежи пластин земли %s и патча %s (по 1 листу) — PDF "
             "(3 листа) + PNG и DXF каждого листа + DXF 1:1 пластин для резки; %s;" % (A["code"], A["code_gnd"],
                                                                                       A["code_pat"], vis))
    elif A["kind"] == "pcb":
        s = ("03_Чертежи — чертёж платы %s (2 листа) — PDF + PNG и DXF каждого листа + DXF 1:1 платы; %s;" % (
            A["code"], vis))
    else:
        s = ("03_Чертежи — чертёж общего вида %sВО (2 листа) — PDF + PNG и DXF каждого листа + DXF 1:1 сечения; %s;" % (
            A["code"], vis))
    t2, n = re.subn(r"(?m)^03_Чертежи — [^\n]*$", s, t, count=1)
    assert n == 1, f
    if t2 != t:
        f.write_text(t2, encoding="utf-8")


if __name__ == "__main__":
    ids = sys.argv[1:] or IDS
    log = []
    t = time.time()
    for aid in ids:
        try:
            redraw(aid, log)
        except Exception as e:
            import traceback
            log.append("== %s ОШИБКА: %s" % (aid, repr(e)))
            traceback.print_exc()
    (HERE / ("redraw.log" if not sys.argv[1:] else "redraw_part.log")).write_text("\n".join(log) + "\n", encoding="utf-8")
    print("готово за %.1f мин" % ((time.time() - t) / 60))
