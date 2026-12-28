# Nur lokale Referenzdaten; keine Aenderung an EMERGENCY 20.
param([string]$GameData = 'E:\Steam\steamapps\common\EMERGENCY 20\data')
$ErrorActionPreference = 'Stop'
if (-not (Test-Path -LiteralPath $GameData -PathType Container)) { throw "Datenordner fehlt: $GameData" }
$out = Join-Path ([Environment]::GetFolderPath('Desktop')) 'Hannover-Fahrzeugreferenz'
New-Item -ItemType Directory -Force -Path $out | Out-Null
$types = 'TLF|HLF|DLK|RTW|ITW|GTLF|ELW|MZF|KdoW|WLF|TFMB|FwK|GW.H|GW.KFZ|ambulance|firefight|fire_engine|turntable|telesco|crane'
$extensions = '\.(json|material|dds|mesh|texture|png|tga|jpg)$'
$inventory = Get-ChildItem -LiteralPath $GameData -Directory | ForEach-Object {
  $package = $_
  foreach ($sub in @('content\prefab','content\material','content\texture','content\mesh','gamedata')) {
    $base = Join-Path $package.FullName $sub
    if (Test-Path -LiteralPath $base) {
      Get-ChildItem -LiteralPath $base -File -Recurse -ErrorAction SilentlyContinue | Where-Object {
        $_.Extension -match $extensions -and ($_.Name -match $types -or $_.DirectoryName -match 'orderinfo|unitpool')
      } | ForEach-Object {
        [pscustomobject]@{Package=$package.Name;Relative=$_.FullName.Substring($GameData.Length+1);Bytes=$_.Length}
      }
    }
  }
}
$inventory | Sort-Object Relative | Export-Csv -LiteralPath (Join-Path $out 'Fahrzeugdateien.csv') -NoTypeInformation -Encoding UTF8
$log = Join-Path $env:TEMP 'Hannover-080-Alarmierung.log'
if (Test-Path -LiteralPath $log) { Copy-Item -LiteralPath $log -Destination $out -Force }
# Keep stock game textures local. The file inventory and runtime OrderInfo list identify
# precisely which authorized UV/material reference is needed next, rather than copying all game data.
Write-Host "Fertig: $out. Bitte Fahrzeugdateien.csv und (nach dem Test) Hannover-080-Alarmierung.log hochladen."
