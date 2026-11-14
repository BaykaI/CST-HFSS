#!/bin/bash
# Производственный пакет и 3D после build_v4.sh: Gerber (Резонит), сверловка, pos, PDF, рендеры, STEP/STL,
# корпус (CadQuery), проверка пересечений платы с корпусом, сборка case_with_board.step, рендеры корпуса.
cd /c/WORK/boat/v4
KC="/c/Program Files/KiCad/10.0/bin/kicad-cli.exe"
rm -rf out_v4/gerber && mkdir -p out_v4/gerber
"$KC" pcb export gerbers --layers "F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts" --no-protel-ext --subtract-soldermask -o out_v4/gerber/ boat_v4.kicad_pcb >/dev/null 2>&1
"$KC" pcb export drill --format excellon --excellon-units mm --excellon-zeros-format decimal --generate-map --map-format pdf -o out_v4/gerber/ boat_v4.kicad_pcb >/dev/null 2>&1
"$KC" pcb export pos --format csv --units mm --side both -o out_v4/boat_v4_pos.csv boat_v4.kicad_pcb >/dev/null 2>&1
"$KC" pcb export pdf --layers "F.Cu,F.SilkS,Edge.Cuts" -o out_v4/boat_v4_top.pdf boat_v4.kicad_pcb >/dev/null 2>&1
"$KC" pcb export pdf --layers "B.Cu,Edge.Cuts" --mirror -o out_v4/boat_v4_bottom.pdf boat_v4.kicad_pcb >/dev/null 2>&1
"$KC" pcb export pdf --layers "F.SilkS,F.Fab,Edge.Cuts" -o out_v4/boat_v4_assembly.pdf boat_v4.kicad_pcb >/dev/null 2>&1
"$KC" pcb render --side top --background opaque --quality basic -w 1600 -h 1024 -o out_v4/render_top.png boat_v4.kicad_pcb >/dev/null 2>&1
"$KC" pcb render --side bottom --background opaque --quality basic -w 1600 -h 1024 -o out_v4/render_bottom.png boat_v4.kicad_pcb >/dev/null 2>&1
"$KC" pcb export step --subst-models -o out_v4/boat_v4.step boat_v4.kicad_pcb >/dev/null 2>&1
"$KC" pcb export stl --subst-models -o out_v4/boat_v4_full.stl boat_v4.kicad_pcb >/dev/null 2>&1
"$KC" pcb export stl --board-only -o out_v4/boat_v4_board.stl boat_v4.kicad_pcb >/dev/null 2>&1
(cd out_v4/gerber && python -I -c "import zipfile,os; z=zipfile.ZipFile('../boat_v4_rezonit_gerber.zip','w',zipfile.ZIP_DEFLATED); [z.write(f) for f in os.listdir('.') if f.endswith(('.gbr','.drl','.pdf','.gbrjob'))]; z.close()")
echo "gerber: $(ls out_v4/gerber | wc -l) files"
PYTHONIOENCODING=utf-8 python -I make_case_v4.py 2>&1 | tail -1
PYTHONIOENCODING=utf-8 python -I - <<'PY' 2>&1 | grep -v "arning"
import cadquery as cq, importlib.util
spec=importlib.util.spec_from_file_location('mc', r'C:\WORK\boat\v4\make_case_v4.py'); mc=importlib.util.module_from_spec(spec); spec.loader.exec_module(mc)
brd = cq.importers.importStep(r'C:\WORK\boat\v4\out_v4\boat_v4.step').translate((-36.0, 23.0, mc.FLOOR + mc.STAND_H))
for name, part in (('base', mc.base), ('lid', mc.lid.translate((0,0,mc.OUT_Z)))):
    inter = part.intersect(brd); vol = inter.val().Volume() if inter.solids().size() else 0.0
    print(name, 'peresechenie mm3 = %.2f'%vol)
asm = cq.Assembly(); asm.add(mc.base, name='base', color=cq.Color(0.8,0.8,0.82)); asm.add(mc.lid.translate((0,0,mc.OUT_Z)), name='lid', color=cq.Color(0.7,0.7,0.72)); asm.add(brd, name='board')
asm.save(r'C:\WORK\boat\v4\out_v4\case_with_board.step'); print('assembly saved')
PY
PYTHONIOENCODING=utf-8 python -I render_case2.py all 2>&1 | grep -c saved
