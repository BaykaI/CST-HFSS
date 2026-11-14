cd /c/WORK/reshetca7/отчёт_правка/v2
PYTHONIOENCODING=utf-8 python build.py 2>&1 | tail -n 1 && python word_finish.py Otchet_FAR_v2.docx 2>&1 | tail -n 1 && python -I - <<'PY'
import pymupdf, os
from PIL import Image
d=pymupdf.open('Otchet_FAR_v2.pdf'); n=len(d)
for i,p in enumerate(d): p.get_pixmap(dpi=60).save('pg/p%02d.png'%(i+1))
for s in range(0,n,8):
    ims=[Image.open('pg/p%02d.png'%(i+1)) for i in range(s,min(s+8,n))]
    w,h=ims[0].size
    c=Image.new('RGB',(w*4,h*2),'white')
    for k,im in enumerate(ims): c.paste(im,((k%4)*w,(k//4)*h))
    c.save('pg/sheet%d.png'%(s//8+1))
print(n)
PY
