package main
import("archive/zip";"os";"path/filepath";"testing")
func TestVisual0793(t *testing.T){
 base:=t.TempDir();t.Setenv("LOCALAPPDATA",filepath.Join(base,"settings"))
 game:=filepath.Join(base,"game");project:=filepath.Join(game,"data","emergency_hannover")
 if e:=os.MkdirAll(filepath.Join(game,"bin"),0755);e!=nil{t.Fatal(e)}
 if e:=os.MkdirAll(filepath.Dir(project),0755);e!=nil{t.Fatal(e)}
 if e:=os.WriteFile(filepath.Join(game,"bin","em5_launcher.exe"),nil,0644);e!=nil{t.Fatal(e)}
 full,prior,fix,patch,inc:=os.Getenv("HANNOVER_FULL"),os.Getenv("HANNOVER_PRIOR"),os.Getenv("HANNOVER_FIX"),os.Getenv("HANNOVER_PATCH"),os.Getenv("HANNOVER_INC")
 for _,p:=range []string{full,prior}{if _,e:=installArchive(p,project,nil);e!=nil{t.Fatal(p,e)}}
 verify:=func(p string){
  if s,e:=patchReadiness(p,project);s!="ready"||e!=nil{t.Fatal("ready",s,e)}
  if _,e:=installArchive(p,project,nil);e!=nil{t.Fatal("patch",e)}
  z,e:=zip.OpenReader(p);if e!=nil{t.Fatal(e)}
  entries,_,e:=loadPatch(z);z.Close();if e!=nil{t.Fatal(e)}
  for _,x:=range entries{h,e:=patchChecksum(filepath.Join(project,filepath.FromSlash(x.Path)));if h!=x.New||e!=nil{t.Fatal(x.Path,h,e)}}
  if s,e:=patchReadiness(p,project);s!="installed"||e!=nil{t.Fatal("installed",s,e)}
 }
 verify(patch)
 if _,e:=rollbackLatest(project,nil);e!=nil{t.Fatal("rollback cumulative",e)}
 verify(fix)
 verify(inc)
 t.Log("Both paths to 0.79.3 verified; cumulative rollback succeeded")
}
