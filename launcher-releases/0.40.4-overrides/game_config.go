package main

import (
 "bytes"
 "encoding/json"
 "fmt"
 "io"
 "os"
 "path/filepath"
 "strings"
)

const menuBackupSuffix = ".eh-launcher-0404.bak"
const legacyMenuBackupSuffix = ".eh-launcher-0403.bak"

// Keep the 0.40.3 transformation exactly reproducible for interrupted launches.
func menuSkipConfig(original []byte) ([]byte,error) { return menuConfig(original,true) }
func legacyMenuSkipConfig(original []byte) ([]byte,error) { return menuConfig(original,false) }

// Skip the edition-selection screen and, for the freeplay trial, temporarily
// omit the EMERGENCY 20 campaign project. All other project tokens stay intact.
func menuConfig(original []byte, freeplay bool) ([]byte,error) {
 var doc map[string]json.RawMessage
 if err:=json.Unmarshal(bytes.TrimPrefix(original,[]byte{0xef,0xbb,0xbf}),&doc); err!=nil {return nil,err}
 var application map[string]json.RawMessage
 if err:=json.Unmarshal(doc["Application"],&application);err!=nil || application==nil {return nil,fmt.Errorf("Application-Konfiguration fehlt")}
 var class string
 if json.Unmarshal(application["ApplicationClassName"],&class)!=nil || class!="em5::Application" {return nil,fmt.Errorf("Unerwartete ApplicationClassName")}
 if freeplay {
  var projects, current string
  if json.Unmarshal(application["Projects"],&projects)!=nil || json.Unmarshal(application["CurrentProject"],&current)!=nil || current!="em5" {
   return nil,fmt.Errorf("Unerwartete Spielprojekt-Konfiguration; Direktstart abgebrochen")
  }
  var kept []string
  hasBase:=false
  for _,project:=range strings.Fields(projects) {
   if project=="em20years" {continue}
   if project=="em5" {hasBase=true}
   kept=append(kept,project)
  }
  if !hasBase {return nil,fmt.Errorf("EMERGENCY-5-Basisprojekt fehlt")}
  b,err:=json.Marshal(strings.Join(kept," "));if err!=nil{return nil,err}
  application["Projects"]=b
 }
 var parameters map[string]json.RawMessage
 if existing,ok:=application["Parameters"];ok {
  if err:=json.Unmarshal(existing,&parameters);err!=nil || parameters==nil {return nil,fmt.Errorf("Ungueltige Application.Parameters")}
 } else {parameters=map[string]json.RawMessage{}}
 parameters["SkipStartMenu"]=json.RawMessage(`"true"`)
 b,err:=json.Marshal(parameters);if err!=nil{return nil,err}; application["Parameters"]=b
 b,err=json.Marshal(application);if err!=nil{return nil,err};doc["Application"]=b
 b,err=json.MarshalIndent(doc,"","  ");if err!=nil{return nil,err};return append(b,'\n'),nil
}

func atomicGameConfig(path string,data []byte,mode os.FileMode) error {
 f,err:=os.CreateTemp(filepath.Dir(path),".eh-app-config-*.tmp");if err!=nil{return err}
 tmp:=f.Name();defer os.Remove(tmp)
 if err=f.Chmod(mode.Perm());err==nil{_,err=f.Write(data)}
 if err==nil{err=f.Sync()}
 closeErr:=f.Close();if err==nil{err=closeErr};if err!=nil{return err}
 return os.Rename(tmp,path)
}

// Called only when no game process is running. Existing backup is never overwritten.
func recoverMenuConfig(path string) error {
 // Never guess which original configuration is authoritative if both
 // generations have a pending backup.
 _,oldErr:=os.Stat(path+legacyMenuBackupSuffix)
 _,newErr:=os.Stat(path+menuBackupSuffix)
 if oldErr!=nil&&!os.IsNotExist(oldErr){return oldErr}
 if newErr!=nil&&!os.IsNotExist(newErr){return newErr}
 if oldErr==nil&&newErr==nil{return fmt.Errorf("Zwei Launcher-Sicherungen vorhanden; keine automatische Wiederherstellung")}
 if oldErr==nil{return recoverMenuConfigVersion(path,legacyMenuBackupSuffix,legacyMenuSkipConfig)}
 return recoverMenuConfigVersion(path,menuBackupSuffix,menuSkipConfig)
}

func recoverMenuConfigVersion(path,suffix string, patch func([]byte)([]byte,error)) error {
 backup:=path+suffix
 original,err:=os.ReadFile(backup)
 if os.IsNotExist(err){return nil};if err!=nil{return err}
 current,err:=os.ReadFile(path);if err!=nil{return err}
 if bytes.Equal(current,original){return os.Remove(backup)}
 patched,err:=patch(original);if err!=nil{return err}
 if !bytes.Equal(current,patched){return fmt.Errorf("Spielkonfiguration wurde ausserhalb des Launchers geaendert. Backup bleibt erhalten: %s",backup)}
 st,err:=os.Stat(backup);if err!=nil{return err}
 if err=atomicGameConfig(path,original,st.Mode());err!=nil{return err}
 return os.Remove(backup)
}

func prepareMenuConfig(path string) (func() error,error) {
 if err:=recoverMenuConfig(path);err!=nil{return nil,err}
 original,err:=os.ReadFile(path);if err!=nil{return nil,err}
 patched,err:=menuSkipConfig(original);if err!=nil{return nil,err}
 st,err:=os.Stat(path);if err!=nil{return nil,err}
 backup:=path+menuBackupSuffix
 f,err:=os.OpenFile(backup,os.O_WRONLY|os.O_CREATE|os.O_EXCL,st.Mode().Perm());if err!=nil{return nil,err}
 _,err=io.Copy(f,bytes.NewReader(original));if err==nil{err=f.Sync()};closeErr:=f.Close();if err==nil{err=closeErr}
 if err!=nil{_ = os.Remove(backup);return nil,err}
 // Compare prior bytes again before replacing.
 current,err:=os.ReadFile(path)
 if err!=nil||!bytes.Equal(current,original){_ = os.Remove(backup);return nil,fmt.Errorf("Spielkonfiguration wurde parallel geaendert")}
 if err=atomicGameConfig(path,patched,st.Mode());err!=nil{
  if re:=recoverMenuConfig(path);re!=nil{return nil,fmt.Errorf("Startkonfiguration: %v; Backup-Wiederherstellung: %v",err,re)}
  return nil,err
 }
 return func()error{return recoverMenuConfig(path)},nil
}
