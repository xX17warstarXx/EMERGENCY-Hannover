# 0.79.2 FRW5 – visueller Nachtest
Installationsbasis: exakt 0.79.1-FRW5-Minimap-Test (Ingame-Test 7/7 bestätigt). Lokales Update-ZIP im Launcher 0.40.2. Nicht der öffentliche Updatekanal.
- 3 Grünstreifen an tatsächlichen Straßenmesh angepasst; zwei Bäume versetzt. Alle 8 Grünstreifen/9 Baum-Grundflächen in der Straßenprojektion mit ca. 0,6 m Sicherheitsabstand geprüft.
- Schriftzug und rote Streifen direkt in Fassaden-Atlas integriert, statt schwebender Buchstabenflächen. Keine zweite koplanare Fläche auf der Beschriftungsfront.
- Ziegelfarbton neutrale rotbraune Klinker, weniger Orange, neutrale helle Raster; Dach-/Torgeometrie unverändert.
- Nur Gebäudemesh, DDS-Atlas, Asset-Registry geändert. Karten-BIN und Minimap-DDS durch Hash-Guards unverändert; Verkehrs- und Fahrzeugfunktionen unverändert.
- Modellrender ist kein Ingame-Screenshot. Beleuchtung/Farbwirkung im Spiel erneut bestätigen.
Reproduktion: Python 3, NumPy, Pillow (DXT1 DDS), DejaVu Sans Bold. Generate.py, danach build.py mit Pfad zur veröffentlichten 0.79.0 Vollinstallation und getesteten 0.79.1 ZIP; roads.py mit Pfad zur Vollinstallation prüft die Grünflächen nach Generate.py. Optional Blender RenderCPU.py.
