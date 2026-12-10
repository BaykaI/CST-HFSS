[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [ValidatePattern('^[A-Za-z0-9][A-Za-z0-9_.-]*$')]
    [string] $Tag,

    [ValidateSet('Build', 'Passport', 'Check')]
    [string] $Mode = 'Check',

    [string] $ProjectRoot = 'C:\WORK\cube_ant',
    [string] $CstPython = "$env:ProgramFiles\CST Studio Suite 2026\Python\python.exe"
)

$ErrorActionPreference = 'Stop'
$packageDir = Join-Path (Resolve-Path -LiteralPath $ProjectRoot) 'pkg'
$builder = Join-Path $packageDir 'make_package_cube.py'
$outputDir = Join-Path $packageDir $Tag
$arguments = @('-B', $builder, $Tag, $outputDir)
if ($Mode -eq 'Passport') { $arguments += '--only=doc' }
if ($Mode -eq 'Check') { $arguments += '--check-only' }
if ($Mode -ne 'Build' -and !(Test-Path -LiteralPath $outputDir -PathType Container)) {
    throw "Package directory does not exist: $outputDir"
}

$previousEncoding = $env:PYTHONIOENCODING
try {
    $env:PYTHONIOENCODING = 'utf-8'
    & $CstPython @arguments
    $result = $LASTEXITCODE
} finally {
    $env:PYTHONIOENCODING = $previousEncoding
}
exit $result
