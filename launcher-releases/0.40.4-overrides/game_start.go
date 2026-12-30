package main

import (
	"encoding/json"
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"sync"
	"time"
)

// The engine resolves ../game.app.json relative to its working directory.
// Do not use the official launcher or any unverified editor switches here.
func directGameEntryPoint(game, project string) (string, string, error) {
	if !isProjectDir(project) || !strings.EqualFold(filepath.Base(project), "emergency_hannover") {
		return "", "", fmt.Errorf("Hannover-Projekt fehlt oder ist ungueltig")
	}
	expected := filepath.Join(game, "data", "emergency_hannover")
	a, ea := filepath.Abs(expected)
	b, eb := filepath.Abs(project)
	if ea != nil || eb != nil || !strings.EqualFold(a, b) {
		return "", "", fmt.Errorf("Hannover-Projekt liegt nicht im data-Ordner dieser Spielinstallation")
	}
	raw, err := os.ReadFile(filepath.Join(project, "project.json"))
	var projectDoc struct{ Properties struct{ Name string } }
	if err != nil || json.Unmarshal(raw, &projectDoc) != nil || !strings.EqualFold(projectDoc.Properties.Name, "emergency_hannover") {
		return "", "", fmt.Errorf("Hannover project.json fehlt oder Projektname stimmt nicht")
	}
	dir := filepath.Join(game, "bin", "x64r")
	exe := filepath.Join(dir, "emergency5.exe")
	for _, file := range []string{exe, filepath.Join(dir, "..", "game.app.json")} {
		if st, e := os.Stat(file); e != nil || !st.Mode().IsRegular() {
			return "", "", fmt.Errorf("Startdatei fehlt: %s", file)
		}
	}
	return exe, dir, nil
}

var gameProcessMu sync.Mutex
var gameProcessRunning bool

func startHannoverGame(game, project string) (string, error) {
	exe, dir, err := directGameEntryPoint(game, project)
	if err != nil {
		return "", err
	}
	gameProcessMu.Lock()
	if gameProcessRunning {
		gameProcessMu.Unlock()
		return "", fmt.Errorf("Hannover-Spielprozess laeuft bereits")
	}
	gameProcessRunning = true
	gameProcessMu.Unlock()
	var unlock func()
    resetRunning := func() { if unlock!=nil{unlock()}; gameProcessMu.Lock(); gameProcessRunning = false; gameProcessMu.Unlock() }
    unlock,err=acquireGameConfigLock(filepath.Join(dir,"..","game.app.json.eh-launcher.lock"))
    if err!=nil{resetRunning();return "",err}
    if err=ensureGameClosed();err!=nil{resetRunning();return "",err}
    restore,err:=prepareMenuConfig(filepath.Join(dir,"..","game.app.json"))
    if err!=nil{resetRunning();return "",fmt.Errorf("Menue-Direktstart: %w",err)}
    cmd := exec.Command(exe)
	cmd.Dir = dir
	logEvent("direct game: " + exe + " | cwd=" + dir + " | SkipStartMenu=true; em20years omitted (temporary freeplay trial)")
	if err = cmd.Start(); err != nil {
		restoreErr:=restore()
        resetRunning()
        if restoreErr!=nil{return "",fmt.Errorf("Direktstart fehlgeschlagen: %v; Wiederherstellung: %v",err,restoreErr)}
		return "", fmt.Errorf("Direktstart fehlgeschlagen: %w", err)
	}
	done := make(chan error, 1)
	go func() {
        e := cmd.Wait()
        if re:=restore();re!=nil{logEvent("game config restore failed: "+re.Error());if e==nil{e=re}}else{logEvent("game config restored")}
        resetRunning()
        logEvent(fmt.Sprintf("game exit: %v", e))
        done <- e
    }()
	select {
	case e := <-done:
		return "", fmt.Errorf("Spielprozess wurde sofort beendet (%v). Steam, Mod-Aktivierung und Spiel-Log pruefen", e)
	case <-time.After(4 * time.Second):
		return "Spiel gestartet: Freispiel-Test ohne EM20-Kampagnenprojekt. Hannover-Kartenstart noch manuell pruefen.", nil
	}
}

func isHannoverGameRunning()bool{gameProcessMu.Lock();defer gameProcessMu.Unlock();return gameProcessRunning}
