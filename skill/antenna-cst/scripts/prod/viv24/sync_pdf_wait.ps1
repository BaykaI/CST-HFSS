# Ждёт, пока старый PDF чертежей на рабочем столе освободится (открыт в Acrobat), и заменяет его новым.
# Не более 6 часов, проверка каждые 20 с; журнал - sync_pdf.log. Запускается скрытно один раз.
$src = 'C:\WORK\prod\viv24\pkg\Vivaldi_2.4GHz_91x171\03_Чертежи\Чертежи_Vivaldi_2.4GHz_91x171.pdf'
$dst = 'C:\Users\Константин\Desktop\Антенны в продакшн\Vivaldi_2.4GHz_91x171\03_Чертежи\Чертежи_Vivaldi_2.4GHz_91x171.pdf'
$log = 'C:\WORK\prod\viv24\sync_pdf.log'
$deadline = (Get-Date).AddHours(6)
"$(Get-Date -Format s) старт ожидания" | Out-File -FilePath $log -Encoding utf8 -Append
while ((Get-Date) -lt $deadline) {
    try {
        Copy-Item -LiteralPath $src -Destination $dst -Force -ErrorAction Stop
        "$(Get-Date -Format s) PDF обновлён" | Out-File -FilePath $log -Encoding utf8 -Append
        exit 0
    } catch {
        Start-Sleep -Seconds 20
    }
}
"$(Get-Date -Format s) не дождался (файл занят 6 ч)" | Out-File -FilePath $log -Encoding utf8 -Append
