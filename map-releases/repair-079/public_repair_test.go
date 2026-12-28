// Copied into the published Launcher 0.40.2 source for integration testing.
package main

import (
    "archive/zip"
    "encoding/json"
    "io"
    "os"
    "path/filepath"
    "strings"
    "testing"
)

func TestPublicRepair(t *testing.T) {
    stable, full := os.Getenv("HANNOVER_STABLE"), os.Getenv("HANNOVER_FULL")
    if stable == "" || full == "" { t.Fatal("missing integration fixtures") }
    game := t.TempDir()
    if err := os.MkdirAll(filepath.Join(game,"bin"),0755); err != nil { t.Fatal(err) }
    if err := os.WriteFile(filepath.Join(game,"bin","em5_launcher.exe"),nil,0600); err != nil { t.Fatal(err) }
    project := filepath.Join(game,"data","emergency_hannover")
    if err := os.MkdirAll(filepath.Dir(project),0755); err != nil { t.Fatal(err) }
    if _, err := installArchive(stable,project,nil); err != nil { t.Fatal(err) }
    if v,err := identifyVersion(project); err != nil || v!="0.71" { t.Fatalf("stable: %s %v",v,err) }
    marker := filepath.Join(project,"content","editor-note.txt")
    if err := os.WriteFile(marker,[]byte("preserve in backup"),0600); err != nil { t.Fatal(err) }
    if _, err := installArchive(full,project,nil); err != nil { t.Fatal(err) }
    if v,err := identifyVersion(project); err != nil || v!="0.79.0" { t.Fatalf("full: %s %v",v,err) }
    z,err := zip.OpenReader(full); if err != nil { t.Fatal(err) }; defer z.Close()
    var hashes map[string]string
    for _,f := range z.File {
        if f.Name=="SHA256.json" {
            r,e:=f.Open(); if e!=nil { t.Fatal(e) }; b,e:=io.ReadAll(r); r.Close(); if e!=nil {t.Fatal(e)}
            if e=json.Unmarshal(b,&hashes); e!=nil {t.Fatal(e)}
        }
    }
    if len(hashes)<290 { t.Fatalf("incomplete hash list: %d",len(hashes)) }
    for p,want:=range hashes {
        got,e:=checksum(filepath.Join(project,filepath.FromSlash(strings.TrimPrefix(p,"emergency_hannover/"))))
        if e!=nil || got!=want { t.Fatalf("%s: %s %v",p,got,e) }
    }
    if _,err:=rollbackFull(project,nil);err!=nil {t.Fatal(err)}
    if b,err:=os.ReadFile(marker);err!=nil || string(b)!="preserve in backup" {t.Fatalf("backup lost local edit: %q %v",b,err)}
    if v,err := identifyVersion(project); err != nil || v!="0.71" { t.Fatalf("rollback: %s %v",v,err) }
    freshGame:=t.TempDir()
    os.MkdirAll(filepath.Join(freshGame,"bin"),0755); os.WriteFile(filepath.Join(freshGame,"bin","em5_launcher.exe"),nil,0600)
    os.MkdirAll(filepath.Join(freshGame,"data"),0755)
    fresh:=filepath.Join(freshGame,"data","emergency_hannover")
    if _,err:=installArchive(full,fresh,nil);err!=nil {t.Fatal(err)}
    if v,err:=identifyVersion(fresh);err!=nil || v!="0.79.0" {t.Fatalf("fresh: %s %v",v,err)}
}
