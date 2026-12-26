# Nur lesende Diagnose. Aendert keine Dateien im Spiel oder SDK.
param(
    [string]$GameRoot='E:\Steam\steamapps\common\EMERGENCY 20',
    [string]$SdkRoot='E:\EMERGENCY-Entwicklung\emergency5_sdk'
)
$ErrorActionPreference='Continue'
$report=Join-Path $PSScriptRoot 'Hannover-Test8A-Kartendiagnose.txt'
$project=Join-Path $GameRoot 'data\emergency_hannover'
& {
    '=== Hannover Test8A: Karten- und SDK-Inventar ==='
    Get-Date -Format o
    "Projekt: $project"
    if(!(Test-Path -LiteralPath $project -PathType Container)){ 'Projekt nicht gefunden'; return }
    '--- project.json ---'
    Get-Content -LiteralPath (Join-Path $project 'project.json') -ErrorAction SilentlyContinue
    '--- Alle Hannover-Dateien mit Pool/Karte/Navigation-Bezug ---'
    Get-ChildItem -LiteralPath $project -File -Recurse -ErrorAction SilentlyContinue |
        Where-Object { $_.Name -match 'pool|hannover|world.?model|navigation|ground.?map|street.?network|asset_package|project\.json' } |
        Select-Object FullName,Length | Format-List | Out-String -Width 320
    '--- Fundstellen der Pool-Schluessel in Projekt-JSON (bis 16 MiB) ---'
    Get-ChildItem -LiteralPath $project -Recurse -File -Filter '*.json' -ErrorAction SilentlyContinue |
        Where-Object { $_.Length -le 16MB } |
        Select-String -Pattern 'hannover_freeplay_eventpool|hannover_freeplay_unitpool' |
        Select-Object -First 100 Path,LineNumber,Line | Format-List | Out-String -Width 320
    '--- Pool-Dateien in Originalprojekten (nur Namen und Groesse) ---'
    foreach($name in @('em5','em2016','em2017','em20years')){
        $folder=Join-Path (Join-Path $GameRoot 'data') $name
        if(Test-Path -LiteralPath $folder){
            Get-ChildItem -LiteralPath $folder -Recurse -File -ErrorAction SilentlyContinue |
                Where-Object { $_.Name -match 'event.?pool|unit.?pool' } |
                Select-Object -First 100 FullName,Length | Format-List | Out-String -Width 320
        }
    }
    '--- Lokale qsf_ai-API: Weltmodell-Header und Abfragemethoden ---'
    $ai=Join-Path $SdkRoot 'plugin_api\qsf_ai'
    if(Test-Path -LiteralPath $ai){
        $headers=@(Get-ChildItem -LiteralPath $ai -Recurse -File -Filter '*.h' |
            Where-Object { $_.Name -match 'WorldModel|NavigationSystem|NavigationMap' })
        $headers | Select-Object FullName,Length | Format-List | Out-String -Width 320
        $headers | Select-String -Pattern 'getWorldModel|tryGetWorldModel|hasWorldModel|findWorldModel|isWorldModel|containsWorldModel' |
            Select-Object -First 100 Path,LineNumber,Line | Format-List | Out-String -Width 320
    } else { 'qsf_ai-Header nicht gefunden' }
    '--- Test8A-Pluginlog (letzte 250 Zeilen) ---'
    $log=Join-Path $env:TEMP 'Hannover-0711-Test8A.log'
    if(Test-Path -LiteralPath $log){Get-Content -LiteralPath $log -Tail 250}
    else { 'Kein Test8A-Log gefunden' }
    '--- Ende ---'
} | Out-File -LiteralPath $report -Encoding UTF8 -Width 320
Write-Host "Diagnose gespeichert: $report"
