EMERGENCY HANNOVER – Q4K Fahrzeugstandard – HLF 5A – 0.81.3
Erstes Qualitätsmodell / 4K-Materialprototyp, kein Launcher-Patch.

FL Hannover 05/48-01, Mercedes-Benz Econic 1830 LL, Magirus-Lohr,
H-FW 2013. Das ursprüngliche Modell wurde um zusätzliche Exterior-Details
und geometrische Reifenprofile erweitert. Fahrzeugfotos dienen ausschließlich
als Recherche; die Screenshots anderer Fahrzeuge/Mods sind Qualitätsreferenzen
und keine übernommenen Assets.

Tatsächliche Auflösung: je 4096 x 4096 Pixel für BaseColor, Normal (OpenGL +Y),
ORM, Lichtmaske und Reflexfolienmaske. Die UV-Inseln sind eindeutig gepackt.
ORM: R = weißer AO-Platzhalter (noch nicht gebacken), G = Rauheit, B = Metall.
Lichtmasken und Reflexfolienmaske sind separate Dateien zur späteren Integration.
Die Originalgeometrie und Beschriftungen sind selbst erstellt, Realismus ist
noch nicht fotogrammetrisch oder 1:1 nachgewiesen. Mikrostruktur ist prozedural.
3 Haupttexturen sind direkt in GLB und Blender eingebunden; die Masken liegen
separat vor und erzeugen noch kein funktionsfähiges Blaulicht im Spiel.
Die Materialien unterscheiden Lack, Aluminium, Chrom, Kunststoff, Reifen,
Glas und optische Leuchten. Die UV-Auslastung ist im texture-report.json
dokumentiert; spätere Fahrzeuge benötigen optimiertes Packing und weitere
Referenzdetails. Geometrie, Licht und Reflexfolien müssen im EM20-Renderer
separat angepasst und getestet werden. Kein Ingame-Release.

Modell: models/05-48-01-Q4K.glb, HLF-5A-Q4K.blend.
Map- und Geometriedaten: model-report.json, texture-report.json.
Vorschau: Modellrender, keine Ingame-Aufnahme.
Markenkennzeichen angenähert, reale Fahrzeugmaße aus der Recherche zum HLF 5A.
Quelle: https://bos-fahrzeuge.info/einsatzfahrzeuge/230338/Florian_Hannover_0548-01

Qualitätsziel für weitere Fahrzeuge: 4K-PBR pro Fahrzeug, authentische Silhouette,
Fahrzeugdetails und individuelle Beschriftung, Tag-/Nacht-Lichtmaterialien,
bewegliche Teile, LODs für Spielbetrieb. Keine bloße Hochskalierung von Texturen.
Die bisherige 0.81.1 und 0.81.2 bleiben unverändert.

Reproduktion (Blender 4.3.2, Python 3 mit numpy/scipy/Pillow):
1. HANNOVER_SOURCE_BLEND auf die zuvor erstellte HLF-Blender-Datei setzen
   (oder die 0.81.1-Quelldateien mit Blender bauen).
2. blender -b --python unwrap.py
3. python make_textures.py
4. blender -b --python apply_pbr.py
5. python validate_pbr.py
6. blender -b --python render_pbr.py

Quellcode: EMERGENCY-Hannover, Branch test/0.81.3-frw5-q4k,
vehicles/0.81.3-frw5-q4k/
