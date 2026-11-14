#!/bin/bash
cd /c/WORK/reshetca7
until [ -f queue_pp_extra.txt ]; do sleep 60; done
until grep -q "ВСЁ" logs/an_done.txt 2>/dev/null; do sleep 60; done
cat queue_pp_extra.txt | xargs -P 3 -n 1 bash an_one.sh
echo "ВСЁ ДОП" >> logs/an_done.txt
