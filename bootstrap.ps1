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

function Download-FirstAvailable {
    param(
        [string[]]$Urls,
        [string]$OutFile
    )
    foreach ($url in $Urls) {
        try {
            Write-Host "[INFO] downloading $url"
            Invoke-WebRequest -Uri $url -OutFile $OutFile -UseBasicParsing
            return $true
        } catch {
            Write-Host "[WARN] download failed: $url"
        }
    }
    return $false
}

function Copy-DirectoryContents {
    param(
        [string]$Source,
        [string]$Destination
    )
    if (Test-Path $Destination) {
        Remove-Item -Recurse -Force $Destination
    }
    New-Item -ItemType Directory -Force $Destination | Out-Null
    Copy-Item -Recurse -Force (Join-Path $Source "*") $Destination
}

function Ensure-Uv {
    if (Get-Command uv -ErrorAction SilentlyContinue) {
        return
    }
    Write-Host "uv is not installed."
    Write-Host "Install uv from https://docs.astral.sh/uv/getting-started/installation/ and rerun this script."
    exit 1
}

function Ensure-Resvg {
    $resvgDir = Join-Path $root "vendor\resvg"
    $resvgExe = Join-Path $resvgDir "resvg.exe"
    if (Test-Path $resvgExe) {
        Write-Host "[PASS] resvg already installed: $resvgExe"
        return
    }

    Write-Host "[INFO] vendor\resvg\resvg.exe is missing; attempting to download a Windows resvg runtime."
    New-Item -ItemType Directory -Force $resvgDir | Out-Null
    $zipPath = Join-Path $env:TEMP "workflow-bundle-resvg-win64.zip"
    $extractDir = Join-Path $env:TEMP "workflow-bundle-resvg-win64"
    $urls = @()
    try {
        $release = Invoke-RestMethod -Uri "https://api.github.com/repos/linebender/resvg/releases/latest" -UseBasicParsing
        $asset = $release.assets |
            Where-Object { $_.name -match "(?i)resvg.*(win|windows|pc-windows).*\.zip$" } |
            Select-Object -First 1
        if ($asset -and $asset.browser_download_url) {
            $urls += $asset.browser_download_url
        }
    } catch {
        Write-Host "[WARN] failed to query latest resvg release metadata."
    }
    $urls += @(
        "https://github.com/linebender/resvg/releases/download/v0.45.1/resvg-win64.zip",
        "https://github.com/linebender/resvg/releases/download/v0.44.0/resvg-win64.zip",
        "https://github.com/linebender/resvg/releases/download/v0.43.0/resvg-win64.zip"
    )
    if (Download-FirstAvailable -Urls $urls -OutFile $zipPath) {
        if (Test-Path $extractDir) {
            Remove-Item -Recurse -Force $extractDir
        }
        Expand-Archive -Path $zipPath -DestinationPath $extractDir -Force
        $found = Get-ChildItem -Path $extractDir -Recurse -Filter resvg.exe | Select-Object -First 1
        if ($found) {
            Copy-Item -Force $found.FullName $resvgExe
            Write-Host "[PASS] installed $resvgExe"
        } else {
            Write-Host "[WARN] downloaded archive did not contain resvg.exe."
        }
    }
}

function Ensure-PortableJdk {
    $jdkRoot = Join-Path $root "runtime\jdk"
    $javaExe = Join-Path $jdkRoot "bin\java.exe"
    if (Test-Path $javaExe) {
        Write-Host "[PASS] portable JDK already installed: $jdkRoot"
        return
    }

    Write-Host "[INFO] runtime\jdk is missing; attempting to download portable Temurin JDK 17."
    New-Item -ItemType Directory -Force (Join-Path $root "runtime") | Out-Null
    $zipPath = Join-Path $env:TEMP "workflow-bundle-temurin17-jdk.zip"
    $extractDir = Join-Path $env:TEMP "workflow-bundle-temurin17-jdk"
    $urls = @(
        "https://api.adoptium.net/v3/binary/latest/17/ga/windows/x64/jdk/hotspot/normal/eclipse?project=jdk"
    )
    if (-not (Download-FirstAvailable -Urls $urls -OutFile $zipPath)) {
        Write-Host "[WARN] portable JDK download failed."
        return
    }
    if (Test-Path $extractDir) {
        Remove-Item -Recurse -Force $extractDir
    }
    Expand-Archive -Path $zipPath -DestinationPath $extractDir -Force
    $found = Get-ChildItem -Path $extractDir -Directory -Recurse |
        Where-Object { Test-Path (Join-Path $_.FullName "bin\java.exe") } |
        Select-Object -First 1
    if ($found) {
        Copy-DirectoryContents -Source $found.FullName -Destination $jdkRoot
        Write-Host "[PASS] installed portable JDK: $jdkRoot"
    } else {
        Write-Host "[WARN] downloaded JDK archive did not contain bin\java.exe."
    }
}

function Ensure-PortableNode {
    $nodeRoot = Join-Path $root "runtime\node"
    $nodeExe = Join-Path $nodeRoot "node.exe"
    if (Test-Path $nodeExe) {
        Write-Host "[PASS] portable Node.js already installed: $nodeRoot"
        return
    }

    Write-Host "[INFO] runtime\node is missing; attempting to download portable Node.js LTS."
    New-Item -ItemType Directory -Force (Join-Path $root "runtime") | Out-Null
    $zipPath = Join-Path $env:TEMP "workflow-bundle-node-win-x64.zip"
    $extractDir = Join-Path $env:TEMP "workflow-bundle-node-win-x64"
    $urls = @()
    try {
        $index = Invoke-RestMethod -Uri "https://nodejs.org/dist/index.json" -UseBasicParsing
        $latestLts = $index | Where-Object { $_.lts } | Select-Object -First 1
        if ($latestLts -and $latestLts.version) {
            $version = [string]$latestLts.version
            $urls += "https://nodejs.org/dist/$version/node-$version-win-x64.zip"
        }
    } catch {
        Write-Host "[WARN] failed to query latest Node.js LTS metadata."
    }
    $urls += @(
        "https://nodejs.org/dist/v20.19.6/node-v20.19.6-win-x64.zip",
        "https://nodejs.org/dist/v20.19.5/node-v20.19.5-win-x64.zip"
    )
    if (-not (Download-FirstAvailable -Urls $urls -OutFile $zipPath)) {
        Write-Host "[WARN] portable Node.js download failed."
        return
    }
    if (Test-Path $extractDir) {
        Remove-Item -Recurse -Force $extractDir
    }
    Expand-Archive -Path $zipPath -DestinationPath $extractDir -Force
    $found = Get-ChildItem -Path $extractDir -Directory -Recurse |
        Where-Object { Test-Path (Join-Path $_.FullName "node.exe") } |
        Select-Object -First 1
    if ($found) {
        Copy-DirectoryContents -Source $found.FullName -Destination $nodeRoot
        Write-Host "[PASS] installed portable Node.js: $nodeRoot"
    } else {
        Write-Host "[WARN] downloaded Node.js archive did not contain node.exe."
    }
}

Ensure-Uv
uv sync

Ensure-Resvg
Ensure-PortableJdk
Ensure-PortableNode

$portableJdkBin = Join-Path $root "runtime\jdk\bin"
if (Test-Path (Join-Path $portableJdkBin "java.exe")) {
    $env:JAVA_HOME = Join-Path $root "runtime\jdk"
    $env:PATH = "$portableJdkBin;$env:PATH"
}
$portableNode = Join-Path $root "runtime\node"
if (Test-Path (Join-Path $portableNode "node.exe")) {
    $env:PATH = "$portableNode;$env:PATH"
}

$graphvizVendor = Join-Path $root "vendor\graphviz_wasm"
if (Test-Path (Join-Path $graphvizVendor "package-lock.json")) {
    Write-Host "[INFO] installing Graphviz WASM node dependencies."
    npm ci --silent --no-fund --no-audit --prefix $graphvizVendor
}

$resvgExe = Join-Path $root "vendor\resvg\resvg.exe"
if (-not (Test-Path $resvgExe)) {
    Write-Host "[WARN] resvg is still missing."
    Write-Host "Place resvg.exe in vendor\resvg\ or set THESIS_RESVG_EXE before running prepare-figures."
}

Write-Host "Bootstrap complete. Run .\doctor.ps1 to verify the Windows runtime."
