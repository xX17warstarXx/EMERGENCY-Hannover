param([switch]$Rollback, [switch]$CheckOnly, [switch]$PreparePatch)
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$candidates = [System.Collections.Generic.List[string]]::new()
function Add-Candidate([string]$Path) {
    if (-not [string]::IsNullOrWhiteSpace($Path)) {
        $Path = $Path.Trim().Trim('"')
        if ($Path -notmatch '\\Microsoft\\WindowsApps\\' -and (Test-Path -LiteralPath $Path -PathType Leaf) -and -not $candidates.Contains($Path)) {
            $candidates.Add($Path)
        }
    }
}
Add-Candidate $env:EMERGENCY_HANNOVER_PYTHON
foreach ($root in @($env:pythonLocation, $env:Python_ROOT_DIR, $env:Python3_ROOT_DIR)) {
    if ($root) { Add-Candidate (Join-Path $root "python.exe") }
}
# Ask the launcher for registered paths only; never run its default version.
foreach ($launcher in @(Get-Command py.exe -CommandType Application -All -ErrorAction SilentlyContinue)) {
    try {
        $lines = & $launcher.Source -0p 2>$null
        foreach ($line in $lines) {
            if ("$line" -match '([A-Za-z]:\\.*?python\.exe)\s*"?\s*$') {
                Add-Candidate $Matches[1]
            }
        }
    } catch {}
}
foreach ($cmd in @(Get-Command python.exe, python3.exe -CommandType Application -All -ErrorAction SilentlyContinue)) {
    Add-Candidate $cmd.Source
}
$roots = @()
if ($env:LOCALAPPDATA) {
    $roots += (Join-Path $env:LOCALAPPDATA 'Python')
    $roots += (Join-Path $env:LOCALAPPDATA 'Programs\Python')
}
if ($env:ProgramFiles) { $roots += $env:ProgramFiles }
if (${env:ProgramFiles(x86)}) { $roots += ${env:ProgramFiles(x86)} }
foreach ($root in $roots) {
    if (Test-Path -LiteralPath $root -PathType Container) {
        Get-ChildItem -LiteralPath $root -Directory -ErrorAction SilentlyContinue |
            Where-Object { $_.Name -like 'Python*' } |
            Sort-Object Name -Descending |
            ForEach-Object { Add-Candidate (Join-Path $_.FullName 'python.exe') }
    }
}
$selected = $null
foreach ($candidate in $candidates) {
    try {
        & $candidate -I -c 'import sys; sys.exit(0 if sys.version_info.major == 3 and sys.version_info.minor >= 8 else 1)' 2>$null
        if ($LASTEXITCODE -eq 0) {
            $selected = $candidate
            break
        }
    } catch {}
}
if (-not $selected) {
    Write-Host ("Gepruefte Python-Pfade: " + $candidates.Count)
    foreach ($candidate in $candidates) { Write-Host "  $candidate" }
    Write-Host 'FEHLER: Keine funktionierende Python-3-Version (mindestens 3.8) gefunden.' -ForegroundColor Red
    Write-Host 'Python installieren/reparieren, oder EMERGENCY_HANNOVER_PYTHON auf eine gueltige python.exe setzen.'
    exit 1
}
Write-Host "Python gefunden: $selected"
if ($CheckOnly) { exit 0 }
if ($PreparePatch) { & $selected (Join-Path $PSScriptRoot "prepare_patch.py"); exit $LASTEXITCODE }
$scriptArgs = @()
if ($Rollback) { $scriptArgs += '--rollback' }
& $selected (Join-Path $PSScriptRoot 'install.py') @scriptArgs
exit $LASTEXITCODE
