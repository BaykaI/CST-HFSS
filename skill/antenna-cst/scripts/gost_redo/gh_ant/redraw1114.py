# -*- coding: utf-8 -*-
"""Перерисовка листов ЕСКД семейства gh_ant по замечаниям рецензента 13.11.2026 (ПРАВИЛА_КД.md, раздел 7) — без CST.

В отличие от redraw.py: наглядные листы, ПАСПОРТ.txt и DXF 1:1 не трогает; рисует сначала в промежуточную папку
C:\\WORK\\gost_redo\\gh_ant\\_out1114\\<id>\\ (PDF, PNG, DXF листов, README.txt), а в библиотеку копирует только ключом
install (те же имена файлов, что уже лежат в 03_Чертежи; новых/лишних листов не создаёт).

Запуск (python CST 2026, PYTHONIOENCODING=utf-8):
  python redraw1114.py [id ...]            перерисовать в _out1114 (без id — все 31), лог _out1114\\redraw.log,
                                           тексты листов — _out1114\\texts.txt
  python redraw1114.py install [id ...]    скопировать перерисованные PDF/PNG/DXF/README в 03_Чертежи пакетов
  python redraw1114.py sheet [id ...]      сводные уменьшенные листы для просмотра (_out1114\\_view\\*.png)"""
import os
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, r"C:\WORK\gh_ant")
import ghpkg as g  # noqa: E402
sys.path.insert(0, r"C:\WORK\gostlib")
import libpath  # noqa: E402

HERE = Path(r"C:\WORK\gost_redo\gh_ant")
OUT = HERE / "_out1114"
IDS = sorted(p.stem for p in (g.ROOT / "ants").glob("*.py") if not p.stem.startswith("_"))


def pkg(A):
    st = g.load_state(A)
    PK = Path(st["package"]["path"])
    if not PK.is_dir():
        PK = libpath.pkg_dir(PK.name)
    return PK


def draw(aid):
    A = g.load_ant(aid)
    A["_redraw"] = True
    PK = pkg(A)
    d = OUT / aid
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    inf = g.info(A)
    P = {k: v for k, _, v in inf["params"]}
    product = (A.get("product_ru") or A.get("title_ru") or PK.name.replace("_", " "))[:34]
    logl = []
    if A["kind"] == "pcb":
        G = g.pcb_geometry(A)
        g.drawings_pcb(A, G, P, d, logl, product)
    else:
        g.drawings_metal(A, P, d, logl, product)
    return PK, logl


def install(aid):
    A = g.load_ant(aid)
    PK = pkg(A)
    src, dst = OUT / aid, PK / "03_Чертежи"
    have = {f.name for f in dst.iterdir()}
    out = []
    for f in sorted(src.iterdir()):
        if f.suffix.lower() not in (".pdf", ".png", ".dxf", ".txt"):
            continue
        if f.name not in have:
            raise RuntimeError("%s: в библиотеке нет файла %s — состав листов изменился, разобраться вручную" % (aid, f.name))
        shutil.copy2(f, dst / f.name)
        out.append(f.name)
    return PK, out


def sheet_view(aid, scale=0.5):
    """Сводный рисунок: все листы ЕСКД пакета рядом (уменьшенные)."""
    from PIL import Image
    fs = sorted((OUT / aid).glob("Лист*.png"))
    ims = [Image.open(f) for f in fs]
    ims = [im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS) for im in ims]
    W = sum(im.width for im in ims) + 10 * (len(ims) - 1)
    H = max(im.height for im in ims)
    canvas = Image.new("RGB", (W, H), "white")
    x = 0
    for im in ims:
        canvas.paste(im, (x, 0))
        x += im.width + 10
    (OUT / "_view").mkdir(parents=True, exist_ok=True)
    canvas.save(OUT / "_view" / (aid + ".png"))


if __name__ == "__main__":
    args = sys.argv[1:]
    mode = "draw"
    if args and args[0] in ("install", "sheet"):
        mode, args = args[0], args[1:]
    ids = args or IDS
    OUT.mkdir(exist_ok=True)
    if mode == "install":
        for aid in ids:
            PK, out = install(aid)
            print("%s -> %s: %s" % (aid, PK / "03_Чертежи", ", ".join(out)), flush=True)
        sys.exit(0)
    if mode == "sheet":
        for aid in ids:
            sheet_view(aid)
        sys.exit(0)
    if not args:
        (OUT / "texts.txt").unlink(missing_ok=True)
    os.environ["GH_TXT"] = str(OUT / ("texts.txt" if not args else "texts_part.txt"))
    if args:
        Path(os.environ["GH_TXT"]).unlink(missing_ok=True)
    log = []
    t = time.time()
    for aid in ids:
        try:
            PK, logl = draw(aid)
            log.append("== %s  (%s)" % (aid, PK.name))
            log += ["   " + x for x in logl]
        except Exception as e:
            import traceback
            traceback.print_exc()
            log.append("== %s ОШИБКА: %r" % (aid, e))
        print("\n".join(log[-3:]), flush=True)
    (OUT / ("redraw.log" if not args else "redraw_part.log")).write_text("\n".join(log) + "\n", encoding="utf-8")
    print("готово за %.1f мин" % ((time.time() - t) / 60))
