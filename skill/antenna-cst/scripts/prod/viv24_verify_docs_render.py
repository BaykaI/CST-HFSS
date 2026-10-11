import fitz, sys
from pathlib import Path
out = Path(r"C:\WORK\prod\viv24\verify_docs")
srcs = {"new": r"C:\WORK\prod\viv24\pkg\Vivaldi_2.4GHz_91x171\03_Чертежи\Чертежи_Vivaldi_2.4GHz_91x171.pdf",
        "desk": r"C:\Users\Константин\Desktop\Антенны в продакшн\Vivaldi_2.4GHz_91x171\03_Чертежи\Чертежи_Vivaldi_2.4GHz_91x171.pdf",
        "gsm": r"C:\Users\Константин\Desktop\Антенны в продакшн\GSM_B8B3_dipol_128x60\03_Чертежи\Чертежи_GSM_B8B3_dipol_128x60.pdf"}
for k, s in srcs.items():
    d = fitz.open(s)
    print(k, d.page_count, [ (round(p.rect.width), round(p.rect.height)) for p in d])
    for i, p in enumerate(d):
        pix = p.get_pixmap(dpi=150)
        pix.save(str(out / f"{k}_p{i+1}.png"))
    # text dump
    with open(out / f"{k}_text.txt", "w", encoding="utf-8") as f:
        for i, p in enumerate(d):
            f.write(f"=== page {i+1}\n" + p.get_text() + "\n")
