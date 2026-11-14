#!/bin/bash
cd /c/WORK/reshetca7/paper
powershell -ExecutionPolicy Bypass -File "C:/WORK/reshetca62/paper/to_pdf.ps1" -In "C:/WORK/reshetca7/paper/Статья_решётки_v15c.docx" -Out "C:/WORK/reshetca7/paper/_v15c_tmp.pdf" 2>&1 | tail -1
cp -f _v15c_tmp.pdf Статья_решётки_v15c.pdf && rm -f _v15c_tmp.pdf
S="C:/Users/D9F8~1/AppData/Local/Temp/claude/C--Users-----------/840aaf6e-1a11-4b94-867e-2d0ce2a24745/scratchpad"; rm -f "$S"/p*.png "$S"/m*.png
PYTHONIOENCODING=utf-8 python -c "
import pymupdf,sys
from PIL import Image
S=sys.argv[1]
d=pymupdf.open('Статья_решётки_v15c.pdf'); n=len(d)
for i,p in enumerate(d): p.get_pixmap(dpi=60).save(S+'/p%02d.png'%(i+1))
d.close()
for g in range(0,n,5):
    ims=[Image.open(S+'/p%02d.png'%(p+1)) for p in range(g,min(n,g+5))]; w,h=ims[0].size
    m=Image.new('RGB',(w*5,h),'white')
    for i,im in enumerate(ims): m.paste(im,(i*w,0))
    m.save(S+'/m%d.png'%(g//5))
print('pages',n)" "$S"
