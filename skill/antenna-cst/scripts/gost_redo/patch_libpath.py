# -*- coding: utf-8 -*-
"""Перевод генераторов пакетов на gostlib/libpath.pkg_dir (группы + переименования библиотеки). Резерв - *.py.bak_libpath."""
import shutil
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
IMP = 'import sys as _s; _s.path.insert(0, r"C:\\WORK\\gostlib"); import libpath as _libpath  # noqa: E402,E702\n'
EDITS = [
    (r"C:\WORK\gh_ant\ghpkg.py", [("    PK = PKG_ROOT / name\n", "    PK = _libpath.pkg_dir(name, PKG_ROOT)          # группы библиотеки\n")]),
    (r"C:\WORK\gost_redo\gh_ant\redraw.py", [('    PK = Path(st["package"]["path"])\n',
                                              '    PK = Path(st["package"]["path"])\n    if not PK.is_dir():                                   # пакет перенесён в группу/переименован\n        PK = _libpath.pkg_dir(PK.name)\n')]),
    (r"C:\WORK\rod143\make_pkg_143.py", [('PK = Path(r"C:\\Users\\Константин\\Desktop\\Антенны в продакшн") / NAME', "PK = _libpath.pkg_dir(NAME)")]),
    (r"C:\WORK\rod143\make_pkg_art.py", [('PK = Path(r"C:\\Users\\Константин\\Desktop\\Антенны в продакшн") / NAME', "PK = _libpath.pkg_dir(NAME)")]),
    (r"C:\WORK\rod143\redraw_eskd.py", [('    o143 = PROD / "Rod_ABS_14.3GHz_WG16x8-D16" / "03_Чертежи"',
                                         '    o143 = _libpath.pkg_dir("Rod_ABS_14.3GHz_WG16x8-D16") / "03_Чертежи"'),
                                        ('    o34 = PROD / "Rod_ABS_34GHz_статья" / "03_Чертежи"',
                                         '    o34 = _libpath.pkg_dir("Rod_ABS_34GHz_статья") / "03_Чертежи"')]),
    (r"C:\WORK\gost_redo\rodarr\pkg\pkgcore.py", [("        self.root = LIB / name\n", "        self.root = _libpath.pkg_dir(name, LIB)\n")]),
    (r"C:\WORK\gost_redo\rodarr\pkg\redraw_gost.py", [("    root = LIB / name\n", "    root = _libpath.pkg_dir(name, LIB)\n")]),
    (r"C:\WORK\prod\patch22\make_package.py", [('OUT = Path(r"C:\\Users\\Константин\\Desktop\\Антенны в продакшн") / NAME', "OUT = _libpath.pkg_dir(NAME)")]),
    (r"C:\WORK\prod\patch50\make_package.py", [('OUT = Path(os.environ.get("P50_OUT", r"C:\\Users\\Константин\\Desktop\\Антенны в продакшн")) / NAME',
                                                'OUT = (Path(os.environ["P50_OUT"]) / NAME) if os.environ.get("P50_OUT") else _libpath.pkg_dir(NAME)')]),
    (r"C:\WORK\prod\viv24\make_package.py", [('DEST = Path(r"C:\\Users\\Константин\\Desktop\\Антенны в продакшн") / NAME', "DEST = _libpath.pkg_dir(NAME)")]),
]
for fn, reps in EDITS:
    p = Path(fn)
    s = p.read_text(encoding="utf-8")
    if "_libpath" in s and all(b in s for _, b in reps):
        print("уже:", fn)
        continue
    bak = p.with_suffix(".py.bak_libpath")
    if not bak.exists():
        shutil.copy2(p, bak)
    ok = True
    for a, b in reps:
        if a not in s:
            print("  НЕ НАЙДЕНО в", fn, ":", a.strip()[:80])
            ok = False
            continue
        s = s.replace(a, b, 1)
    if "import libpath as _libpath" not in s:
        lines = s.splitlines(keepends=True)
        k = max(i for i, l in enumerate(lines[:80]) if l.startswith(("import ", "from "))) + 1
        lines.insert(k, IMP)
        s = "".join(lines)
    p.write_text(s, encoding="utf-8")
    compile(s, fn, "exec")
    print("ok" if ok else "ЧАСТИЧНО", fn)
