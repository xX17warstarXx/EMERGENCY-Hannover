param([switch]$Rollback, [string]$Project='E:\Steam\steamapps\common\EMERGENCY 20\data\emergency_hannover')
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
if(@(Get-Process -Name emergency5,editor,em5_launcher -ErrorAction SilentlyContinue).Count -gt 0){throw 'Spiel, Launcher und World Builder zuerst schliessen.'}
$project=(Resolve-Path -LiteralPath $Project).Path
$projectFile=Join-Path $project 'project.json'
$info=Get-Content -LiteralPath $projectFile -Raw|ConvertFrom-Json
if($info.Properties.Name -ne 'emergency_hannover'){throw 'Falsches Projekt.'}
$manifest=Get-Content -LiteralPath (Join-Path $PSScriptRoot 'Manifest.json') -Raw|ConvertFrom-Json
if($manifest.package -ne 'hannover_pooltest'){throw 'Ungueltiges Manifest.'}
$dest=Join-Path $project $manifest.package
$source=Join-Path $PSScriptRoot 'Payload'
$stateDir=Join-Path $env:LOCALAPPDATA 'EMERGENCY-Hannover'
$state=Join-Path $stateDir 'pooltest-0711.json'
function Hash([string]$p){(Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash}
function Rel([string]$base,[string]$path){Join-Path $base ($path.Replace('/','\'))}
if($Rollback){
 if(!(Test-Path -LiteralPath $state -PathType Leaf)){throw 'Keine 8D-Sicherung registriert.'}
 $meta=Get-Content -LiteralPath $state -Raw|ConvertFrom-Json
 if($meta.project -ne $project){throw 'Sicherung passt nicht zum Projekt.'}
 $current=Hash $projectFile
 if($current -notin @($meta.oldHash,$meta.newHash)){throw 'Projekt wurde inzwischen veraendert. Kein automatischer Rollback.'}
 $old=Join-Path $meta.backup 'project.before.json'
 if((Hash $old) -ne $meta.oldHash){throw 'Sicherung ungueltig.'}
 if(Test-Path -LiteralPath $dest){
  $existing=@(Get-ChildItem -LiteralPath $dest -Recurse -File -Force)
  foreach($f in $existing){
   $match=@($manifest.files | Where-Object { (Rel $dest $_.path) -eq $f.FullName })
   if($match.Count -ne 1 -or (Hash $f.FullName) -ne $match[0].sha256){throw 'Neues Paket wurde inzwischen veraendert. Kein automatischer Rollback.'}
  }
  # Restore the project package list before removing only our package.
  Copy-Item -LiteralPath $old -Destination $projectFile -Force
  if((Hash $projectFile) -ne $meta.oldHash){throw 'Rollback project.json fehlgeschlagen.'}
  Remove-Item -LiteralPath $dest -Recurse -Force
 } else {
  Copy-Item -LiteralPath $old -Destination $projectFile -Force
  if((Hash $projectFile) -ne $meta.oldHash){throw 'Rollback project.json fehlgeschlagen.'}
 }
 Remove-Item -LiteralPath $state
 Write-Host '8D zurueckgesetzt. Karten-/Navigationsdateien und Plugin blieben unveraendert.' -ForegroundColor Green
 return
}
if(Test-Path -LiteralPath $state){throw 'Test 8D bereits registriert.'}
if(Test-Path -LiteralPath $dest){throw 'Paketordner existiert bereits. Abbruch.'}
if($info.AssetPackages -contains $manifest.package){throw 'Paketname bereits registriert.'}
if($info.AssetPackages -notcontains 'content'){throw 'Hannover content-Paket fehlt.'}
$root=Split-Path $project -Parent
if(Test-Path -LiteralPath (Join-Path $root 'emergency_hannover.zip')){throw 'Doppelte Hannover-ZIP aus data entfernen/sichern.'}
if((Hash (Join-Path $project 'content\asset_package.bin')) -ne $manifest.contentHash){throw 'Kartenstand seit hochgeladener Registrierung veraendert. Bitte aktuelle asset_package.bin senden.'}
foreach($f in $manifest.files){if((Hash (Rel $source $f.path)) -ne $f.sha256){throw 'Patchdatei ungueltig.'}}
# Check every local binary registry for collisions with the two new IDs.
$ids=@($manifest.files | Where-Object { $null -ne $_.PSObject.Properties['assetIdHex'] })
foreach($reg in (Get-ChildItem -LiteralPath $root -Recurse -File -Filter 'asset_package.bin')){
 $hex=[BitConverter]::ToString([IO.File]::ReadAllBytes($reg.FullName))
 foreach($id in $ids){
  $pattern=([regex]::Matches($id.assetIdHex,'..')|ForEach-Object {$_.Value}) -join '-'
  if($hex.Contains($pattern)){throw "Asset-ID kollidiert: $($id.assetId) in $($reg.FullName)"}
 }
}
foreach($reg in (Get-ChildItem -LiteralPath $root -Recurse -File -Filter 'asset_package.json')){
 $raw=Get-Content -LiteralPath $reg.FullName -Raw
 foreach($id in $ids){if($raw -match ('(?<![0-9])'+[regex]::Escape($id.assetId)+'(?![0-9])')){throw "Asset-ID kollidiert: $($id.assetId)"}}
}
$backup=Join-Path ([Environment]::GetFolderPath('MyDocuments')) ('Hannover-PoolBackup-'+(Get-Date -Format 'yyyyMMdd-HHmmssfff'))
New-Item -ItemType Directory -Path $backup|Out-Null
$oldHash=Hash $projectFile
Copy-Item -LiteralPath $projectFile -Destination (Join-Path $backup 'project.before.json')
if((Hash (Join-Path $backup 'project.before.json')) -ne $oldHash){throw 'Backup fehlgeschlagen.'}
$info.AssetPackages=@($info.AssetPackages)+@($manifest.package)
$newProject=Join-Path $backup 'project.after.json'
[IO.File]::WriteAllText($newProject,($info|ConvertTo-Json -Depth 100),[Text.UTF8Encoding]::new($false))
$check=Get-Content -LiteralPath $newProject -Raw|ConvertFrom-Json
if($check.AssetPackages -notcontains 'content' -or $check.AssetPackages -notcontains $manifest.package){throw 'Projektliste ungueltig.'}
$newHash=Hash $newProject
New-Item -ItemType Directory -Path $stateDir -Force|Out-Null
@{project=$project;backup=$backup;oldHash=$oldHash;newHash=$newHash}|ConvertTo-Json|Set-Content -LiteralPath $state -Encoding UTF8
try {
 New-Item -ItemType Directory -Path $dest|Out-Null
 foreach($f in $manifest.files){
  $target=Rel $dest $f.path
  New-Item -ItemType Directory -Force -Path (Split-Path $target -Parent)|Out-Null
  Copy-Item -LiteralPath (Rel $source $f.path) -Destination $target
  if((Hash $target) -ne $f.sha256){throw 'Paketkopie fehlgeschlagen.'}
 }
 Copy-Item -LiteralPath $newProject -Destination $projectFile -Force
 if((Hash $projectFile) -ne $newHash){throw 'Projektregistrierung fehlgeschlagen.'}
 if((Hash (Join-Path $project 'content\asset_package.bin')) -ne $manifest.contentHash){throw 'Kartenregistrierung unerwartet veraendert.'}
} catch {Write-Warning "Installation unterbrochen; Sicherung: $backup. 8D Rollback.cmd ausfuehren.";throw}
Write-Host 'TEST 8D POOLREGISTRIERUNG INSTALLIERT. KEIN DLL-BUILD.' -ForegroundColor Green
Write-Host 'Einsatzpool absichtlich leer. TLF-Testbutton noch NICHT verwenden.'
Write-Host "Sicherung: $backup"
