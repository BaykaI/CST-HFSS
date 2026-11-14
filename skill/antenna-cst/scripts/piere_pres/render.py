import sys, os, win32com.client
src = os.path.abspath(sys.argv[1]); out = os.path.abspath(sys.argv[2]); os.makedirs(out, exist_ok=True)
app = win32com.client.DispatchEx("PowerPoint.Application")
pr = app.Presentations.Open(src, True, False, False)
for i, s in enumerate(pr.Slides, 1):
    s.Export(os.path.join(out, "s%02d.png" % i), "PNG", 1600, 900)
pr.Close()
print("ok", pr if False else "")
