#!/bin/bash
cd /c/WORK/reshetca7
until [ -f queue_pp_P.txt ]; do sleep 30; done
cat queue_pp_ord.txt queue_pp_P.txt | tr -d '\r' | xargs -P 3 -n 1 bash an_one.sh
echo "ВСЁ" >> logs/an_done.txt
