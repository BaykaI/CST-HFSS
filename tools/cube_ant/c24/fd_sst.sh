cd /c/WORK/cube_ant
CP="/c/Program Files/CST Studio Suite 2026/Python/python.exe"
for T in "$@"; do
  until [ -f runs/$T/metrics.json ] || [ -f runs/$T/error.txt ]; do sleep 20; done
  for k in 1 2; do
    [ -f fdcheck/${T}_fd/ff.npz ] && break
    O=${T}_fd; [ $k = 2 ] && O=${T}_fdb
    [ -f fdcheck/$O/ff.npz ] || "$CP" -B fdcheck/fdq.py run $T --out $O --sym 1 --ff 1 > c24/fdlog_$O.txt 2>&1
    [ -f fdcheck/$O/ff.npz ] && break
  done
  echo "$(date +%H:%M) $T $(grep -h 'K_стU' c24/fdlog_${T}_fd*.txt | tail -1 | sed 's/.*K_стU: //' | cut -c1-90)"
done
