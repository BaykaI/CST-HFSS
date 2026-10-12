# Word COM: docx -> pdf (+ PNG pages). ASCII only (PowerShell 5.1 reads BOM-less files as ANSI).
# Usage: zapiska_pdf.ps1 -docx <path.docx> [-pngdir <dir>]
param([string]$docx, [string]$pngdir = "")
$pdf = [System.IO.Path]::ChangeExtension($docx, ".pdf")
$w = New-Object -ComObject Word.Application
$w.Visible = $false
$w.DisplayAlerts = 0
try {
    $d = $w.Documents.Open($docx, $false, $true)
    $n = $d.ComputeStatistics(2)
    $d.SaveAs2($pdf, 17)
    $d.Close($false)
} finally {
    $w.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($w) | Out-Null
}
"pages: $n"
"pdf: $pdf"
if ($pngdir -ne "") {
    New-Item -ItemType Directory -Force $pngdir | Out-Null
    for ($i = 1; $i -le $n; $i++) {
        & "C:\WORK\viv12kv\render_page.ps1" -pdf $pdf -page $i -out (Join-Path $pngdir ("p{0}.png" -f $i)) -scale 2 | Out-Null
    }
    "png: $pngdir"
}
