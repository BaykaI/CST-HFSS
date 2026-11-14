cd /c/WORK/valknut
until grep -q "ЭЛЛ" logs_cp_final.txt; do sleep 10; done
# контроль eps для k18 не нужен - остановить пакет cptol, если стартовал
sleep 20
for pid in $(powershell -c "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Where-Object { \$_.CommandLine -like '*batch.py cptol.json*' } | ForEach-Object { \$_.ProcessId }"); do taskkill //PID $pid //F; done
sleep 5
for pid in $(powershell -c "Get-Process | Where-Object {\$_.ProcessName -match 'DESIGN ENV' -and \$_.StartTime -gt (Get-Date).AddMinutes(-2)} | ForEach-Object { \$_.Id }"); do taskkill //PID $pid //F; done
sleep 10
PYTHONIOENCODING=utf-8 "/c/Program Files/CST Studio Suite 2026/Python/python.exe" opt2.py 30 '{"names":["p","fs","fsy","Lp","Wp","yf"],"x0":[17.839,0.833,1.022,22.808,15.53,-9.45],"step":[0.4,0.025,0.015,0.5,0.6,0.6],"base":"cp_fin_params.json","B1":[2.30,3.00],"B2":[2.40,2.50],"ff":[2.40,2.45,2.50],"sense":"R","ell_goal":0.75,"ell_w":3.0,"pfx":"w"}' > logs_w_run.txt 2>&1
