#!/bin/sh
# Полная сборка платы: расстановка+разводка -> настройки проекта -> заливки и DRC
set -e
cd "$(dirname "$0")"
KPY="/c/Program Files/KiCad/10.0/bin/python.exe"
CLI="/c/Program Files/KiCad/10.0/bin/kicad-cli.exe"
"$KPY" -I make_board.py
"$KPY" -I silk.py
python fix_pro.py ../Meteostation_STM32.kicad_pro
"$CLI" pcb drc --refill-zones --save-board --format json -o ../drc.json ../Meteostation_STM32.kicad_pcb > /dev/null
"$KPY" -I stitch_islands.py ../Meteostation_STM32.kicad_pcb
"$CLI" pcb drc --refill-zones --save-board --severity-all --format json -o ../drc.json ../Meteostation_STM32.kicad_pcb > /dev/null
python drc_report.py ../drc.json 30
"$KPY" corners.py ../Meteostation_STM32.kicad_pcb | tail -1
