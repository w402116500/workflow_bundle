param(
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$CliArgs
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $root

function Import-DotEnv {
    param([string]$Path)
    if (-not (Test-Path $Path)) {
        return
    }
    foreach ($rawLine in Get-Content -Encoding UTF8 -Path $Path) {
        $line = $rawLine.Trim()
        if (-not $line -or $line.StartsWith("#")) {
            continue
        }
        if ($line.StartsWith("export ")) {
            $line = $line.Substring(7).TrimStart()
        }
        $parts = $line.Split("=", 2)
        if ($parts.Count -ne 2) {
            throw "Invalid .env line: $rawLine"
        }
        $name = $parts[0].Trim()
        if ($name -notmatch "^[A-Za-z_][A-Za-z0-9_]*$") {
            throw "Invalid .env key: $name"
        }
        if ($null -ne [Environment]::GetEnvironmentVariable($name, "Process")) {
            continue
        }
        $value = $parts[1].Trim()
        if ($value -match '^"(.*)"\s*(?:#.*)?$') {
            $value = $Matches[1]
        } elseif ($value -match "^'(.*)'\s*(?:#.*)?$") {
            $value = $Matches[1]
        } elseif ($value -match "^(.*?)\s+#") {
            $value = $Matches[1].TrimEnd()
        }
        Set-Item -Path "Env:$name" -Value $value
    }
}

Import-DotEnv (Join-Path $root ".env")

$portableJdk = Join-Path $root "runtime\jdk"
$portableJdkBin = Join-Path $portableJdk "bin"
if (Test-Path (Join-Path $portableJdkBin "java.exe")) {
    $env:JAVA_HOME = $portableJdk
    $env:PATH = "$portableJdkBin;$env:PATH"
}

$portableNode = Join-Path $root "runtime\node"
if (Test-Path (Join-Path $portableNode "node.exe")) {
    $env:PATH = "$portableNode;$env:PATH"
}

$vendorResvg = Join-Path $root "vendor\resvg\resvg.exe"
if ((-not $env:THESIS_RESVG_EXE) -and (Test-Path $vendorResvg)) {
    $env:THESIS_RESVG_EXE = $vendorResvg
}

uv run python tools\cli.py @CliArgs
