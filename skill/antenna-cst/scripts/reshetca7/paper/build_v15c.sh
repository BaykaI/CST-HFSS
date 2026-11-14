#!/bin/bash
# сборка статьи v15c: build_v15.sh <имя без расширения>
cd /c/WORK/reshetca7/paper
{ cat _head_v15c.py; cat _body_v15c.py; printf '\n\n'; cat _tail_v15c.py; } > build_v15c.py
REFS_SRC="C:/WORK/reshetca62/paper/_example_v1.docx" PYTHONIOENCODING=utf-8 python build_v15c.py "C:/WORK/reshetca62/paper/_ref_rus/ref.docx" "C:/WORK/reshetca7/paper/$1.docx" || exit 1
powershell -ExecutionPolicy Bypass -File "C:/WORK/reshetca62/paper/to_pdf.ps1" -In "C:/WORK/reshetca7/paper/$1.docx" -Out "C:/WORK/reshetca7/paper/$1.pdf"
