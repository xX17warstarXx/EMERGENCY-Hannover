LAUNCHER 0.40.4 — FREISPIEL-DIREKTSTART / TEST
30.12.2026: 0.40.3 hat den Original-Launcher erfolgreich uebersprungen,
aber nur die EM20-Kampagne angezeigt. Diese Testversion setzt weiterhin
SkipStartMenu=true und entfernt ausschliesslich den Projektnamen em20years
voruebergehend aus Application.Projects. Andere Projekte bleiben erhalten.
Der Freispielmodus ist damit noch nicht im Spiel bestaetigt.
Das Original wird bytegenau bei Spielende wiederhergestellt.
Alte 0.40.3-Sicherungen werden vor dem Start sicher wiederhergestellt,
sofern keine fremden Aenderungen vorliegen. Neue Sicherung: .eh-launcher-0404.bak.
Launcher waehrend des Spiels offen lassen. Spiel und alten Launcher vor Installation beenden.
Test: HANNOVER STARTEN, Spielen > Freies Spiel, Hannover-Karte waehlen,
Stabilitaet pruefen und Spiel normal beenden. Im launcher.log muss
"game config restored" stehen. Keine Karten- oder Fahrzeugdateien geaendert.
Kein automatischer Kartenstart; kein produktiver Release.

LAUNCHER 0.40.3 — MENUE-DIREKTSTART / TEST
30.12.2026: Die Projektleitung bestaetigte den manuellen SkipStartMenu-Test.
Beim Start wird ausschließlich Application.Parameters.SkipStartMenu der lokalen
game.app.json voruebergehend auf "true" gesetzt. Originalkonfiguration wird
bei Spielende bytegenau wiederhergestellt. Launcher bis zum Spielende offen lassen.
Nach erzwungenem Launcher-Abbruch: Spiel schliessen, erneut starten; der
Launcher stellt eine unveraenderte Testkonfiguration aus der .eh-launcher-0403.bak
wieder her. Bei fremden Aenderungen bleibt die Sicherung erhalten.
Kartenstart erfolgt noch manuell. Keine Mod-Aktivierung oder Kartenupdates geaendert.
0.40.3 teilweise im Spiel abgenommen; Freispiel fehlte.

LAUNCHER 0.40.2 – FRW5 KARTENPATCH
Kartenupdate 0.79.0: Nur auf dem verifizierten Export vom 27.12.2026 21:52 installierbar. Bei abweichendem Stand keine Dateien überschrieben. Spiel und Editor schließen, dann Update-Center > ONLINE INSTALLIEREN.

LAUNCHER 0.40.1 – GITHUB ONLINE-UPDATES
Ab dieser Version prueft der Launcher beim Start die separate launcher-manifest.json
auf GitHub und bietet neuere Releases zur bestaetigten Installation an.
Einmalig dieses Paket installieren; Version 0.40.0 unterstuetzt nur lokale
Launcher-ZIPs. Kartenupdates und deren manifest.json bleiben getrennt.
Manuell: Updates -> LAUNCHER-UPDATE AUF GITHUB PRUEFEN.
ZIP-Groesse, SHA256, interne EXE-Pruefsumme, Version und PE-Architektur
werden vor dem Austausch kontrolliert; alte EXE wird gesichert.

EMERGENCY HANNOVER – LAUNCHER 0.40.0 | TESTVERSION
=================================================
Installation: Alte Launcher-Version schliessen, ZIP vollstaendig entpacken,
Launcher-installieren.cmd starten. Oder das Windows-ZIP im bisherigen Update-
Suchordner belassen, 0.38.1 starten und Self-Update bestaetigen.
Installation aendert keine Karten-, Fahrzeug- oder Original-Spieldateien.

DIREKTSTART
- Steam starten und sicherstellen, dass im originalen Modifikationen-Dialog
  Hannover bereits aktiviert wurde. Andere Mods nach Bedarf deaktivieren.
- Launcher -> HANNOVER STARTEN. Startet direkt bin\x64r\emergency5.exe mit
  genau diesem Arbeitsverzeichnis. Kein em5_launcher.exe, keine Editor-Args.
- Der Launcher prueft vorher die Projektstruktur und beide Startdateien.
- Gespeicherte Mod-Auswahl wird nicht ueberschrieben. Ob Hannover erfolgreich
  geladen wird und Steam den direkten Aufruf akzeptiert, muss der Ingame-Test
  zeigen. Falls nur Basisspiel startet: einmal Hannover im originalen
  Modifikationen-Dialog aktivieren, Spiel schliessen, Direktstart erneut testen.
- WORLD BUILDER bleibt ein separater Entwicklungsbutton und verwendet wie
  vorher die Editor-Vorauswahl und den Original-Launcher.
- Log: %LOCALAPPDATA%\EMERGENCY-Hannover\launcher.log

MENUEBILD
- Eigenes generiertes Hannover-Skyline-Motiv (Neues Rathaus am Maschteich)
  ist im Launcher eingebettet; JPEG liegt auch separat in diesem Paket.
- Das Hauptmenue IM SPIEL ist noch nicht gepatcht: der aktuelle Kartenexport
  enthaelt keine originalen Hauptmenue-GUI-Definitionen.
- Auf START -> MENÜBILD / DIAGNOSE klicken. Das ZIP wird unter
  %LOCALAPPDATA%\EMERGENCY-Hannover\menu-diagnose erzeugt und der Ordner geoeffnet.
  Bitte dieses ZIP zurueckgeben, um die konkrete Menue-Referenz der lokal
  installierten Version zu bestimmen. Enthalten sind das Skyline-JPEG,
  Dateiliste und passende lokale RML-/RCSS-Dateien; keine Kontodaten oder Logs.
- Keine Original-GUI-Datei wird ueberschrieben.

BESTEHENDE FUNKTIONEN
Lokale ZIP- und Online-Updates, Backup/Rollback, Selbstupdate und Einstellungen
bleiben auf Basis 0.38.1 erhalten. Vollbackups bleiben ausserhalb von data.
Spiel und Editor vor Kartenupdates oder Rollbacks beenden.
Bei manueller Launcher-Installation wird die vorherige EXE gesichert.
Paket ist nicht digital signiert, lokale ZIPs nur aus vertrauter Quelle nehmen.

ABNAHME
1. Neues Design sichtbar, Skyline sichtbar, Navigation nutzbar.
2. Startknopf startet emergency5.exe, kein Original-Launcher sichtbar.
3. Hannover-Mod im Hauptmenue/in der Kartenwahl geladen.
4. Spiel bleibt stabil; keine Fehlermeldung zu ../game.app.json.
5. Updates und Sicherungen erreichbar.
6. Menue-Diagnose-ZIP erstellt und eingesendet.

Windows-GUI und Ingame-Start wurden nicht in einer echten EM20-Installation
getestet. Go-Tests und Windows-x64-Crossbuild sind Bestandteil der Freigabe.
