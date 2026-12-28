package main
import("archive/zip";"os";"path/filepath";"testing")
func TestVisual0791(t *testing.T){
 base:=t.TempDir();t.Setenv("LOCALAPPDATA",filepath.Join(base,"settings"))
 game:=filepath.Join(base,"game");project:=filepath.Join(game,"data","emergency_hannover")
 if e:=os.MkdirAll(filepath.Join(game,"bin"),0755);e!=nil{t.Fatal(e)}
 if e:=os.MkdirAll(filepath.Dir(project),0755);e!=nil{t.Fatal(e)}
 if e:=os.WriteFile(filepath.Join(game,"bin","em5_launcher.exe"),nil,0644);e!=nil{t.Fatal(e)}
 full:=os.Getenv("HANNOVER_FULL");patch:=os.Getenv("HANNOVER_PATCH")
 if _,e:=installArchive(full,project,nil);e!=nil{t.Fatal("full",e)}
 if s,e:=patchReadiness(patch,project);s!="ready"||e!=nil{t.Fatal("ready",s,e)}
 if _,e:=installArchive(patch,project,nil);e!=nil{t.Fatal("patch",e)}
 z,e:=zip.OpenReader(patch);if e!=nil{t.Fatal(e)}
 entries,_,e:=loadPatch(z);z.Close();if e!=nil{t.Fatal(e)}
 for _,x:=range entries{h,e:=patchChecksum(filepath.Join(project,filepath.FromSlash(x.Path)));if h!=x.New||e!=nil{t.Fatal(x.Path,h,e)}}
 if s,e:=patchReadiness(patch,project);s!="installed"||e!=nil{t.Fatal("installed",s,e)}
 if _,e:=rollbackLatest(project,nil);e!=nil{t.Fatal("rollback",e)}
 for _,x:=range entries{h,e:=patchChecksum(filepath.Join(project,filepath.FromSlash(x.Path)));if h!=x.Old||e!=nil{t.Fatal(x.Path,h,e)}}
 t.Log("Full 0.79.0 -> 0.79.1 delta -> rollback: verified five files")
}
