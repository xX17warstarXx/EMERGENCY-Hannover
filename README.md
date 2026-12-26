# EMERGENCY Hannover – Entwicklungszwischenstand

**26.12.2026 · Stable 0.71 + 0.71.1 Test 8D · experimentell**

Dieser Branch dokumentiert den Entwicklungsstand nach den Tests 7 bis 8D. Er ist **kein Stable-Update** und kein vollständig reproduzierbarer Kartenexport. Der Stable-Download und das Launcher-Manifest bleiben unverändert.

## Stand der Entwicklung

| Bereich | Ergebnis |
|---|---|
| Stable 0.71 / Launcher 0.38.1 | Start, Online-Installation, Backup außerhalb von data und Kartenladung bestätigt |
| Fahrzeugauswahl | Kompaktes 340-px-Fenster, dynamische Höhe, eingeklappte Kopfzeile, vier Tabs, lesbare Schrift |
| Crashschutz | Fehler im TLF-Pfad behoben; Erzeugung bei fehlender Start-/Pool-/Navigationsevidenz gesperrt |
| Schienen | Originalmodell aus 0.77 wiederhergestellt; Sichtbarkeit bestätigt |
| Gewässer | Modell-/Registry-Korrektur enthalten; Sichtbarkeit nicht bestätigt |
| Navigation | Editor-Testgebiet mit Weltmodell-IDs 0 und 1; Runtime-Erkennung bestätigt, echte Routen noch nicht verifiziert |
| UnitPool | Native TLF-Auswahl mit Bestand 1/1 bestätigt |
| EventPool | Leerer Testpool wird nicht als nutzbarer Pool bestätigt; Warnung bleibt |
| Fahrzeug | Erzeugung, Alarmierung, Fahrbarkeit und FRW5 noch offen |

## Dateien

- [Aktueller Abnahmestand und nächste Schritte](Entwicklung/STATUS.md)
- [Changelog](Entwicklung/CHANGELOG.md)
- [Testpakete und Prüfsummen](Entwicklung/Pakete/)
- [Test 8A – Plugin und Installer](Entwicklung/Quellcode/Test8A/)
- [Test 8C – Modellfix](Entwicklung/Quellcode/Test8C/)
- [Test 8D – Poolfix](Entwicklung/Quellcode/Test8D/)

Die ZIPs sind historische, separat zu installierende Testpakete; nicht alle sind miteinander kompatibel. 8A, 8C und 8D bilden den zuletzt getesteten Entwicklungsablauf. 8B und die frühen Test-7-Versionen sind überholt. Die lokale Editor-Ausgabe (Karten- und Navigationsdateien) fehlt diesem Branch noch. Deshalb **8D nicht blind auf Stable anwenden**: Der Installer erwartet den lokal erzeugten Editorstand. Keine Originalspiel-Dateien, SDK-Binaries, Crashdumps oder persönlichen Logs veröffentlicht.

Stable: [0.71](https://github.com/xX17warstarXx/EMERGENCY-Hannover/releases/download/Stable/EMERGENCY-Hannover-0.71-RC.zip)
