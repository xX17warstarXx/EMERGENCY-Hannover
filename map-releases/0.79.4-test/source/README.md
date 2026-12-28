# EMERGENCY Hannover 0.79.4 – Straßen und Navigation (Test)
Nur auf bestätigtem Stand 0.79.3 installieren. Lokal über Launcher 0.40.2, keine Änderung am öffentlichen Online-Feed.

SHA-256: 806ca3b8bc627d8ac0d8e38bd310ccdbefed3f72c696af155f3c07802ae57e01

- Straßenatlas: Asphalt, Wege, Pflaster und Zufahrten neutralisiert; nicht betroffene Atlasblöcke unverändert.
- Straßeninstanz X/Z an die Projektionsdaten angepasst, Y um 2 cm angehoben.
- Gerichtetes Fahrzeugnetz aus dem vorhandenen OSM-Entwicklungsdatenstand; Brücken/Tunnel und gesperrte Abschnitte nicht auf flachem Terrain modelliert. Native Lane-Welt experimentell erzeugt; Map 1 nur lokale FRW5-Pfade, kein vollständiges freies Navigationsnetz. 16 Hauptwachen-Torvorplätze sind offline in beide Richtungen mit der öffentlichen Straße verbunden.
- Karten-/Asset-Registry nur für Straßen geändert; FRW5, Minimap-Textur und Hauptmeshes per Hash geschützt.
- Offline validiert: ZIP, Ausgangs-/Zielhashes, Delta, Guards, binäre Struktur und Graph-Konnektivität. Game-Engine, freie Navigation, tatsächliche Fahrzeugbewegungen und Performance noch nicht bestätigt.
- Quellenbuild benötigt lokale Projektentwicklungsdaten, 0.79.0-Vollarchiv, 0.79.1 und 0.79.3, Original-area_types.json der Nutzerinstallation sowie Python/Pillow/NumPy. Die Datei area_types.json wird nicht veröffentlicht.
- Datenbasis Straßengraph: © OpenStreetMap-Mitwirkende, https://www.openstreetmap.org/copyright (Projekt-Export).
