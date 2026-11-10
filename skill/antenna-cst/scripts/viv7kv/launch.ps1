param([string[]]$tags)
# Запуск расчётов v7lib в фоне: .\launch.ps1 W380,W250,W160  (json параметров - <tag>.json; после расчёта - p7.py)
$d = "C:\WORK\viv7kv"
$env:PYTHONIOENCODING = "utf-8"
$py = "C:\Program Files\CST Studio Suite 2026\Python\python.exe"
foreach ($t in $tags) {
    $cmd = "& '$py' '$d\v7lib.py' '$t' '$d\$t.json' *> '$d\logs\$t.txt'; & '$py' '$d\p7.py' '$t' *> '$d\logs\${t}_p7.txt'"
    $p = Start-Process powershell -ArgumentList '-NoProfile', '-Command', $cmd -WorkingDirectory $d -WindowStyle Hidden -PassThru
    "$t pid $($p.Id)" | Tee-Object -FilePath "$d\logs\$t.pid"
}
