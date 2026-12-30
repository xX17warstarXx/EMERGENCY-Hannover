EMERGENCY HANNOVER – 0.80.0 FRW 5 / Alarmierung – SDK-TEST FIX4
==============================================================
Voraussetzung: installierter Kartenstand 0.79.12 (Spawn/Baeume),
Windows, EM5 SDK, MSBuild und Python 3.8+. Kein Launcher-Release.

1. EM20/Editor komplett beenden.
2. Alarmierung-Rollback.cmd ausfuehren, um Fix3 zu entfernen.
3. Alarmierung-Installieren.cmd starten. Erfolgreicher Build erforderlich.
4. NEUES Spiel beginnen (keinen Spielstand vom vorherigen Test laden).
5. Je ein Fahrzeug an der Front, im Hof Nord und im Hof Sued alarmieren.
   Die Fahrzeugfront soll von der Halle weg zur freien Fahrflaeche zeigen.
   Erst nach bestaetigtem Spawn und Steuerbarkeit weitere Einheiten testen.
   Native Baeume, Torautomatik, Navigation und Hofmarkierungen pruefen.

FIX4: Alle 22 bestehenden festen Spawnpunkte erhalten beim Start eine
absolute, um 180 Grad korrigierte Rotation. Dieselbe Rotation wird beim
nativen Alarmierungsauftrag angegeben. Positionen, UnitLists, Karte,
Baeume, Torsteuerung, Verkehr und Fahrzeugmodelle bleiben unveraendert.
Kein erneutes Kartenupdate erforderlich; Patch-Erstellen.cmd ist nur
als bisheriger Generator fuer Nutzer ohne Kartenstand 0.79.12 enthalten.
Bereits gespawnte Fahrzeuge werden nicht nachtraeglich umgedreht.
F7 stellt wie bisher das Standardmenue wieder her.

Bei Fehler: %TEMP%\Hannover-080-Alarmierung.log hochladen.
MARKER OK ... outward=180deg bedeutet, dass die Ausrichtung gesetzt wurde.
Bei Buildfehler bitte 0.80.0-Fix4-Alarmierung-Build.log hochladen.
Rollback: Spiel schliessen, Alarmierung-Rollback.cmd ausfuehren; fuer
Rueckkehr zu Fix3 anschliessend dessen Alarmierung-Installieren.cmd starten.

Nur vorhandene Standardfahrzeuge/ausgewiesene Ersatzmodelle sind alarmierbar.
Die 0.81.0 Fahrzeugmodelle sind weiterhin nicht als EM20-Prefab integriert.
Keine Originalspielmodelle oder -texturen in diesem ZIP.
Die mathematische Ausrichtung und Quellcode-Struktur sind geprueft;
Windows SDK-Build und Ingame-Abnahme stehen noch aus.
