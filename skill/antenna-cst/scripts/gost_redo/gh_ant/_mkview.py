import sys
from pathlib import Path
from PIL import Image
sys.path.insert(0, r"C:\WORK\gostlib")
import libpath, json
codes = json.loads(open(r"C:\WORK\gost_redo\gh_ant\codes.json", encoding="utf-8").read())
out = Path(r"C:\WORK\gost_redo\gh_ant\_view")
import re
lines = open(r"C:\WORK\gost_redo\gh_ant\run_final.out", encoding="utf-8").read()
for i, (aid, pk) in enumerate(re.findall(r"^== (\S+)  \((.+)\)$", lines, re.M)):
    d = libpath.pkg_dir(pk) / "03_Чертежи"
    ims = [Image.open(p).convert("RGB") for p in sorted(d.glob("Лист*.png"))] + [Image.open(d / "Наглядный_лист1.png").convert("RGB")]
    ims = [im.resize((1650, int(im.height * 1650 / im.width))) for im in ims]
    W = 1650 * 2
    rows = (len(ims) + 1) // 2
    H = max(im.height for im in ims)
    C = Image.new("RGB", (W, H * rows), "white")
    for j, im in enumerate(ims):
        C.paste(im, ((j % 2) * 1650, (j // 2) * H))
    C.save(out / ("%02d_%s.png" % (i + 1, aid)))
    print(i + 1, aid, len(ims))
