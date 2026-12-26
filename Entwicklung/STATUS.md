# Abnahmestand – 26.12.2026

## Bestätigt durch lokale Tests
- Launcher 0.38.1: Erkennung, Online-Installation, externe Backups, Start.
- Stable 0.71: Hannover-Mod aktivierbar, Karte lädt, Spiel läuft.
- Native Fahrzeugauswahl: vier Tabs, Schrift, Titel, Ein-/Ausklappen; kompakter Test-7/8A-Aufbau.
- Test 8C: Schienen wieder sichtbar; Brücken-/Tunnelprobleme verbleiben.
- Test 8D: TLF 1/1 im Original-Spielmenü; UnitPool-Warnung verschwunden.
- Weltmodelle 0 und 1 laut Testlog vorhanden; zuletzt Game Startup Finished und reguläres Beenden, kein Crash im letzten Registrierungstest.

## Nicht bestätigt / offen
- Fahrzeugspawning, Auswahl, Steuerung, echte Alarmierung und FRW 5 als betriebsfähige Wache.
- Straßennetz-Gateways und korrekte Kollisionen; Editor-F10 konnte keine Strecke erstellen. Navigationslinien sind kein Beleg für befahrbare Straßen.
- Gewässerdarstellung; Brücken-/Tunnelgeometrie später erneut bearbeiten.
- Ereignispool: absichtlich leer, Warnung bleibt. Keine produktiven Events.
- Keine vollständige Karten-/Navigationsabdeckung; der Testbereich ist nur 170 × 180 m.

## Lokaler Editorstand (noch nicht im Git-Branch)
Auto-Generated-Traffic-Test mit Corner1 (-1270,-10,-620), Corner2 (-1100,30,-440), CellSize 0.5, LaneType 0, MapId 0/1. ID 0 ist eine provisorische Testfläche, keine bestätigte Straßennavigation; ID 1 free area. Registrierte Hannover-Assets 2109878111 / 2109878112. SHA256 des zuletzt übergebenen Hannover-AssetPackage: FF6AB55F375451F0431EF0A95757EC2AC9DE5EA966FFC9C8C858AF1079C06137.

Der Registry-Export allein reicht nicht aus. Vor einem vollständigen installierbaren Entwicklungsrelease werden die tatsächlich gespeicherten Hannover-Map- und AI-/Navigationsassets sowie die aktuelle Projektkonfiguration benötigt. Die Registry ohne ihre Nutzdaten wird nicht als installierbarer Patch veröffentlicht.

## Nächste Schritte
1. Vollständigen lokalen Karten-/Navigationsstand sichern und exportieren.
2. Native Spawnpoint-/Wachen-Komponenten im SDK/Editor prüfen, FRW5 und einen gültigen TLF-Spawnpunkt einrichten.
3. Einen sicheren TLF-Test bestätigen (Erzeugung, Auswahl, kurze Fahrt, kollisionsfreie Route).
4. Korrektes Straßennetz und abgrenzbare Navigation aufbauen; Pool- und Ereignisdefinitionen mit realen Kartenreferenzen ergänzen.
5. Gewässer und Brücken/Tunnel separat abnehmen.

Kein Zusammenführen mit Stable, bis die funktionalen Abnahmekriterien erfüllt sind.
