param([switch]$Rollback, [string]$Project='E:\Steam\steamapps\common\EMERGENCY 20\data\emergency_hannover')
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
if(@(Get-Process -Name emergency5,editor,em5_launcher -ErrorAction SilentlyContinue).Count -gt 0){throw 'Spiel, Launcher und World Builder zuerst schliessen.'}
$project=(Resolve-Path -LiteralPath $Project).Path
$info=Get-Content -LiteralPath (Join-Path $project 'project.json') -Raw|ConvertFrom-Json
if($info.Properties.Name -ne 'emergency_hannover'){throw 'Falsches Projekt.'}
$manifest=Get-Content -LiteralPath (Join-Path $PSScriptRoot 'Manifest.json') -Raw|ConvertFrom-Json
function Hash([string]$p){(Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash}
function Target($m){Join-Path $project $m.path}
$oldPatch=Join-Path $env:LOCALAPPDATA 'EMERGENCY-Hannover\meshfix-0711.json'
if(!$Rollback -and (Test-Path -LiteralPath $oldPatch)){throw 'Bitte zuerst Test 8B Rollback.cmd ausfuehren.'}
$duplicate=Join-Path (Split-Path $project -Parent) 'emergency_hannover.zip'
if(!$Rollback -and (Test-Path -LiteralPath $duplicate -PathType Leaf)){throw "Doppelte Projekt-ZIP in data: $duplicate. Erst ausserhalb data sichern, nicht loeschen."}
$stateDir=Join-Path $env:LOCALAPPDATA 'EMERGENCY-Hannover'
$state=Join-Path $stateDir 'meshrestore-0711.json'
if($Rollback){
 if(!(Test-Path -LiteralPath $state -PathType Leaf)){throw 'Keine Modellfix-Sicherung registriert.'}
 $meta=Get-Content -LiteralPath $state -Raw|ConvertFrom-Json
 if($meta.project -ne $project){throw 'Sicherung passt nicht zum Projekt.'}
 $backup=$meta.backup
 foreach($m in $manifest.files){
  if((Hash (Target $m)) -notin @($m.newHash,$m.oldHash)){throw "Modell fremdveraendert: $($m.name)"}
  if((Hash (Join-Path $backup $m.name)) -ne $m.oldHash){throw 'Sicherung ungueltig.'}
 }
 foreach($m in $manifest.files){
  Copy-Item -LiteralPath (Join-Path $backup $m.name) -Destination (Target $m) -Force
  if((Hash (Target $m)) -ne $m.oldHash){throw 'Rollback fehlgeschlagen; Sicherung bleibt registriert.'}
 }
 Remove-Item -LiteralPath $state
 Write-Host 'Originalmodelle und Asset-Registrierung wiederhergestellt. Plugin bleibt unveraendert.' -ForegroundColor Green
 return
}
if(Test-Path -LiteralPath $state){throw 'Modellfix bereits registriert. Erst Modell-Rollback verwenden.'}
foreach($m in $manifest.files){
 if((Hash (Target $m)) -ne $m.oldHash){throw "Originalmodell 0.71 erforderlich: $($m.name)"}
 if((Hash (Join-Path $PSScriptRoot ('Payload\'+$m.name))) -ne $m.newHash){throw 'Patchdatei ungueltig.'}
}
$backup=Join-Path ([Environment]::GetFolderPath('MyDocuments')) ('Hannover-MeshRestoreBackup-'+(Get-Date -Format 'yyyyMMdd-HHmmssfff'))
New-Item -ItemType Directory -Path $backup|Out-Null
foreach($m in $manifest.files){
 Copy-Item -LiteralPath (Target $m) -Destination (Join-Path $backup $m.name)
 if((Hash (Join-Path $backup $m.name)) -ne $m.oldHash){throw 'Sicherung fehlgeschlagen.'}
}
New-Item -ItemType Directory -Force -Path $stateDir|Out-Null
@{project=$project;backup=$backup}|ConvertTo-Json|Set-Content -LiteralPath $state -Encoding UTF8
try {
 foreach($m in $manifest.files){
  Copy-Item -LiteralPath (Join-Path $PSScriptRoot ('Payload\'+$m.name)) -Destination (Target $m) -Force
  if((Hash (Target $m)) -ne $m.newHash){throw 'Kopie fehlgeschlagen.'}
 }
} catch {
 Write-Warning "Installation unterbrochen. Originale gesichert: $backup. Modell-Rollback ausfuehren."
 throw
}
Write-Host 'TEST 8C RAILRESTORE INSTALLIERT. Plugin bleibt unveraendert.' -ForegroundColor Green
Write-Host "Sicherung: $backup"
