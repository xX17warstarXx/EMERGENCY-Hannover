package main
import("archive/zip";"os";"path/filepath";"testing")
func TestVisual0792(t *testing.T){
 base:=t.TempDir();t.Setenv("LOCALAPPDATA",filepath.Join(base,"settings"))
 game:=filepath.Join(base,"game");project:=filepath.Join(game,"data","emergency_hannover")
 if e:=os.MkdirAll(filepath.Join(game,"bin"),0755);e!=nil{t.Fatal(e)}
 if e:=os.MkdirAll(filepath.Dir(project),0755);e!=nil{t.Fatal(e)}
 if e:=os.WriteFile(filepath.Join(game,"bin","em5_launcher.exe"),nil,0644);e!=nil{t.Fatal(e)}
 full,prior,patch:=os.Getenv("HANNOVER_FULL"),os.Getenv("HANNOVER_PRIOR"),os.Getenv("HANNOVER_PATCH")
 for _,p:=range []string{full,prior}{if _,e:=installArchive(p,project,nil);e!=nil{t.Fatal(p,e)}}
 paths:=[]string{"content/map/default/hannover.bin","content/texture/hannover/hannover_minimap.dds"}
 old:=map[string]string{}
 for _,p:=range paths{h,e:=patchChecksum(filepath.Join(project,filepath.FromSlash(p)));if e!=nil{t.Fatal(e)};old[p]=h}
 if s,e:=patchReadiness(patch,project);s!="ready"||e!=nil{t.Fatal("ready",s,e)}
 if _,e:=installArchive(patch,project,nil);e!=nil{t.Fatal("patch",e)}
 z,e:=zip.OpenReader(patch);if e!=nil{t.Fatal(e)}
 entries,_,e:=loadPatch(z);z.Close();if e!=nil{t.Fatal(e)}
 for _,x:=range entries{h,e:=patchChecksum(filepath.Join(project,filepath.FromSlash(x.Path)));if h!=x.New||e!=nil{t.Fatal(x.Path,h,e)}}
 for p,want:=range old{h,e:=patchChecksum(filepath.Join(project,filepath.FromSlash(p)));if h!=want||e!=nil{t.Fatal("regression",p,h,e)}}
 if s,e:=patchReadiness(patch,project);s!="installed"||e!=nil{t.Fatal("installed",s,e)}
 if _,e:=rollbackLatest(project,nil);e!=nil{t.Fatal("rollback",e)}
 for _,x:=range entries{h,e:=patchChecksum(filepath.Join(project,filepath.FromSlash(x.Path)));if h!=x.Old||e!=nil{t.Fatal(x.Path,h,e)}}
 t.Log("0.79.0 -> 0.79.1 -> 0.79.2 -> rollback: verified all three changes and both unchanged minimap targets")
}
