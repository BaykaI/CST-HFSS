#!/bin/bash
cd /c/WORK/reshetca7
cat queue_an.txt | xargs -P 2 -n 1 bash an_one.sh
echo "ВСЁ" >> logs/an_done.txt
