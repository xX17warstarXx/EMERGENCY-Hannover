package main
import("archive/zip";"encoding/json";"os";"path/filepath";"testing")
func TestMarks07910(t *testing.T){
 base:=t.TempDir();t.Setenv("LOCALAPPDATA",filepath.Join(base,"settings"))
 game:=filepath.Join(base,"game");project:=filepath.Join(game,"data","emergency_hannover")
 if e:=os.MkdirAll(filepath.Join(game,"bin"),0755);e!=nil{t.Fatal(e)}
 if e:=os.MkdirAll(filepath.Dir(project),0755);e!=nil{t.Fatal(e)}
 if e:=os.WriteFile(filepath.Join(game,"bin","em5_launcher.exe"),nil,0644);e!=nil{t.Fatal(e)}
 for _,key:=range []string{"HANNOVER_FULL","HANNOVER_PRIOR","HANNOVER_0793"}{
  p:=os.Getenv(key);if _,e:=installArchive(p,project,nil);e!=nil{t.Fatal(key,e)}
 }
 install:=func(p string,rollback bool){
  z,e:=zip.OpenReader(p);if e!=nil{t.Fatal(e)}
  entries,files,e:=loadPatch(z);if e!=nil{t.Fatal(e)}
  guardReader,e:=files["guards.json"].Open();if e!=nil{t.Fatal(e)}
  var guards map[string]string
  if e=json.NewDecoder(guardReader).Decode(&guards);e!=nil{t.Fatal(e)}
  guardReader.Close();z.Close()
  check:=func(new bool){
   for _,x:=range entries{
    want:=x.Old;if new{want=x.New}
    h,e:=patchChecksum(filepath.Join(project,filepath.FromSlash(x.Path)));if h!=want||e!=nil{t.Fatal(x.Path,h,want,e)}
   }
   for path,want:=range guards{
    h,e:=patchChecksum(filepath.Join(project,filepath.FromSlash(path)));if h!=want||e!=nil{t.Fatal("guard",path,h,want,e)}
   }
  }
  check(false)
  if s,e:=patchReadiness(p,project);s!="ready"||e!=nil{t.Fatal("ready",s,e)}
  if _,e:=installArchive(p,project,nil);e!=nil{t.Fatal("patch",e)}
  check(true)
  if s,e:=patchReadiness(p,project);s!="installed"||e!=nil{t.Fatal("installed",s,e)}
  if rollback{
   if _,e:=rollbackLatest(project,nil);e!=nil{t.Fatal("rollback",e)}
   check(false)
  }
 }
 install(os.Getenv("HANNOVER_0795"),false)
 install(os.Getenv("HANNOVER_0796"),false)
 install(os.Getenv("HANNOVER_0797"),false)
 install(os.Getenv("HANNOVER_0798"),false)
 install(os.Getenv("HANNOVER_0799"),false)
 install(os.Getenv("HANNOVER_07910"),true)
 t.Log("0.79.10 verified launcher installation, guard hashes and rollback")
}
