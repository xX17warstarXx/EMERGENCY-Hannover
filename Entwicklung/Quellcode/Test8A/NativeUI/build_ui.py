from pathlib import Path
import tempfile, shutil, subprocess, json, sys, os, re, hashlib
sdk=Path(os.environ.get('EMERGENCY_HANNOVER_SDK',r'E:\EMERGENCY-Entwicklung\emergency5_sdk'))
mod=Path(r'E:\Steam\steamapps\common\EMERGENCY 20\data\emergency_hannover')
ms=Path(os.environ.get('EMERGENCY_HANNOVER_MSBUILD',r'C:\Program Files\Microsoft Visual Studio\2022\Community\MSBuild\Current\Bin\MSBuild.exe'))
def edit(p,old,new):
    s=p.read_text(encoding='utf-8-sig')
    if s.count(old)!=1: raise ValueError(f'Andere SDK-Vorlage in {p}: {old}')
    p.write_text(s.replace(old,new),encoding='utf-8-sig')
def prepare(folder):
    g=folder/'game_plugin'
    src=g/'game_plugin'
    edit(src/'Main.cpp','CreatePluginInstance_game_plugin','CreatePluginInstance_hannover_bridge')
    p=src/'plugin/Plugin.cpp'
    s=p.read_text(encoding='utf-8-sig')
    for sig,body in [('bool Plugin::onStartup()', 'return ::start47();'),('void Plugin::onShutdown()', '::stop47();')]:
        match=re.search(re.escape(sig)+r'\s*\{[^{}]*\}',s)
        if not match: raise ValueError(sig)
        s=s.replace(match[0],sig+'\n\t{\n\t\t'+body+'\n\t}')
    p.write_text(s,encoding='utf-8-sig')
    edit(p,'namespace user','bool hannoverStart();\nvoid hannoverStop();\n#ifdef TRANSPARENT\n#undef TRANSPARENT\n#endif\n#ifdef min\n#undef min\n#endif\n#ifdef max\n#undef max\n#endif\n#include "Scan.h"\nnamespace user')
    proj=g/'game_plugin.vcxproj'
    edit(proj,'<Import Project="postbuildevent.props" />','')
    # Apply before PCH compilation as well as to the individual sources.
    xml=proj.read_text(encoding="utf-8-sig")
    for marker,addition in (("<PreprocessorDefinitions>","NOMINMAX;BOOST_ALL_NO_LIB;BOOST_ERROR_CODE_HEADER_ONLY;"),("<AdditionalDependencies>","RocketCore.lib;qsf_logic.lib;qsf_ai.lib;"),("<AdditionalIncludeDirectories>","$(QsfDir)external/librocket/include;"),("<AdditionalLibraryDirectories>","$(QsfDir)external/_windows_x64/librocket/lib;")):
        if xml.count(marker)!=2: raise ValueError("SDK-Projekt weicht ab: "+marker)
        xml=xml.replace(marker,marker+addition)
    proj.write_text(xml,encoding="utf-8-sig")
    tag=r'<ClCompile Include="game_plugin\plugin\Plugin.cpp" />'
    edit(proj,tag,tag+''' 
    <ClCompile Include="Bridge.cpp">
      <PrecompiledHeader>NotUsing</PrecompiledHeader>
      <TreatWarningAsError>false</TreatWarningAsError>
      <ExceptionHandling>Sync</ExceptionHandling>
    </ClCompile>''')
    shutil.copyfile(Path(__file__).with_name('Bridge.cpp'),g/'Bridge.cpp')
    shutil.copyfile(Path(__file__).with_name('BoostHandlers.h'),g/'BoostHandlers.h')
    shutil.copyfile(Path(__file__).with_name('Scan.h'),g/'Scan.h')
    shutil.copyfile(Path(__file__).with_name('Drive.h'),g/'Drive.h')
    shutil.copyfile(Path(__file__).with_name('Names.h'),g/'Names.h')
    shutil.copyfile(base/'HudTitle.h',g/'HudTitle.h')
    shutil.copyfile(base/'Fleet.h',g/'Fleet.h')
    shutil.copyfile(base/'StartupGuard.h',g/'StartupGuard.h')
    shutil.copyfile(base/'MapAudit8.h',g/'MapAudit8.h')
    shutil.copyfile(base/'RailSamples.h',g/'RailSamples.h')
    shutil.copyfile(base/'Station78.h',g/'Station78.h')
    return proj
base=Path(__file__).resolve().parent

def workspace(source,target):
    if target.exists():
        if not all((target/'Leitstelle'/f).read_bytes()==(base/f).read_bytes() for f in ('live.py','live.html')):raise FileExistsError(target)
        return
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        stage=Path(tmp)/'copy'
        shutil.copytree(source,stage,ignore=shutil.ignore_patterns('__pycache__'))
        ui=stage/'Leitstelle'
        (ui/'test_drive49.py').unlink(missing_ok=True)
        for f in ('live.py','live.html','test_clinic52.py','test_names50.py'):shutil.copyfile(base/f,ui/f)
        m=ui/'monitor.py'
        if 'LIVE.update_named(a,D.units)' not in m.read_text(encoding='utf-8-sig'):raise ValueError('Leitstelle 0.50.1 erforderlich')
        data=m.read_text(encoding="utf-8-sig")
        a=data.index("   if self.path=='/bridge/drive':")
        b=data.index("   if self.path in ('/bridge/telemetry'",a)
        data=data[:a]+"""   if urlparse(self.path).path in ('/bridge/drive','/movement/advance'):
    return self.send({'error':'Fahrbefehle gesperrt'},403)
   if urlparse(self.path).path=='/medical/assign':
    if self.headers.get('Host')!='127.0.0.1:8765' or self.headers.get('Origin')!='http://127.0.0.1:8765' or self.headers.get_content_type()!='application/json':raise ValueError('Lokale Leitstelle erforderlich')
""" +data[b:]
        data=data.replace("LIVE.update_named(a,D.units)","LIVE.receive(a,MED)")
        data=data.replace("    with LOCK:return self.send(LIVE.receive(a,MED) if self.path=='/bridge/telemetry' else LIVE.link(a,D.units))","""    with LOCK:
     reply=LIVE.receive(a,MED) if self.path=='/bridge/telemetry' else LIVE.link(a,D.units)
     if LIVE.changed:D.save(SAVE,DETAILS);LIVE.changed=False
     return self.send(reply)""")
        data=data.replace("    elif p.startswith('/medical/'):", "    elif p=='/medical/assign':r=LIVE.assign(a,MED)\n    elif p.startswith('/medical/'):")
        a=data.index("    elif p=='/movement/advance':")
        b=data.index("    elif p=='/doctor/request':",a)
        data=data[:a]+data[b:]
        m.write_text(data,encoding="utf-8")
        compile(m.read_bytes(),str(m),'exec')
        shutil.copyfile(base/'CHANGELOG-0.52.txt',stage/'CHANGELOG-0.52.txt')
        shutil.copyfile(base/'CHANGELOG-0.49.txt',stage/'CHANGELOG-0.49.txt')
        subprocess.run([sys.executable,'-B','-m','unittest','test_live48','test_clinic52','test_names50'],cwd=ui,check=True)
        stage.rename(target)
def install(root,dll):
    out=root/'x64/hannover_bridge.dll'
    previous=next((v for v in ('0.51','0.50.1') if ('START '+v+' PID').encode() in out.read_bytes()),None)
    if json.loads((root/'project.json').read_bytes())['Plugins']!={'hannover_bridge':'em5_game'} or not previous:raise ValueError('Installierte DLL 0.50.1 oder 0.51 erforderlich')
    backup=out.with_suffix('.dll.pre052')
    if backup.exists():raise FileExistsError(backup)
    target=base/'Arbeitsstand-0.52'
    workspace(base.parent/('Hannover-Plugin-'+previous)/('Arbeitsstand-'+previous),target)
    shutil.copyfile(out,backup)
    try:replace(out,dll)
    except Exception:
        backup.unlink()
        raise
    print('Installiert',out,'Start unter',target)
def replace(out,src):
    with tempfile.NamedTemporaryFile(dir=out.parent,delete=False) as t:
        temp=Path(t.name)
        t.write(src.read_bytes())
    try:
        if temp.read_bytes()!=src.read_bytes():raise IOError('Kopierfehler')
        os.replace(temp,out)
    finally:temp.unlink(missing_ok=True)

def restore(root):
    out=root/'x64/hannover_bridge.dll'
    backup=out.with_suffix('.dll.pre052')
    if not any(('START '+v+' PID').encode() in backup.read_bytes() for v in ('0.51','0.50.1')) or b'START 0.52 PID' not in out.read_bytes():raise ValueError('DLL-Version pruefen')
    shutil.copyfile(out,base/('Bridge050-'+os.urandom(4).hex()+'.bak'))
    replace(out,backup)
    backup.unlink()
    print('Vorherige DLL wiederhergestellt. Passenden alten Arbeitsstand verwenden.')
def detect_windows_sdk():
    root=Path(os.environ.get('ProgramFiles(x86)',r'C:\Program Files (x86)'))/'Windows Kits'/'10'/'Include'
    versions=[]
    if root.is_dir():
        versions=[p.name for p in root.iterdir() if p.is_dir() and re.fullmatch(r'10\.0\.\d+\.0', p.name) and (p/'um'/'Windows.h').is_file()]
    if not versions:
        raise RuntimeError('Kein Windows 10 SDK gefunden. Bitte Visual-Studio-Installer > Einzelne Komponenten > Windows 10 SDK installieren (bevorzugt 10.0.19041.0).')
    versions.sort(key=lambda s: [int(x) for x in s.split('.')])
    if '10.0.19041.0' in versions:
        chosen='10.0.19041.0'
    else:
        chosen=next((v for v in reversed(versions) if int(v.split('.')[2]) <= 22621), versions[-1])
    print('Gefundene Windows SDKs:', ', '.join(versions), flush=True)
    print('Verwendete SDK-Version:', chosen, flush=True)
    if int(chosen.split('.')[2]) >= 26100:
        print('HINWEIS: Windows SDK 26100 kann mit MSVC v140 wegen _mm_loadu_si64 inkompatibel sein. Windows 10 SDK 19041.0 empfohlen.', flush=True)
    return chosen

def summarize_msbuild_error(log, code):
    print('MSBuild Rueckgabecode:', code, flush=True)
    print('Vollstaendiges Protokoll:', log, flush=True)
    try:
        data=log.read_text(encoding='utf-8-sig',errors='replace')
    except OSError as exc:
        print('MSBuild-Protokoll nicht lesbar:', exc, flush=True)
        return
    matches=[line.strip() for line in data.splitlines() if re.search(r'(?i)\b(?:error|fatal error)\s+(?:C|MSB|LNK|RC)\d{4}\b',line)]
    if not matches:
        matches=[line.strip() for line in data.splitlines() if re.search(r'(?i)\b(?:error|fatal|failed)\b',line)]
    if not matches:
        matches=data.splitlines()[-25:]
    summary='\n'.join(matches[:25])+'\n'
    (base/'0.78-Compilerfehler.txt').write_text(summary,encoding='utf-8')
    print('--- ERSTE KOMPILERFEHLER ---', flush=True)
    print(summary, flush=True)
    print('--- ENDE DER FEHLER ---', flush=True)

def main():
    if sys.argv[1:]==['restore']: return restore(mod)
    folder=Path(tempfile.mkdtemp(prefix='H0783-',dir=sdk.parent))
    print('Buildordner',folder,flush=True)
    shutil.copytree(sdk/'sample_plugins/plugin_template',folder,dirs_exist_ok=True,ignore=shutil.ignore_patterns('tmp','bin','.vs','lib'))
    handler=sdk/'plugin_api/qsf/qsf/base/error/BoostAssertHandler.h'
    if not handler.is_file():raise FileNotFoundError(handler)
    for rel in ('qsf_ai/qsf_ai/worldModel/WorldModelManager.h','lib/x64r/qsf_ai.lib'):
        if not (sdk/'plugin_api'/rel).is_file():raise FileNotFoundError(sdk/'plugin_api'/rel)
    logic=sdk/'plugin_api/lib/x64r/qsf_logic.lib'
    if not logic.is_file():raise FileNotFoundError(logic)
    boost=sdk/'plugin_api/external/boost/include/boost/system'
    for name in ('error_code.hpp','detail/error_code.ipp'):
        header=boost/name
        if not header.is_file() or b'BOOST_ERROR_CODE_HEADER_ONLY' not in header.read_bytes():
            sys.exit('Boost.System Header fehlt oder passt nicht: '+str(header))
    for rel in ('external/librocket/include/Rocket/Core/ElementDocument.h','external/_windows_x64/librocket/lib/RocketCore.lib'):
        if not (sdk/'plugin_api'/rel).is_file():raise FileNotFoundError(rel)
    proj=prepare(folder)
    print('0.78.3 | Boost.System Header-only | qsf_logic.lib eingebunden',flush=True)
    platform_version=detect_windows_sdk()
    api=(sdk/'plugin_api').as_posix()+'/'
    log=base/'MSBuild-0783.log'
    try:
        subprocess.run([str(ms),str(proj),'/t:Rebuild','/p:Configuration=Retail','/p:Platform=x64','/p:PlatformToolset=v140','/p:WindowsTargetPlatformVersion='+platform_version,'/p:QsfDir='+api,'/p:EM5SdkDir='+api,'/p:TargetName=hannover_bridge','/m','/v:minimal','/fl',f'/flp:logfile={log};verbosity=normal;encoding=UTF-8'],check=True,cwd=proj.parent)
    except subprocess.CalledProcessError as e:
        summarize_msbuild_error(log,e.returncode)
        raise RuntimeError('Build fehlgeschlagen: Erste konkrete Compilerfehler oben und in 0.78-Compilerfehler.txt') from e
    dll=folder/'bin/x64r/hannover_bridge.dll'
    if b'CreatePluginInstance_hannover_bridge' not in dll.read_bytes(): raise ValueError('Plugin-Export fehlt')
    # Compile only. The CMD installer checks backups and deploys this DLL afterwards.
    output=base/'UI-compiled'/'hannover_bridge.dll'
    output.parent.mkdir(exist_ok=True)
    shutil.copyfile(dll,output)
    if b'CreatePluginInstance_hannover_bridge' not in output.read_bytes():raise ValueError('Export verification failed')
    print('UI compiled:', output, flush=True)
if __name__=='__main__':
    try: main()
    except (subprocess.CalledProcessError, RuntimeError) as e:
        sys.exit(str(e))
