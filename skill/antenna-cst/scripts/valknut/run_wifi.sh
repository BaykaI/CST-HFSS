cd /c/WORK/valknut
until grep -q "ЭЛЛ" logs_cp_final.txt; do sleep 10; done
sleep 20
for pid in $(powershell -c "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Where-Object { \$_.CommandLine -like '*batch.py cptol.json*' } | ForEach-Object { \$_.ProcessId }"); do taskkill //PID $pid //F; done
sleep 5
for pid in $(powershell -c "Get-Process | Where-Object {\$_.ProcessName -match 'DESIGN ENV' -and \$_.StartTime -gt (Get-Date).AddMinutes(-2)} | ForEach-Object { \$_.Id }"); do taskkill //PID $pid //F; done
sleep 10
PYTHONIOENCODING=utf-8 "/c/Program Files/CST Studio Suite 2026/Python/python.exe" opt2.py 40 '{"mode":"wifi","names":["p","fs","fsy","Lp","Wp","yf","pa"],"x0":[17.839,0.833,1.022,22.808,15.53,-9.45,-45.0],"step":[0.4,0.025,0.015,0.5,0.6,0.6,5.0],"base":"cp_fin_params.json","B1":[2.35,2.55],"B2":[2.38,2.50],"ff":[2.38,2.44,2.50],"sense":"R","ell_goal":0.9,"ell_w":3.0,"cone":30,"cone_goal":0.75,"cone_w":2.0,"pfx":"wf"}' > logs_wf_run.txt 2>&1
