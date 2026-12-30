package main
import("encoding/json";"os";"path/filepath";"testing";"bytes")
var cfgFixture=[]byte(`{"Format":{"Type":"Application","Version":"1"},"Application":{"ApplicationClassName":"em5::Application","CurrentProject":"em5","Projects":"qsf em5 em2016 em2017 em20years custom","Parameters":{"Other":17}}}`)
func TestMenuConfigTrialAndRecovery(t *testing.T){
 path:=filepath.Join(t.TempDir(),"game.app.json")
 if e:=os.WriteFile(path,cfgFixture,0600);e!=nil{t.Fatal(e)}
 restore,e:=prepareMenuConfig(path);if e!=nil{t.Fatal(e)}
 patched,e:=os.ReadFile(path);if e!=nil{t.Fatal(e)}
 var v struct{Application struct{CurrentProject string;Projects string;Parameters map[string]any}}
 if e=json.Unmarshal(patched,&v);e!=nil{t.Fatal(e)}
 if v.Application.CurrentProject!="em5"||v.Application.Projects!="qsf em5 em2016 em2017 custom"||v.Application.Parameters["SkipStartMenu"]!="true"||v.Application.Parameters["Other"]!=float64(17){t.Fatalf("%+v",v)}
 if e=restore();e!=nil{t.Fatal(e)}
 original,_:=os.ReadFile(path);if !bytes.Equal(original,cfgFixture){t.Fatal("not restored")}
 if _,e=os.Stat(path+menuBackupSuffix);!os.IsNotExist(e){t.Fatal("backup remains")}
}
func TestMenuRecoveryProtectsExternalEdit(t *testing.T){
 path:=filepath.Join(t.TempDir(),"game.app.json")
 if e:=os.WriteFile(path,cfgFixture,0600);e!=nil{t.Fatal(e)}
 restore,e:=prepareMenuConfig(path);if e!=nil{t.Fatal(e)}
 if e=os.WriteFile(path,[]byte("external edit"),0600);e!=nil{t.Fatal(e)}
 if e=restore();e==nil{t.Fatal("external edit overwritten")}
 current,_:=os.ReadFile(path);if string(current)!="external edit"{t.Fatal("external edit lost")}
 backup,_:=os.ReadFile(path+menuBackupSuffix);if !bytes.Equal(backup,cfgFixture){t.Fatal("backup lost")}
}
func TestMenuRecoveryAfterInterruptedLauncher(t *testing.T){
 path:=filepath.Join(t.TempDir(),"game.app.json")
 if e:=os.WriteFile(path,cfgFixture,0600);e!=nil{t.Fatal(e)}
 if _,e:=prepareMenuConfig(path);e!=nil{t.Fatal(e)}
 if e:=recoverMenuConfig(path);e!=nil{t.Fatal(e)}
 b,_:=os.ReadFile(path);if !bytes.Equal(b,cfgFixture){t.Fatal("not restored")}
}
func TestMenuConfigRejectsWrongApplication(t *testing.T){
 if _,e:=menuSkipConfig([]byte(`{"Application":{"ApplicationClassName":"editor"}}`));e==nil{t.Fatal("wrong app accepted")}
}

func TestMenuRecoveryLegacy0403(t *testing.T){
 path:=filepath.Join(t.TempDir(),"game.app.json")
 old,e:=legacyMenuSkipConfig(cfgFixture);if e!=nil{t.Fatal(e)}
 if e=os.WriteFile(path,old,0600);e!=nil{t.Fatal(e)}
 if e=os.WriteFile(path+legacyMenuBackupSuffix,cfgFixture,0600);e!=nil{t.Fatal(e)}
 restore,e:=prepareMenuConfig(path);if e!=nil{t.Fatal(e)}
 actual,_:=os.ReadFile(path)
 expected,_:=menuSkipConfig(cfgFixture)
 if !bytes.Equal(actual,expected){t.Fatal("new configuration not applied after legacy recovery")}
 if e=restore();e!=nil{t.Fatal(e)}
 actual,_=os.ReadFile(path)
 if !bytes.Equal(actual,cfgFixture){t.Fatal("legacy original not restored")}
}
func TestMenuRecoveryRejectsTwoBackups(t *testing.T){
 path:=filepath.Join(t.TempDir(),"game.app.json")
 for _,p:=range []string{path,path+legacyMenuBackupSuffix,path+menuBackupSuffix}{
  if e:=os.WriteFile(p,cfgFixture,0600);e!=nil{t.Fatal(e)}
 }
 if _,e:=prepareMenuConfig(path);e==nil{t.Fatal("ambiguous backups accepted")}
 for _,p:=range []string{path,path+legacyMenuBackupSuffix,path+menuBackupSuffix}{
  actual,e:=os.ReadFile(p);if e!=nil||!bytes.Equal(actual,cfgFixture){t.Fatal("file changed",p,e)}
 }
}
func TestMenuConfigMissingBaseProject(t *testing.T){
 if _,e:=menuSkipConfig([]byte(`{"Application":{"ApplicationClassName":"em5::Application","CurrentProject":"em5","Projects":"qsf em20years"}}`));e==nil{t.Fatal("invalid configuration accepted")}
}
func TestMenuConfigAlreadyFreeplay(t *testing.T){
 original:=[]byte(`{"Application":{"ApplicationClassName":"em5::Application","CurrentProject":"em5","Projects":"qsf em5 em2016 em2017"}}`)
 patched,e:=menuSkipConfig(original);if e!=nil{t.Fatal(e)}
 var v struct{Application struct{Projects string;Parameters map[string]string}}
 if e=json.Unmarshal(patched,&v);e!=nil{t.Fatal(e)}
 if v.Application.Projects!="qsf em5 em2016 em2017"||v.Application.Parameters["SkipStartMenu"]!="true"{t.Fatal("project configuration unexpectedly changed")}
}
