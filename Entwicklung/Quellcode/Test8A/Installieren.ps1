# EMERGENCY Hannover 0.78.3 – diagnose/fix build script, native plugin only.
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
$base=$PSScriptRoot
$expectedPackages=@('A44CE7849FC7F110D6073692F16A779040C7A00CD71F04451F613D7C8953F49B')
$buildLog=Join-Path $base '0.78-Build.log'
$already=Join-Path $env:LOCALAPPDATA 'EMERGENCY-Hannover\backup-0711.txt'
if(Test-Path -LiteralPath $already -PathType Leaf){throw 'Vorheriger 0.71.1-Test installiert. Erst Rollback.cmd ausfuehren, dann erneut installieren.'}
function Say([string]$message){Write-Host $message}
function Find-Project {
  $candidates = New-Object System.Collections.Generic.List[string]
  $candidates.Add('E:\Steam\steamapps\common\EMERGENCY 20\data\emergency_hannover')
  $saved=Join-Path $env:LOCALAPPDATA 'EMERGENCY-Hannover\project.txt'
  if(Test-Path -LiteralPath $saved -PathType Leaf){$candidates.Add((Get-Content -LiteralPath $saved -Raw).Trim())}
  $roots=@('E:\Steam','C:\Program Files (x86)\Steam','C:\Program Files\Steam')
  foreach($key in @('HKCU:\Software\Valve\Steam','HKLM:\SOFTWARE\WOW6432Node\Valve\Steam')){
    $settings=Get-ItemProperty $key -ErrorAction SilentlyContinue
    if($null -ne $settings){
      # Windows-Steam-Registry-Eintraege enthalten nicht immer beide Werte.
      # Unter StrictMode loest ein fehlender Wert sonst PropertyNotFoundStrict aus.
      foreach($propertyName in @('SteamPath','InstallPath')){
        $property=$settings.PSObject.Properties[$propertyName]
        if($null -ne $property -and ![string]::IsNullOrWhiteSpace([string]$property.Value)){
          $roots+=([string]$property.Value)
        }
      }
    }
  }
  $libraries=@($roots|Where-Object {$_ -and (Test-Path -LiteralPath $_)}|Select-Object -Unique)
  foreach($steam in $roots){
    if(!$steam){continue}
    $vdf=Join-Path $steam 'steamapps\libraryfolders.vdf'
    if(Test-Path -LiteralPath $vdf){
      foreach($m in [regex]::Matches((Get-Content -LiteralPath $vdf -Raw),'"path"\s+"([^"\r\n]+)"')){
        $libraries+=($m.Groups[1].Value.Replace('\\','\'))
      }
    }
  }
  foreach($lib in ($libraries|Select-Object -Unique)){
    $candidates.Add((Join-Path $lib 'steamapps\common\EMERGENCY 20\data\emergency_hannover'))
  }
  foreach($candidate in ($candidates|Where-Object {$_}|Select-Object -Unique)){
    if(!(Test-Path -LiteralPath (Join-Path $candidate 'project.json') -PathType Leaf)){continue}
    if(!(Test-Path -LiteralPath (Join-Path $candidate 'content\asset_package.bin') -PathType Leaf)){continue}
    $json=Get-Content -LiteralPath (Join-Path $candidate 'project.json') -Raw | ConvertFrom-Json
    if($json.Properties.Name -eq 'emergency_hannover') {return $candidate}
  }
  throw 'Projekt emergency_hannover nicht gefunden. Es werden keine Dateien veraendert.'
}
$project=Find-Project
Say "Hannover-Projekt: $project"
if(@(Get-Process -Name emergency5,editor -ErrorAction SilentlyContinue).Count -gt 0){throw 'EMERGENCY 20 / World Editor bitte zuerst schliessen.'}
$projectInfo=Get-Content -LiteralPath (Join-Path $project 'project.json') -Raw | ConvertFrom-Json
if(!$projectInfo.Plugins -or $projectInfo.Plugins.hannover_bridge -ne 'em5_game') {throw 'Hannover-Plugin hannover_bridge ist nicht im Projekt registriert. Keine Installation.'}
if((Get-FileHash -LiteralPath (Join-Path $project 'x64\hannover_bridge.dll') -Algorithm SHA256).Hash -ne 'DB5BA5929C7C8595564E43DDF8807816540B69F9636A656CB4A8F2032DCAA9E9'){throw 'Original-DLL 0.71 erforderlich.'}
$pkg=Join-Path $project 'content\asset_package.bin'
if((Get-FileHash -LiteralPath $pkg -Algorithm SHA256).Hash -notin $expectedPackages){throw 'Nur Original-Kartenbasis 0.71 zugelassen. Keine Aenderung.'}
$sdk='E:\EMERGENCY-Entwicklung\emergency5_sdk'
$ms='C:\Program Files\Microsoft Visual Studio\2022\Community\MSBuild\Current\Bin\MSBuild.exe'
if(!(Test-Path -LiteralPath $sdk -PathType Container)){throw "EMERGENCY SDK fehlt: $sdk. Keine Aenderung."}
if(!(Test-Path -LiteralPath $ms -PathType Leaf)){throw "MSBuild fehlt: $ms. Keine Aenderung."}
$python=$null; $argsPrefix=@()
if(Get-Command py -ErrorAction SilentlyContinue){$python='py';$argsPrefix=@('-3.12','-B')}
elseif(Get-Command python -ErrorAction SilentlyContinue){$python='python';$argsPrefix=@('-B')}
if(!$python){throw 'Python 3.12 fuer einmalige DLL-Kompilierung nicht gefunden. Keine Aenderung.'}
Say 'Kompiliere Hannover-Feuerwehr-Plugin mit deinem lokalen SDK ...'
Say "Das vollstaendige Protokoll wird gespeichert: $buildLog"
$native=Join-Path $base 'NativeUI'
$oldPreference=$ErrorActionPreference
$exitCode=9999
Push-Location $native
try {
  # PowerShell 5.1 behandelt native stderr-Ausgaben mit StrictMode/Stop als
  # NativeCommandError. Wir sammeln die Compilerfehler stattdessen vollstaendig.
  $ErrorActionPreference='Continue'
  & $python @argsPrefix 'build_ui.py' 2>&1 | ForEach-Object { [string]$_ } | Out-File -LiteralPath $buildLog -Encoding UTF8
  $exitCode=$LASTEXITCODE
} finally {
  $ErrorActionPreference=$oldPreference
  Pop-Location
}
if($exitCode -ne 0){
  $summary=Join-Path $native '0.78-Compilerfehler.txt'
  $mslog=Join-Path $native 'MSBuild-0783.log'
  Write-Host ''
  Write-Host 'KOMPILIERUNG FEHLGESCHLAGEN: Konkrete Compilerfehler:' -ForegroundColor Red
  if(Test-Path -LiteralPath $summary -PathType Leaf){
    Get-Content -LiteralPath $summary | Select-Object -First 20 | ForEach-Object {Write-Host $_}
  } elseif(Test-Path -LiteralPath $mslog -PathType Leaf){
    Get-Content -LiteralPath $mslog | Select-String -Pattern 'error C[0-9]+|error MSB[0-9]+|error LNK[0-9]+|fatal error' | Select-Object -First 20 | ForEach-Object {Write-Host $_}
  } elseif(Test-Path -LiteralPath $buildLog){
    Get-Content -LiteralPath $buildLog -Tail 30 | ForEach-Object {Write-Host $_}
  }
  throw "MSBuild-Code $exitCode. Es wurde KEINE neue DLL installiert. Bitte 0.78-Build.log und ggf. NativeUI\MSBuild-0783.log senden."
}
$dll=Join-Path $project 'x64\hannover_bridge.dll'
$new=Join-Path $base 'NativeUI\UI-compiled\hannover_bridge.dll'
if(!(Test-Path -LiteralPath $new -PathType Leaf) -or ((Get-Item -LiteralPath $new).Length -lt 10000)) {throw 'Keine gueltige kompilierte Plugin-DLL vorhanden. Keine Aenderung.'}
$bytes=[IO.File]::ReadAllBytes($new)
if(!([Text.Encoding]::ASCII.GetString($bytes).Contains('CreatePluginInstance_hannover_bridge'))){throw 'Plugin-Export nicht gefunden. Keine Aenderung.'}
if(!(Test-Path -LiteralPath (Split-Path $dll -Parent) -PathType Container)){throw 'Projekt-x64-Ordner fehlt. Keine Aenderung.'}
$destRoot=Join-Path ([Environment]::GetFolderPath('MyDocuments')) ('Hannover-Backup-0711-'+(Get-Date -Format 'yyyyMMdd-HHmmssfff'))
New-Item -ItemType Directory -Force $destRoot | Out-Null
$oldExists=Test-Path -LiteralPath $dll -PathType Leaf
$oldHash=''
if($oldExists){
  $oldHash=(Get-FileHash -LiteralPath $dll -Algorithm SHA256).Hash
  Copy-Item -LiteralPath $dll -Destination (Join-Path $destRoot 'hannover_bridge.before.dll')
  if((Get-FileHash -LiteralPath (Join-Path $destRoot 'hannover_bridge.before.dll') -Algorithm SHA256).Hash -ne $oldHash){throw 'Backup fehlgeschlagen. Keine Aenderung.'}
}
$newHash=(Get-FileHash -LiteralPath $new -Algorithm SHA256).Hash
$meta=[ordered]@{project=$project;dll=$dll;oldExists=$oldExists;oldHash=$oldHash;newHash=$newHash;version='0.71.1-test8a-mapaudit'}
$meta|ConvertTo-Json|Set-Content -LiteralPath (Join-Path $destRoot 'installation.json') -Encoding UTF8
try {
  Copy-Item -LiteralPath $new -Destination $dll -Force
  if((Get-FileHash -LiteralPath $dll -Algorithm SHA256).Hash -ne $newHash){throw 'Plugin-DLL nach Kopie veraendert.'}
} catch {
  if($oldExists){Copy-Item -LiteralPath (Join-Path $destRoot 'hannover_bridge.before.dll') -Destination $dll -Force}
  elseif(Test-Path -LiteralPath $dll){Remove-Item -LiteralPath $dll -Force}
  throw
}
$stateDir=Join-Path $env:LOCALAPPDATA 'EMERGENCY-Hannover'
New-Item -ItemType Directory -Force $stateDir|Out-Null
try { Set-Content -LiteralPath (Join-Path $stateDir 'backup-0711.txt') -Value $destRoot -Encoding UTF8 }
catch {
 if($oldExists){Copy-Item -LiteralPath (Join-Path $destRoot 'hannover_bridge.before.dll') -Destination $dll -Force}
 elseif(Test-Path -LiteralPath $dll){Remove-Item -LiteralPath $dll -Force}
 throw
}
Say ''
Write-Host '0.71.1 TEST8A MAPAUDIT INSTALLIERT!' -ForegroundColor Green
Say "Vorherige DLL gesichert in: $destRoot"
Say 'Im Spiel: Feuerwehr > TLF TEST ERZEUGEN. Originalleiste bleibt sichtbar.'
Say 'TLF-Test ist bei fehlerhaftem Spielstart oder fehlenden Pools gesperrt.'
Say 'Diagnoselog: %TEMP%\Hannover-0711-Test8A.log'
