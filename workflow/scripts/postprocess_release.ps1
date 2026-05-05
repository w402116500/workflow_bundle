param(
    [string]$Config = ""
)

$ErrorActionPreference = "Stop"

$root = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$cli = Join-Path $root "tools\cli.py"

function Resolve-PythonCommand {
    if (Get-Command py -ErrorAction SilentlyContinue) {
        return "py"
    }
    if (Get-Command python -ErrorAction SilentlyContinue) {
        return "python"
    }
    if (Get-Command python3 -ErrorAction SilentlyContinue) {
        return "python3"
    }
    throw "Python launcher not found. Please install py.exe, python.exe, or python3."
}

$pythonCmd = Resolve-PythonCommand

if ($args -contains "--help" -or $args -contains "-h") {
    & $pythonCmd $cli postprocess --help
    exit $LASTEXITCODE
}

$utf8NoBom = [System.Text.UTF8Encoding]::new($false)
if (Get-Command chcp -ErrorAction SilentlyContinue) {
    chcp 65001 | Out-Null
}
[Console]::InputEncoding = $utf8NoBom
[Console]::OutputEncoding = $utf8NoBom
$OutputEncoding = $utf8NoBom

if (-not $Config -and $args.Count -eq 0) {
    $resolved = & $pythonCmd $cli resolve-active-workspace --print-path
    if ($LASTEXITCODE -ne 0 -or -not $resolved) {
        throw "Failed to resolve active workspace config."
    }
    $Config = ($resolved | Select-Object -Last 1).Trim()
}

$forward = @()
if ($Config) {
    $forward += "--config"
    $forward += $Config
}
$forward += $args

& $pythonCmd $cli postprocess @forward
exit $LASTEXITCODE
