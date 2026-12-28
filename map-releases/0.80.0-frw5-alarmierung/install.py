"""Build only Hannover's independent dispatch controller with the user's installed EM20 SDK.
No changes to sdk or existing bridge. Register only after the DLL build succeeds."""
from pathlib import Path
import tempfile, shutil, subprocess, json, os, re, sys, hashlib, datetime
R=Path(__file__).resolve().parent
SDK=Path(os.environ.get('EMERGENCY_HANNOVER_SDK',r'E:\EMERGENCY-Entwicklung\emergency5_sdk'))
MS=Path(os.environ.get('EMERGENCY_HANNOVER_MSBUILD',r'C:\Program Files\Microsoft Visual Studio\2022\Community\MSBuild\Current\Bin\MSBuild.exe'))
PROJECT=Path(os.environ.get('EMERGENCY_HANNOVER_PROJECT',r'E:\Steam\steamapps\common\EMERGENCY 20\data\emergency_hannover'))
PLUGIN='hannover_dispatch'
EXPECTED_REGISTRY='cc7c74034c68436484b6b0cc3e9bb7240cee26e6c70321679d0d124c77ceb2b5'
SUPPORTED_REGISTRIES={EXPECTED_REGISTRY,"875948161cd66ca641ff3917b25c634cd537ad92370175ac7cfffd0af2d58c17"}
STATE=Path(os.environ.get('LOCALAPPDATA',str(Path.home())))/'EMERGENCY-Hannover'/'dispatch080-backup.json'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def check(ok,msg):
 if not ok:raise RuntimeError(msg)
def edit(p,old,new):
 s=p.read_text(encoding='utf-8-sig');check(s.count(old)==1,'SDK template unchanged expected: '+old);p.write_text(s.replace(old,new),encoding='utf-8-sig')
def configure_linker(proj):
 xml=proj.read_text(encoding='utf-8-sig')
 for marker,addition in (('<PreprocessorDefinitions>','BOOST_ALL_NO_LIB;BOOST_ERROR_CODE_HEADER_ONLY;'),
                         ('<AdditionalDependencies>','RocketCore.lib;qsf_logic.lib;'), ('<AdditionalIncludeDirectories>','$(QsfDir)external/librocket/include;'), ('<AdditionalLibraryDirectories>','$(QsfDir)external/_windows_x64/librocket/lib;')):
  check(xml.count(marker)==2,'SDK-Projekt weicht ab: '+marker)
  xml=xml.replace(marker,marker+addition)
 proj.write_text(xml,encoding='utf-8-sig')
def atomic(p,data):
 with tempfile.NamedTemporaryFile(dir=p.parent,delete=False) as t:
  name=Path(t.name);t.write(data)
 try:os.replace(name,p)
 finally:name.unlink(missing_ok=True)
def closed():
 raw=subprocess.check_output(['tasklist','/FO','CSV','/NH'],encoding='utf-8',errors='replace')
 check(not re.search(r'"(?:emergency5|editor|em5_editor|worldeditor)\.exe"',raw,re.I),'Spiel und Editor zuerst schliessen.')
def build():
 check(MS.is_file(),'MSBuild nicht gefunden: '+str(MS));check((SDK/'sample_plugins/plugin_template').is_dir(),'SDK Vorlage nicht gefunden: '+str(SDK))
 folder=Path(tempfile.mkdtemp(prefix='H080-Fix2-Dispatch-',dir=SDK.parent))
 shutil.copytree(SDK/'sample_plugins/plugin_template',folder,dirs_exist_ok=True,ignore=shutil.ignore_patterns('tmp','bin','.vs','lib'))
 g=folder/'game_plugin';src=g/'game_plugin';edit(src/'Main.cpp','CreatePluginInstance_game_plugin','CreatePluginInstance_'+PLUGIN)
 p=src/'plugin/Plugin.cpp';s=p.read_text(encoding='utf-8-sig')
 for sig,body in [('bool Plugin::onStartup()', 'return ::startDispatch();'),('void Plugin::onShutdown()', '::stopDispatch();')]:
  match=re.search(re.escape(sig)+r'\s*\{[^{}]*\}',s);check(match is not None,'SDK template differs: '+sig);s=s.replace(match[0],sig+'\n\t{\n\t\t'+body+'\n\t}')
 p.write_text(s,encoding='utf-8-sig');edit(p,'namespace user','#include "DispatchController.h"\nnamespace user')
 proj=g/'game_plugin.vcxproj';edit(proj,'<Import Project="postbuildevent.props" />','')
 # Apply the same Boost settings as the previous Hannover bridge build.
 # These must be set for PCH compilation as well, not only Plugin.cpp.
 configure_linker(proj)
 check((SDK/'plugin_api/lib/x64r/qsf_logic.lib').is_file(),
       'SDK-Bibliothek fehlt: '+str(SDK/'plugin_api/lib/x64r/qsf_logic.lib'))
 for rel in ('external/librocket/include/Rocket/Core/ElementDocument.h','external/_windows_x64/librocket/lib/RocketCore.lib'):
  check((SDK/'plugin_api'/rel).is_file(),'SDK fehlt: '+rel)
 boost=SDK/'plugin_api/external/boost/include/boost/system'
 for name in ('error_code.hpp','detail/error_code.ipp'):
  header=boost/name
  check(header.is_file() and b'BOOST_ERROR_CODE_HEADER_ONLY' in header.read_bytes(),
        'Passender Boost.System-Header fehlt: '+str(header))
 print('Boost-Autolink deaktiviert; Boost.System Header-only; qsf_logic.lib eingebunden.',flush=True)
 # No modifications to the original SDK folder. PCH and linking use the installed retail template.
 for f in ('FleetData.h','DispatchController.h','HannoverFontData.h'):shutil.copyfile(R/f,g/f)
 # Inspect the user's exact SDK header. Enable the memory overload only if
 # its five-argument signature is present; older variants use native Delicious.
 fd=SDK/'plugin_api/external/librocket/include/Rocket/Core/FontDatabase.h'
 memory=0
 if fd.is_file():
  raw=fd.read_text(encoding='utf-8-sig',errors='replace')
  for signature in re.findall(r'LoadFontFace\s*\(([^;]*?)\)\s*;',raw,re.S):
   args=signature.split(',')
   if len(args)==5 and re.search(r'\bbyte\s*\*',args[0]) and 'Font::Style' in args[3] and 'Font::Weight' in args[4]:
    memory=1
   if len(args)==6 and 'FontProviderType' in args[0] and re.search(r'\bbyte\s*\*',args[1]) and 'Font::Style' in args[4] and 'Font::Weight' in args[5] and 'FreeType' in raw:
    memory=2
 (g/'HannoverFontMode.h').write_text('#pragma once\n#define HANNOVER_FONT_MEMORY '+str(memory)+'\n',encoding='ascii')
 print('Schrift: '+('HannoverUI eingebettet (SDK Memory-API)' if memory else 'Delicious (SDK Memory-API nicht erkannt)'),flush=True)
 api=(SDK/'plugin_api').as_posix()+'/';log=R/'0.80.0-Fix2-Alarmierung-Build.log'
 print('Buildordner:',folder,'\nProtokoll:',log,flush=True)
 subprocess.run([str(MS),str(proj),'/t:Rebuild','/p:Configuration=Retail','/p:Platform=x64','/p:PlatformToolset=v140','/p:WindowsTargetPlatformVersion=10.0.19041.0','/p:QsfDir='+api,'/p:EM5SdkDir='+api,'/p:TargetName='+PLUGIN,'/m','/v:minimal','/fl',f'/flp:logfile={log};verbosity=normal;encoding=UTF-8'],cwd=proj.parent,check=True)
 dll=folder/'bin/x64r'/f'{PLUGIN}.dll';check(dll.is_file() and b'CreatePluginInstance_hannover_dispatch' in dll.read_bytes(),'Plugin-Export fehlt.')
 return dll
def restore():
 closed();check(STATE.is_file(),'Kein Backup registriert.');s=json.loads(STATE.read_text());p=Path(s['project']);project=p/'project.json';dll=p/'x64'/f'{PLUGIN}.dll'
 check(project.is_file() and dll.is_file() and sha(dll)==s['dllhash'],'Plugin-Datei seit Installation geaendert. Kein automatischer Rollback.')
 obj=json.loads(project.read_text(encoding='utf-8-sig'));check(obj['Plugins'].get(PLUGIN)=='em5_game','Plugin-Registrierung geaendert.')
 # Remove only our own registration (other project or plugin changes are retained).
 del obj['Plugins'][PLUGIN];atomic(project,(json.dumps(obj,indent=4,ensure_ascii=False)+'\n').encode());dll.unlink();STATE.unlink()
 print('Alarmierung entfernt. Karte, Tore und hannover_bridge unveraendert.')
def main():
 if sys.argv[1:]==['--rollback']:return restore()
 closed();project=PROJECT/'project.json';pkg=PROJECT/'content/asset_package.bin';check(project.is_file() and pkg.is_file(),'Hannover Projekt nicht gefunden: '+str(PROJECT))
 obj=json.loads(project.read_text(encoding='utf-8-sig'));check(obj['Properties']['Name']=='emergency_hannover','Falsches Projekt.')
 check(sha(pkg) in SUPPORTED_REGISTRIES,'0.79.10 / 0.79.11 Kartenpatch muss zuerst installiert sein.')
 registry_before=sha(pkg)
 dll=PROJECT/'x64'/f'{PLUGIN}.dll';check(not STATE.exists() and not dll.exists() and PLUGIN not in obj['Plugins'],'Alarmierungsplugin bereits vorhanden. Erst Rollback ausfuehren.')
 check(obj['Plugins'].get('hannover_bridge')=='em5_game','Bestehende Bridge nicht registriert.')
 check(obj['Plugins'].get('hannover_gates')=='em5_game','Falttorsteuerung fehlt; zuerst 0.79.8 SDK-Test installieren.')
 new=build()
 closed();check(sha(pkg)==registry_before,'Kartenstand waehrend Build geaendert.')
 before=project.read_bytes();obj=json.loads(before.decode('utf-8-sig'));check(PLUGIN not in obj['Plugins'] and not dll.exists(),'Parallel installierte Alarmierung.')
 backup=Path.home()/'Documents'/('Hannover-Dispatch-080-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f'));backup.mkdir(parents=True)
 (backup/'project.before.json').write_bytes(before);obj['Plugins'][PLUGIN]='em5_game';STATE.parent.mkdir(parents=True,exist_ok=True)
 try:
  atomic(dll,new.read_bytes());check(sha(dll)==sha(new),'DLL Kopie stimmt nicht.')
  atomic(project,(json.dumps(obj,indent=4,ensure_ascii=False)+'\n').encode())
  atomic(STATE,json.dumps({'project':str(PROJECT),'dllhash':sha(dll),'backup':str(backup)}).encode())
 except BaseException:
  atomic(project,before);dll.unlink(missing_ok=True);STATE.unlink(missing_ok=True);raise
 print('Alarmierung 0.80.0 SDK-Test Fix2 installiert. Neues Spiel starten, neues Menue per Schaltflaeche aktivieren. F7: Standardmenue. Rollback jederzeit bei beendetem Spiel.')
if __name__=='__main__':
 try:main()
 except Exception as e:sys.exit('FEHLER: '+str(e))
