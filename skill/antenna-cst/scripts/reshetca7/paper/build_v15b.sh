#!/bin/bash
# сборка статьи v15b: build_v15.sh <имя без расширения>
cd /c/WORK/reshetca7/paper
{ cat _head_v15b.py; cat _body_v15b.py; printf '\n\n'; cat _tail_v15b.py; } > build_v15b.py
REFS_SRC="C:/WORK/reshetca62/paper/_example_v1.docx" PYTHONIOENCODING=utf-8 python build_v15b.py "C:/WORK/reshetca62/paper/_ref_rus/ref.docx" "C:/WORK/reshetca7/paper/$1.docx" || exit 1
powershell -ExecutionPolicy Bypass -File "C:/WORK/reshetca62/paper/to_pdf.ps1" -In "C:/WORK/reshetca7/paper/$1.docx" -Out "C:/WORK/reshetca7/paper/$1.pdf"
