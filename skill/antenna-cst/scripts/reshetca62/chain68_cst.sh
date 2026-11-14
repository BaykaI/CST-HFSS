#!/bin/bash
cd /c/WORK/reshetca62
for q in queue_wp.txt queue_scan68.txt queue_verify.txt queue_best62.txt queue_cheb62.txt; do
  bash run_queue.sh $q > logs/cst68_${q%.txt}.txt 2>&1
done
echo "CST 6,8 ГОТОВО" > logs/chain68_cst.txt
