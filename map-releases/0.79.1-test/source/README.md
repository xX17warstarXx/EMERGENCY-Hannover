# Hannover 0.79.1 – FRW5 / Minimap (Test)
Nicht der öffentliche Updatekanal. Grundlage ist exakt die veröffentlichte Hannover-0.79.0-FRW5-Vollinstallation.zip (Release map-v0.79.0-full).
Installation mit Launcher 0.40.2 über lokale ZIP-Installation. Patch prüft alle fünf alten und neuen SHA-256-Werte. Bei abweichendem Stand zuerst 0.79.0 vollständig installieren. Der Launcher kann den Teststand als unbekannt anzeigen; Online-Update während des Tests nicht erneut auslösen. Rückkehr über Launcher-Backup.
## Inhalt
- Original modellierte Hauptwache mit 8 Toren vorn und 8 hinten, Fassadenraster, Beschriftungen, Flachdach, Altbau, rückwärtige Halle, Werkstatt und Hofmarkierungen.
- Maße und rückwärtige Hallentore sind anhand der Referenzen angenähert, keine Vermessung.
- Entfernt 138 überlappende alte Dreiecke aus dem veröffentlichten Mesh.
- Neue Minimap-Textur, Asset-Registrierung und Kartenverweis.
- Keine Änderung an Plugin/DLL, Verkehrssteuerung, Fahrzeugfunktionen, Kollisions- oder Navigationsdaten. Tore statisch.
- ZIP, Rekonstruktion und alle fünf SHA-256-Prüfungen lokal erfolgreich. EM20-Engine-Kompatibilität der neuen Minimap-Eigenschaft sowie Ingame-Darstellung noch unbestätigt.
## Reproduktion
Python 3 mit NumPy und Pillow; für identische Textur/Systemschrift siehe Generate.py. 
`python Generate.py`
`python build.py /pfad/zur/Hannover-0.79.0-FRW5-Vollinstallation.zip`
Optional Blender im Hintergrund: `blender -b -t 4 --python RenderCPU.py`.
Die Vorschauen sind Modell-Renderings, keine Ingame-Screenshots.
