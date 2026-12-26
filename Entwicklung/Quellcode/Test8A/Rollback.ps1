$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
if(@(Get-Process -Name emergency5,editor -ErrorAction SilentlyContinue).Count -gt 0){throw 'Spiel und Editor zuerst schliessen.'}
$saved=Join-Path $env:LOCALAPPDATA 'EMERGENCY-Hannover\backup-0711.txt'
if(!(Test-Path -LiteralPath $saved -PathType Leaf)){throw 'Keine 0.71.1-Sicherung registriert.'}
$backup=(Get-Content -LiteralPath $saved -Raw).Trim()
$meta=Get-Content -LiteralPath (Join-Path $backup 'installation.json') -Raw|ConvertFrom-Json
if(!(Test-Path -LiteralPath $meta.dll -PathType Leaf)){throw 'Installierte Plugin-DLL fehlt.'}
$current=(Get-FileHash -LiteralPath $meta.dll -Algorithm SHA256).Hash
if($current -ne $meta.newHash){throw 'Plugin wurde nach 0.71.1 veraendert. Aus Sicherheitsgruenden kein Rollback.'}
if($meta.oldExists){
 $old=Join-Path $backup 'hannover_bridge.before.dll'
 if((Get-FileHash -LiteralPath $old -Algorithm SHA256).Hash -ne $meta.oldHash){throw 'Backup-DLL wurde veraendert. Abbruch.'}
 Copy-Item -LiteralPath $old -Destination $meta.dll -Force
 if((Get-FileHash -LiteralPath $meta.dll -Algorithm SHA256).Hash -ne $meta.oldHash){throw 'Wiederherstellung fehlgeschlagen.'}
}else{Remove-Item -LiteralPath $meta.dll -Force}
Remove-Item -LiteralPath $saved -Force
Write-Host '0.71.1 zurueckgesetzt. Der vorherige Pluginstand ist wiederhergestellt.' -ForegroundColor Green
