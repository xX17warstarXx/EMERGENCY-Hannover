EMERGENCY HANNOVER – 0.80.0 FRW 5 / Alarmierung – SDK-TEST FIX3
==============================================================
Voraussetzung: installierter Kartenstand 0.79.11, Windows, EM5 SDK,
MSBuild und Python 3.8+. Kein oeffentlicher Launcher-Release.

1. EM20/Editor komplett beenden.
2. Alarmierung-Rollback.cmd ausfuehren, um Fix2 zu entfernen.
3. Patch-Erstellen.cmd ausfuehren. Aus dem installierten, anhand aller
   SHA256-Hashes geprueften 0.79.11-Stand wird die lokale Patch-ZIP erzeugt.
   Der Spielordner wird dabei nicht geaendert. Keine Zusatzmodule nötig.
4. Hannover-0.79.12-FRW5-Spawn-Baeume-Test.zip im selben Ordner im
   Launcher als lokales Update installieren.
5. Alarmierung-Installieren.cmd starten. Erfolgreicher Build erforderlich.
   Fix3 platziert neun native EM20-Dekorationsbaum-Prefabs aus deiner
   Spielinstallation beim Spielstart; der Kartenpatch hat die alten
   Modellbaeume entfernt. Ohne Fix3 sind die alten Baeume weg, neue fehlen.
6. NEUES Spiel beginnen (keinen Spielstand vom vorherigen Test laden).
7. Neues Alarmierungsmenue aktivieren, danach EIN Fahrzeug (zuerst RTW oder DLK)
   alarmieren. Erst nach bestaetigtem Spawn und Steuerbarkeit weitere Einheiten.
   ITW kann bei fehlendem nativem ITW als RTW-Ersatz alarmiert werden, sofern
   HQ Kontingent frei. Anzeige kennzeichnet Ersatzmodell explizit.
8. Bitte auch Baeume, Hofmarkierungen, Navigation und Torautomatik pruefen.
   F7 stellt Standardmenue wieder her; statische Spawnpunkte bleiben erhalten.

Bei Fehler: %TEMP%\Hannover-080-Alarmierung.log hochladen. Es enthaelt
MARKER OK/invalid, TREE OK/asset absent, SPAWN mismatch mit erwarteter und
tatsaechlicher Entity-ID und ORDER-Namen. Windows-Buildlog ebenfalls bei Buildfehler.
Rollback: Spiel schliessen, Alarmierung-Rollback.cmd, anschliessend Kartenpatch
im Launcher zurueckrollen (dann zurueck zu 0.79.11).

FIX3: Keine dynamischen UnitSpawnPointComponents mit zu spaet gesetzter UnitList.
Zuweisung erfolgt ausschliesslich anhand der festen Entity-ID und nativer
Engine-Suche. Unverfuegbare Einheiten lassen sich nicht mehr auswaehlen.
Nur vorhandene Standardfahrzeuge/ausgewiesene Ersatzmodelle sind alarmierbar.
Die 0.81.0 Fahrzeugmodelle sind weiterhin nicht als EM20-Prefab integriert.
Die nativen Eichen/Linden werden in geschaetzten Groessen platziert, kein exaktes Aufmass.
Keine Originalspielmodelle oder -texturen in diesem ZIP.
Windows SDK-Build und Ingame sind noch nicht verifiziert.
