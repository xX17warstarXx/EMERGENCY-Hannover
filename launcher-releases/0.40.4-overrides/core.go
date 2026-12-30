package main

import (
	"archive/zip"
	"crypto/sha256"
	"embed"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net/http"
	"net/url"
	"os"
	"os/exec"
	"path/filepath"
	"regexp"
	"runtime"
	"sort"
	"strings"
	"time"
)

const appTitle = "EMERGENCY Hannover Launcher"
const launcherVersion = "0.40.4"

//go:embed versions.json
var versionFS embed.FS

type Settings struct {
	Game         string `json:"game"`
	Project      string `json:"project"`
	ManifestURL  string `json:"manifest_url"`
	UpdateFolder string `json:"update_folder,omitempty"`
}
type PatchEntry struct {
	Path  string `json:"path"`
	Old   string `json:"old"`
	New   string `json:"new"`
	Delta bool   `json:"delta,omitempty"`
}
type Backup struct {
	Created string       `json:"created"`
	Project string       `json:"project"`
	Source  string       `json:"source"`
	Files   []PatchEntry `json:"files"`
}
type Release struct {
	Version string `json:"version"`
	URL     string `json:"url"`
	SHA256  string `json:"sha256"`
	Size    int64  `json:"size"`
	Channel string `json:"channel,omitempty"`
}
type Overview struct {
	Game         string
	Project      string
	Version      string
	ProjectFound bool
	GameFound    bool
	BackupCount  int
	ManifestURL  string
}

func configDir() string {
	if base := os.Getenv("LOCALAPPDATA"); base != "" {
		return filepath.Join(base, "EMERGENCY-Hannover")
	}
	base, err := os.UserConfigDir()
	if err != nil {
		return filepath.Join(os.TempDir(), "EMERGENCY-Hannover")
	}
	return filepath.Join(base, "EMERGENCY-Hannover")
}
func readSettings() Settings {
	var s Settings
	data, err := os.ReadFile(filepath.Join(configDir(), "launcher.json"))
	if err == nil {
		_ = json.Unmarshal(data, &s)
	}
	if s.Project == "" {
		if b, err := os.ReadFile(filepath.Join(configDir(), "project.txt")); err == nil {
			s.Project = strings.TrimSpace(strings.TrimPrefix(string(b), "\uFEFF"))
		}
	}
	return s
}
func saveSettings(s Settings) error {
	if err := os.MkdirAll(configDir(), 0700); err != nil {
		return err
	}
	b, _ := json.MarshalIndent(s, "", "  ")
	if err := os.WriteFile(filepath.Join(configDir(), "launcher.json"), b, 0600); err != nil {
		return err
	}
	if s.Project != "" {
		return os.WriteFile(filepath.Join(configDir(), "project.txt"), []byte(s.Project+"\r\n"), 0600)
	}
	return nil
}

func steamPaths() []string {
	roots := []string{`E:\Steam`, `D:\Steam`, `C:\Steam`, `F:\Steam`, `C:\Program Files (x86)\Steam`, `C:\Program Files\Steam`}
	if p := os.Getenv("ProgramFiles(x86)"); p != "" {
		roots = append(roots, filepath.Join(p, "Steam"))
	}
	if p := os.Getenv("PROGRAMFILES"); p != "" {
		roots = append(roots, filepath.Join(p, "Steam"))
	}
	if runtime.GOOS == "windows" {
		for _, key := range []string{`HKCU\Software\Valve\Steam`, `HKLM\SOFTWARE\WOW6432Node\Valve\Steam`} {
			out, err := exec.Command("reg", "query", key).Output()
			if err == nil {
				for _, line := range strings.Split(string(out), "\n") {
					fields := strings.Fields(strings.TrimSpace(line))
					if len(fields) >= 3 && (strings.EqualFold(fields[0], "SteamPath") || strings.EqualFold(fields[0], "InstallPath")) {
						roots = append(roots, strings.Join(fields[2:], " "))
					}
				}
			}
		}
	}
	result := make([]string, 0)
	seen := map[string]bool{}
	add := func(p string) {
		p = filepath.Clean(p)
		if p == "." || seen[strings.ToLower(p)] {
			return
		}
		seen[strings.ToLower(p)] = true
		result = append(result, p)
	}
	for _, p := range roots {
		add(p)
	}
	vdf := regexp.MustCompile(`(?i)"path"\s+"([^"\r\n]+)"`)
	for _, root := range roots {
		b, err := os.ReadFile(filepath.Join(root, "steamapps", "libraryfolders.vdf"))
		if err != nil {
			continue
		}
		for _, m := range vdf.FindAllStringSubmatch(string(b), -1) {
			add(strings.ReplaceAll(m[1], `\\`, `\`))
		}
	}
	return result
}
func gameRootFromProject(proj string) string {
	if strings.EqualFold(filepath.Base(proj), "emergency_hannover") && strings.EqualFold(filepath.Base(filepath.Dir(proj)), "data") {
		return filepath.Dir(filepath.Dir(proj))
	}
	return ""
}
func isGameDir(dir string) bool {
	if dir == "" {
		return false
	}
	fi, err := os.Stat(filepath.Join(dir, "bin", "em5_launcher.exe"))
	return err == nil && !fi.IsDir()
}
func isProjectDir(dir string) bool {
	if dir == "" {
		return false
	}
	fi, err := os.Stat(filepath.Join(dir, "content", "asset_package.bin"))
	return err == nil && !fi.IsDir()
}
func detectPaths(s Settings) (game, project string) {
	candidates := []string{}
	if s.Game != "" {
		candidates = append(candidates, s.Game)
	}
	if s.Project != "" {
		if p := gameRootFromProject(s.Project); p != "" {
			candidates = append(candidates, p)
		}
	}
	candidates = append(candidates, `E:\Steam\steamapps\common\EMERGENCY 20`)
	for _, lib := range steamPaths() {
		candidates = append(candidates, filepath.Join(lib, "steamapps", "common", "EMERGENCY 20"))
	}
	for _, p := range candidates {
		if isGameDir(p) {
			game = p
			break
		}
	}
	// Keep user-installed project even if Steam was moved or a binary is missing.
	if isProjectDir(s.Project) {
		project = s.Project
	}
	if project == "" && game != "" {
		p := filepath.Join(game, "data", "emergency_hannover")
		if isProjectDir(p) {
			project = p
		}
	}
	if project == "" {
		for _, p := range candidates {
			candidate := filepath.Join(p, "data", "emergency_hannover")
			if isProjectDir(candidate) {
				project = candidate
				break
			}
		}
	}
	if game == "" && project != "" {
		game = gameRootFromProject(project)
	}
	return game, project
}
func checksum(path string) (string, error) {
	f, err := os.Open(path)
	if err != nil {
		return "", err
	}
	defer f.Close()
	h := sha256.New()
	if _, err = io.Copy(h, f); err != nil {
		return "", err
	}
	return hex.EncodeToString(h.Sum(nil)), nil
}
func validHex(s string) bool {
	if len(s) != 64 {
		return false
	}
	_, err := hex.DecodeString(s)
	return err == nil && s == strings.ToLower(s)
}
func safePath(p string) bool {
	if p == "" || strings.Contains(p, `\`) || strings.Contains(p, ":") || strings.HasPrefix(p, "/") || strings.Contains(p, "\x00") {
		return false
	}
	if !strings.HasPrefix(p, "content/") {
		return false
	}
	for _, seg := range strings.Split(p, "/") {
		if seg == "" || seg == "." || seg == ".." {
			return false
		}
	}
	return true
}
func safeProjectTarget(root, p string) error {
	if !safePath(p) {
		return fmt.Errorf("Unsicherer Zielpfad: %s", p)
	}
	current := root
	for _, seg := range strings.Split(p, "/") {
		current = filepath.Join(current, seg)
		fi, err := os.Lstat(current)
		if err == nil && fi.Mode()&os.ModeSymlink != 0 {
			return fmt.Errorf("Symbolischer Link nicht erlaubt: %s", current)
		}
		if err != nil && !errors.Is(err, os.ErrNotExist) {
			return err
		}
	}
	return nil
}
func loadPatch(z *zip.ReadCloser) ([]PatchEntry, map[string]*zip.File, error) {
	entries := map[string]*zip.File{}
	for _, f := range z.File {
		if strings.Contains(f.Name, `\`) || strings.Contains(f.Name, ":") || strings.HasPrefix(f.Name, "/") {
			return nil, nil, fmt.Errorf("Unsicherer Archivpfad: %s", f.Name)
		}
		if _, ok := entries[f.Name]; ok {
			return nil, nil, fmt.Errorf("Doppelter ZIP-Eintrag: %s", f.Name)
		}
		if f.Mode()&os.ModeSymlink != 0 {
			return nil, nil, fmt.Errorf("Symbolische ZIP-Links nicht erlaubt")
		}
		entries[f.Name] = f
	}
	mf := entries["manifest.json"]
	if mf == nil {
		return nil, nil, fmt.Errorf("Kein kompatibles Patch-Manifest: manifest.json fehlt")
	}
	if mf.UncompressedSize64 > 65536 {
		return nil, nil, fmt.Errorf("Manifest zu gross")
	}
	r, err := mf.Open()
	if err != nil {
		return nil, nil, err
	}
	data, err := io.ReadAll(io.LimitReader(r, 65537))
	r.Close()
	if err != nil {
		return nil, nil, err
	}
	var list []PatchEntry
	if err = json.Unmarshal(data, &list); err != nil {
		return nil, nil, fmt.Errorf("Kein Hannover-Patchmanifest: %w", err)
	}
	if len(list) == 0 || len(list) > 300 {
		return nil, nil, fmt.Errorf("Patch-Dateiliste leer oder zu gross")
	}
	seen := map[string]bool{}
	for _, entry := range list {
		if !safePath(entry.Path) || (entry.Old != "absent" && !validHex(entry.Old)) || !validHex(entry.New) {
			return nil, nil, fmt.Errorf("Ungueltiger Manifesteintrag: %s", entry.Path)
		}
		if entry.Delta && entry.Old == "absent" {
			return nil, nil, fmt.Errorf("Delta ohne Ausgangsdatei")
		}
		if seen[strings.ToLower(entry.Path)] {
			return nil, nil, fmt.Errorf("Doppelter Dateiname: %s", entry.Path)
		}
		seen[strings.ToLower(entry.Path)] = true
		zf := entries["payload/"+entry.Path]
		if zf == nil || zf.FileInfo().IsDir() {
			return nil, nil, fmt.Errorf("Payload fehlt: %s", entry.Path)
		}
		if zf.UncompressedSize64 > 2*1024*1024*1024 {
			return nil, nil, fmt.Errorf("Payload zu gross")
		}
	}
	return list, entries, nil
}
func copyAndCheck(from, to, expected string) error {
	src, err := os.Open(from)
	if err != nil {
		return err
	}
	defer src.Close()
	if err = os.MkdirAll(filepath.Dir(to), 0755); err != nil {
		return err
	}
	target, err := os.OpenFile(to, os.O_CREATE|os.O_WRONLY|os.O_TRUNC, 0644)
	if err != nil {
		return err
	}
	h := sha256.New()
	_, err = io.Copy(io.MultiWriter(target, h), src)
	cerr := target.Close()
	if err != nil {
		return err
	}
	if cerr != nil {
		return cerr
	}
	if fmt.Sprintf("%x", h.Sum(nil)) != expected {
		return fmt.Errorf("Dateihash stimmt nicht: %s", from)
	}
	return nil
}
func stageArchive(zf *zip.File, target, expected string) error {
	r, err := zf.Open()
	if err != nil {
		return err
	}
	defer r.Close()
	if err = os.MkdirAll(filepath.Dir(target), 0755); err != nil {
		return err
	}
	w, err := os.OpenFile(target, os.O_CREATE|os.O_WRONLY|os.O_TRUNC, 0644)
	if err != nil {
		return err
	}
	h := sha256.New()
	n, err := io.Copy(io.MultiWriter(w, h), io.LimitReader(r, 2*1024*1024*1024+1))
	cerr := w.Close()
	if err != nil {
		return err
	}
	if cerr != nil {
		return cerr
	}
	if n > 2*1024*1024*1024 || fmt.Sprintf("%x", h.Sum(nil)) != expected {
		return fmt.Errorf("Paketinhalt stimmt nicht: %s", zf.Name)
	}
	return nil
}
func installPatch(zipPath, project string, notify func(string)) (string, error) {
	if !isProjectDir(project) {
		return "", fmt.Errorf("Projekt nicht gefunden. Bitte EMERGENCY Hannover zuerst installieren")
	}
	z, err := zip.OpenReader(zipPath)
	if err != nil {
		return "", err
	}
	defer z.Close()
	list, entries, err := loadPatch(z)
	if err != nil {
		return "", err
	}
	allNew := true
	allOld := true
	for _, item := range list {
		if err = safeProjectTarget(project, item.Path); err != nil {
			return "", err
		}
		hash, err := patchChecksum(filepath.Join(project, filepath.FromSlash(item.Path)))
		if err != nil {
			return "", fmt.Errorf("Projektdatei fehlt: %s", item.Path)
		}
		if hash != item.Old {
			allOld = false
		}
		if hash != item.New {
			allNew = false
		}
	}
	if allNew {
		return "Update ist bereits installiert. Keine Aenderung.", nil
	}
	if !allOld {
		return "", fmt.Errorf("Projektstand stimmt nicht mit diesem Update ueberein. Keine Datei veraendert. Bitte richtige Update-Reihenfolge pruefen")
	}
	if err = verifyPatchGuards(entries, project); err != nil {
		return "", err
	}
	stage, err := os.MkdirTemp(project, ".hannover-stage-")
	if err != nil {
		return "", err
	}
	defer os.RemoveAll(stage)
	for _, item := range list {
		if notify != nil {
			notify("Pruefe Paket: " + filepath.Base(item.Path))
		}
		if item.Delta {
			err = stageDelta(entries["payload/"+item.Path], filepath.Join(project, filepath.FromSlash(item.Path)), filepath.Join(stage, filepath.FromSlash(item.Path)), item.New)
		} else {
			err = stageArchive(entries["payload/"+item.Path], filepath.Join(stage, filepath.FromSlash(item.Path)), item.New)
		}
		if err != nil {
			return "", err
		}
	}
	backupDir := filepath.Join(configDir(), "backups", time.Now().Format("20060102-150405.000000000"))
	if err = os.MkdirAll(backupDir, 0700); err != nil {
		return "", err
	}
	for _, item := range list {
		if item.Old == "absent" {
			continue
		}
		if err = copyAndCheck(filepath.Join(project, filepath.FromSlash(item.Path)), filepath.Join(backupDir, filepath.FromSlash(item.Path)), item.Old); err != nil {
			return "", fmt.Errorf("Backup fehlgeschlagen: %w", err)
		}
	}
	backup := Backup{Created: time.Now().Format(time.RFC3339), Project: project, Source: filepath.Base(zipPath), Files: list}
	b, _ := json.MarshalIndent(backup, "", "  ")
	if err = os.WriteFile(filepath.Join(backupDir, "backup.json"), b, 0600); err != nil {
		return "", err
	}
	installed := []PatchEntry{}
	for _, item := range list {
		target := filepath.Join(project, filepath.FromSlash(item.Path))
		// Staged file is on the same volume; atomic replacement via os.Rename on Windows.
		if notify != nil {
			notify("Installiere: " + filepath.Base(item.Path))
		}
		if err = os.MkdirAll(filepath.Dir(target), 0755); err != nil {
			break
		}
		if hash, e := patchChecksum(target); e != nil || hash != item.Old {
			err = fmt.Errorf("Projektdatei waehrend Installation geaendert: %s", item.Path)
			break
		}
		if err = os.Rename(filepath.Join(stage, filepath.FromSlash(item.Path)), target); err != nil {
			break
		}
		installed = append(installed, item)
		var hash string
		hash, err = checksum(target)
		if err != nil || hash != item.New {
			if err == nil {
				err = fmt.Errorf("Installationspruefsumme falsch")
			}
			break
		}
	}
	if err != nil {
		for _, item := range installed {
			src := filepath.Join(backupDir, filepath.FromSlash(item.Path))
			dst := filepath.Join(project, filepath.FromSlash(item.Path))
			if item.Old == "absent" {
				_ = os.Remove(dst)
			} else {
				_ = copyAndCheck(src, dst, item.Old)
			}
		}
		return "", fmt.Errorf("Installation abgebrochen, automatische Wiederherstellung versucht: %w", err)
	}
	return fmt.Sprintf("Update installiert. Backup: %s", backupDir), nil
}
func listBackups(project string) ([]string, error) {
	root := filepath.Join(configDir(), "backups")
	ents, err := os.ReadDir(root)
	if errors.Is(err, os.ErrNotExist) {
		return nil, nil
	}
	if err != nil {
		return nil, err
	}
	var folders []string
	for _, e := range ents {
		if !e.IsDir() {
			continue
		}
		folder := filepath.Join(root, e.Name())
		var b Backup
		raw, err := os.ReadFile(filepath.Join(folder, "backup.json"))
		if err == nil && json.Unmarshal(raw, &b) == nil && strings.EqualFold(filepath.Clean(b.Project), filepath.Clean(project)) {
			folders = append(folders, folder)
		}
	}
	sort.Sort(sort.Reverse(sort.StringSlice(folders)))
	return folders, nil
}
func rollbackLatest(project string, notify func(string)) (string, error) {
	folders, err := listBackups(project)
	if err != nil {
		return "", err
	}
	full := fullBackups(project)
	if len(folders) == 0 || (len(full) > 0 && strings.TrimPrefix(filepath.Base(full[len(full)-1]), ".hannover-full-backup-") > filepath.Base(folders[0])) {
		return rollbackFull(project, notify)
	}
	var b Backup
	data, err := os.ReadFile(filepath.Join(folders[0], "backup.json"))
	if err != nil {
		return "", err
	}
	if err = json.Unmarshal(data, &b); err != nil {
		return "", err
	}
	if len(b.Files) == 0 {
		return "", fmt.Errorf("Backup unvollstaendig")
	}
	for _, item := range b.Files {
		if err = safeProjectTarget(project, item.Path); err != nil {
			return "", err
		}
		orig := filepath.Join(folders[0], filepath.FromSlash(item.Path))
		dst := filepath.Join(project, filepath.FromSlash(item.Path))
		h, e := patchChecksum(orig)
		if e != nil || h != item.Old {
			return "", fmt.Errorf("Backup fehlerhaft: %s", item.Path)
		}
		h, e = checksum(dst)
		if e != nil || h != item.New {
			return "", fmt.Errorf("Projekt wurde seit dem Update veraendert. Rollback sicherheitshalber verweigert: %s", item.Path)
		}
	}
	stage, err := os.MkdirTemp(project, ".hannover-rollback-")
	if err != nil {
		return "", err
	}
	defer os.RemoveAll(stage)
	for _, item := range b.Files {
		if item.Old == "absent" {
			continue
		}
		if err = copyAndCheck(filepath.Join(folders[0], filepath.FromSlash(item.Path)), filepath.Join(stage, filepath.FromSlash(item.Path)), item.Old); err != nil {
			return "", err
		}
	}
	for _, item := range b.Files {
		if notify != nil {
			notify("Rollback: " + filepath.Base(item.Path))
		}
		dst := filepath.Join(project, filepath.FromSlash(item.Path))
		if item.Old == "absent" {
			err = os.Remove(dst)
		} else {
			err = os.Rename(filepath.Join(stage, filepath.FromSlash(item.Path)), dst)
		}
		if err != nil {
			return "", fmt.Errorf("Rollback unvollstaendig: %w", err)
		}
	}
	// Retain original backup until user removes it; subsequent rollback is denied by hash check.
	return "Wiederherstellung abgeschlossen. Sicherung bleibt erhalten.", nil
}
func identifyVersion(project string) (string, error) {
	if !isProjectDir(project) {
		return "Nicht installiert", nil
	}
	b, err := versionFS.ReadFile("versions.json")
	if err != nil {
		return "", err
	}
	var hashes map[string]map[string]string
	if err = json.Unmarshal(b, &hashes); err != nil {
		return "", err
	}
	h, err := checksum(filepath.Join(project, "content", "asset_package.bin"))
	if err != nil {
		return "", err
	}
	keys := make([]string, 0, len(hashes))
	for k := range hashes {
		keys = append(keys, k)
	}
	sort.Slice(keys, func(i, j int) bool { return versionLess(keys[j], keys[i]) })
	for _, ver := range keys {
		if hashes[ver]["content/asset_package.bin"] == h {
			for path, expected := range hashes[ver] {
				check, err := checksum(filepath.Join(project, filepath.FromSlash(path)))
				if err != nil || check != expected {
					return "Projektstand " + ver + " (Datei abweichend)", nil
				}
			}
			return ver, nil
		}
	}
	return "Unbekannter Projektstand", nil
}
func versionLess(a, b string) bool {
	var x, y [4]int
	fmt.Sscanf(a, "%d.%d.%d.%d", &x[0], &x[1], &x[2], &x[3])
	fmt.Sscanf(b, "%d.%d.%d.%d", &y[0], &y[1], &y[2], &y[3])
	for i := 0; i < 4; i++ {
		if x[i] != y[i] {
			return x[i] < y[i]
		}
	}
	return false
}
func overview() Overview {
	s := readSettings()
	game, project := detectPaths(s)
	if project != "" && (s.Project != project || s.Game != game) {
		s.Project = project
		s.Game = game
		_ = saveSettings(s)
	}
	v := "Nicht installiert"
	if project != "" {
		v, _ = identifyVersion(project)
	}
	bs, _ := listBackups(project)
	return Overview{Game: game, Project: project, Version: v, GameFound: isGameDir(game), ProjectFound: isProjectDir(project), BackupCount: len(bs) + fullBackupCount(project), ManifestURL: s.ManifestURL}
}
func httpsOnlyClient(timeout time.Duration) *http.Client {
	return &http.Client{Timeout: timeout, CheckRedirect: func(req *http.Request, via []*http.Request) error {
		if req.URL.Scheme != "https" {
			return fmt.Errorf("Unsichere Weiterleitung nach %s", req.URL.Scheme)
		}
		if len(via) > 7 {
			return fmt.Errorf("Zu viele Weiterleitungen")
		}
		return nil
	}}
}

func secureURL(raw string) bool {
	u, e := url.Parse(raw)
	return e == nil && u.Scheme == "https" && u.Host != "" && u.User == nil
}

func fetchRelease(url string) (Release, error) {
	if !secureURL(url) {
		return Release{}, fmt.Errorf("Nur HTTPS-Manifestadressen erlaubt")
	}
	c := httpsOnlyClient(20 * time.Second)
	r, err := c.Get(url)
	if err != nil {
		return Release{}, err
	}
	defer r.Body.Close()
	if r.StatusCode != 200 {
		return Release{}, fmt.Errorf("Manifest HTTP %d", r.StatusCode)
	}
	var v Release
	if err = json.NewDecoder(io.LimitReader(r.Body, 32768)).Decode(&v); err != nil {
		return Release{}, err
	}
	if v.Version == "" || !validHex(v.SHA256) || !secureURL(v.URL) {
		return Release{}, fmt.Errorf("Ungueltiges Release-Manifest")
	}
	return v, nil
}
func downloadRelease(rel Release, notify func(string)) (string, error) {
	c := httpsOnlyClient(20 * time.Minute)
	r, err := c.Get(rel.URL)
	if err != nil {
		return "", err
	}
	defer r.Body.Close()
	if r.StatusCode != 200 {
		return "", fmt.Errorf("Download HTTP %d", r.StatusCode)
	}
	tmp, err := os.CreateTemp("", "hannover-update-*.zip")
	if err != nil {
		return "", err
	}
	defer tmp.Close()
	h := sha256.New()
	n, err := io.Copy(io.MultiWriter(h, tmp), io.LimitReader(r.Body, 2*1024*1024*1024+1))
	if err != nil {
		return "", err
	}
	if n > 2*1024*1024*1024 || fmt.Sprintf("%x", h.Sum(nil)) != rel.SHA256 {
		return "", fmt.Errorf("Release-Paketpruefsumme falsch")
	}
	if rel.Size > 0 && n != rel.Size {
		return "", fmt.Errorf("Release-Groesse falsch")
	}
	if notify != nil {
		notify(fmt.Sprintf("Download geprueft: %.1f MB", float64(n)/1048576))
	}
	return tmp.Name(), nil
}
