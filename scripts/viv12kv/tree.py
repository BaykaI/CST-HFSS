# Список результатов проекта CST (без запуска DE)
import sys
import cst.results as cr
m3 = cr.ProjectFile(sys.argv[1], allow_interactive=True).get_3d()
pat = sys.argv[2] if len(sys.argv) > 2 else ""
for t in m3.get_tree_items():
    if pat.lower() in t.lower():
        print(t)
