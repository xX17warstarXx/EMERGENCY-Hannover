# EMERGENCY Hannover – Tages-/Entwicklungschangelog 25.–26.12.2026

## Stable 0.71 / Launcher 0.38.1
- (/) Downloadlink im Stable-Manifest korrigiert.
- (/) Backup-Verzeichnis aus data heraus verlagert; Start und Online-Installation bestätigt.
- (/) Kartenladung und Absturzfreiheit in der Basisabnahme bestätigt.

## 0.71.1 Test 7
- (+) Native Fahrzeugauswahl mit dynamischer Höhe und 340 px Breite; vollständig eingeklappte Kopfzeile.
- (/) Fehlerhafte String-Verkettung im TLF-Pfad korrigiert; Start- und Pool-Schutz ergänzt.
- (/) Compiler- und Linkerfixes für das lokale SDK.
- (+) Karten- und Laufzeitdiagnose, Rollback erhalten.

## Test 8A
- (+) Karten-/WorldModel-/Pool-Audit und konservativer Spawn-Schutz.
- (/) Native UI und Diagnose ergänzt; Fahrzeugerzeugung bleibt gesperrt, soweit Voraussetzungen fehlen.

## Test 8B/8C
- (/) Indizes der Modellmeshes untersucht.
- (/) 8C: intaktes Original-Gleismodell aus 0.77 und Wasserindexreparatur integriert; Registry-Hashes angepasst.
- (-) 8B als Installationsweg durch 8C ersetzt (historisch archiviert).
- Schienen sichtbar bestätigt; Gewässer, Brücken und Tunnel noch offen.

## Lokaler World Builder / Test 8D
- (+) Provisorische Navigation im begrenzten FRW5-Testgebiet (IDs 0 und 1; noch kein verifiziertes Straßennetz).
- (+) Eigenständiges AssetPackage hannover_pooltest mit TLF-Bestand 1 und leerem EventPool.
- (/) UnitPool-Registrierung bestätigt; TLF im Originalmenü vorhanden.
- Kein bestätigtes Einsatzfahrzeug in der Welt, keine bestätigte Alarmierung oder Eventfunktion.

Alle sieben Test-ZIPs wurden auf Archivintegrität geprüft.
