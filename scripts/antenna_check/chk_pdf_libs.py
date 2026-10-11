for m in ("pypdf", "PyPDF2", "fitz", "pdfminer"):
    try:
        __import__(m)
        print(m, "OK")
    except Exception:
        print(m, "нет")
