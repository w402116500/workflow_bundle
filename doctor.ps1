$ErrorActionPreference = "Continue"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $root

$failed = 0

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
            Write-Host "[FAIL] Invalid .env line: $rawLine"
            $script:failed = 1
            continue
        }
        $name = $parts[0].Trim()
        if ($name -notmatch "^[A-Za-z_][A-Za-z0-9_]*$") {
            Write-Host "[FAIL] Invalid .env key: $name"
            $script:failed = 1
            continue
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
    Write-Host "[INFO] loaded local .env"
}

Import-DotEnv (Join-Path $root ".env")

$portableJdk = Join-Path $root "runtime\jdk"
$portableJdkBin = Join-Path $portableJdk "bin"
if (Test-Path (Join-Path $portableJdkBin "java.exe")) {
    $env:JAVA_HOME = $portableJdk
    $env:PATH = "$portableJdkBin;$env:PATH"
    Write-Host "[INFO] using portable JDK: $portableJdk"
}

$portableNode = Join-Path $root "runtime\node"
if (Test-Path (Join-Path $portableNode "node.exe")) {
    $env:PATH = "$portableNode;$env:PATH"
    Write-Host "[INFO] using portable Node.js: $portableNode"
}

function Test-Command {
    param(
        [string]$Name,
        [string]$Command,
        [string[]]$Arguments = @()
    )
    $cmd = Get-Command $Command -ErrorAction SilentlyContinue
    if (-not $cmd) {
        Write-Host "[FAIL] $Name not found: $Command"
        $script:failed = 1
        return
    }
    Write-Host "[PASS] ${Name}: $($cmd.Source)"
    if ($Arguments.Count -gt 0) {
        & $Command @Arguments
    }
}

Test-Command "uv" "uv" @("--version")
Test-Command "node" "node" @("--version")
Test-Command "npm" "npm" @("--version")

$javaCmd = Get-Command "java" -ErrorAction SilentlyContinue
if ($javaCmd) {
    $javaVersionText = (& java -version 2>&1) -join "`n"
    $javaMajor = $null
    if ($javaVersionText -match 'version "1\.(\d+)') {
        $javaMajor = [int]$Matches[1]
    } elseif ($javaVersionText -match 'version "(\d+)') {
        $javaMajor = [int]$Matches[1]
    }
    if ($javaMajor -ge 11) {
        Write-Host "[PASS] java >= 11: $($javaCmd.Source)"
    } else {
        $javaVersionOneLine = $javaVersionText -replace "`r?`n", " "
        Write-Host "[FAIL] java >= 11 required for PlantUML; detected: $javaVersionOneLine"
        $failed = 1
    }
} else {
    Write-Host "[FAIL] java not found"
    $failed = 1
}

$javacCmd = Get-Command "javac" -ErrorAction SilentlyContinue
if ($javacCmd) {
    Write-Host "[PASS] javac available: $($javacCmd.Source)"
} else {
    Write-Host "[FAIL] javac not available"
    $failed = 1
}

$resvgCandidates = @()
if ($env:THESIS_RESVG_EXE) { $resvgCandidates += $env:THESIS_RESVG_EXE }
$resvgCandidates += (Join-Path $root "vendor\resvg\resvg.exe")
$resvgCmd = Get-Command "resvg" -ErrorAction SilentlyContinue
if ($resvgCmd) { $resvgCandidates += $resvgCmd.Source }
$resvg = $resvgCandidates | Where-Object { $_ -and (Test-Path $_) } | Select-Object -First 1
if ($resvg) {
    Write-Host "[PASS] resvg: $resvg"
    if (-not $env:THESIS_RESVG_EXE) {
        $env:THESIS_RESVG_EXE = $resvg
    }
    & $resvg --version
} else {
    Write-Host "[FAIL] resvg not found. Put resvg.exe in vendor\resvg\ or set THESIS_RESVG_EXE."
    $failed = 1
}

if ($env:NEWAPI_API_KEY) {
    Write-Host "[PASS] NEWAPI_API_KEY is set"
} else {
    Write-Host "[WARN] NEWAPI_API_KEY is not set; prepare-ai-figures will need it unless using dry-run/static figures."
}

try {
    $word = New-Object -ComObject Word.Application
    $word.Quit()
    Write-Host "[PASS] Microsoft Word COM is available"
} catch {
    Write-Host "[WARN] Microsoft Word COM is unavailable; Windows postprocess will not work on this machine."
}

uv run python tools\cli.py version
if ($LASTEXITCODE -ne 0) {
    Write-Host "[FAIL] workflow CLI version command failed"
    $failed = 1
}
uv run python tools\cli.py selftest --summary
if ($LASTEXITCODE -ne 0) {
    Write-Host "[FAIL] workflow CLI selftest --summary failed"
    $failed = 1
}

exit $failed
