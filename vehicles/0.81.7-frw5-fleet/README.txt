EMERGENCY HANNOVER | FRW 5 – Gesamtfahrzeugpaket 0.81.7 Q4K
Stand: 31.12.2026
==========================================================

MODELLPAKET – KEIN INSTALLIERBARES SPIELUPDATE

Enthält 23 Fahrzeugmodelle (einschließlich des bereits abgenommenen RTW
05/83-01) und zwei optionale Abrollbehälter-Modelle. Die original erstellten
Außenmodelle sind für die weitere EMERGENCY-20-Integration vorgesehen.
Der Hintergrundlöschzug 6 ist enthalten; NEF 5 (Standort MHH) ist separat
zugeordnet. 05/83-10 ist ergänzend aufgeführt, seine aktuelle Zuordnung
zur Wache ist nicht abschließend belegt. Einzelfahrzeuge und Baureihen
werden in fleet_models.json nach Nachweisstatus unterschieden.

- models/: eigenständige GLB-Dateien, Meter, -Y Fahrtrichtung im Blender-
  Quellmodell, Z oben; glTF Y-up exportiert. Eigenständige Rad-Pivots.
- FRW5-Fuhrpark-Q4K.blend: editierbare Gesamtszene mit den 24 neuen Assets
  einschließlich ABs. RTW 05/83-01 separat in approved-rtw/ enthalten.
- approved-rtw/: der unverändert akzeptierte 0.81.6 RTW als Blender-Datei
  und seine Masken/Prüfprotokolle; GLB unter models/.
- textures/: gemeinsamer 4096 x 4096 BaseColor-, Normal- und ORM-Atlas;
  getrennte Licht- und Reflexionsmasken als Vorarbeit für das Spiel.
  Der akzeptierte RTW nutzt seine eigenen 4K-Texturen, eingebettet in
  dessen GLB und Blender-Datei.
- fleet_models.json: Funkkennung, Typ, Chassis, Aufbau, Maße, Kennzeichen,
  genaue Quellen und Nachweisstatus. Leere Kennzeichen sind absichtlich
  nicht geraten. AB-Kran/AB-Rüst sind Annäherungen, nicht bestätigte
  aktuelle Individualausführungen.
- validation-report.json: technische Prüfung aller Exportdateien,
  Texturauflösung, Geometrie, Rad-Hierarchie und SHA-256.
- *.py: reproduzierbare originale Geometrie und Texturerzeugung.

Qualitätsziel: realitätsorientierte, selbst gebaute Außenmodelle; die
Referenzfotos dienen der Form- und Ausstattungsorientierung, nicht als
direkt kopierte Spielmodelle. Einige Dimensionen sind geschätzt;
Markenembleme und Wappen sind geometrisch stilisiert. Der gemeinsame
4K-Atlas ist nicht gleichbedeutend mit einer individuellen 4K-Fototextur
je Fahrzeug. Keine Vermessung, kein Scan, keine Garantie exakter
Farbwerte/Dekorvarianten. Der aktuelle 05/10-02 (KdoW) bleibt bewusst
offen, weil keine belastbare aktuelle Zuordnung vorlag.

Einbau: Noch NICHT in den aktiven Modordner kopieren. Es fehlen QSF-
Material-/Asset-Registry, Prefab-Konvertierung, funktionale Beleuchtung,
Fahrzeug-/Geräteanimationen, LODs, Kollision, Besatzung und die
Zuordnung zum Alarmierungs- und Spawn-System. Dafür ist der nächste
SDK-Integrationsschritt erforderlich. Für reine Sichtprüfung Blender
öffnen oder GLBs einzeln importieren. Kennungen 05/87-01/02 sind die
2026 beschaffte MAN-TGM-Baureihe; individuelle Kennzeichen offen.

Rebuild (Blender 4.3+, Python 3.9+):
  blender -b --python build_models.py
  blender -b --python fleet_pbr.py
  blender -b --python finish_glazing.py
  python validate_fleet.py
Das akzeptierte externe 05-83-01-Q4K.glb bleibt erforderlich; das
Skript überschreibt es nicht. Optional Blender-Vorschau:
  blender -b --python render_fleet.py

Roadmap: Modellbau in Arbeit / zur Sichtprüfung, kein Stable-Release.
Ingame-Nachweis steht aus.

Sichtprüfung: Fahrzeugkatalog.html öffnen – alle Fahrzeuge mit
Studioansichten, Kennungen, Nachweisstatus und den jeweiligen GLB-Dateien.
Die Studioansichten dienen der Kontrolle der Geometrie und Grundfarben;
die separat beigefügten PBR-Ansichten zeigen das eigentliche Material.
Die Projektleitung hat den RTW 0.81.6 visuell akzeptiert; die übrigen
Modelle wurden bislang nur technisch und stichprobenartig visuell geprüft.
