EMERGENCY HANNOVER – FRW 5 – Drehleiter 0.81.2
Modellentwicklung, kein Installationspatch.

Projektkennung: Florian Hannover 05/30-01.
Vorbild: Mercedes-Benz Econic 1830 LL 4x2 / Magirus DLA(K) 23-12 GL-T CS,
Baujahr 2018. Die Feuerwehr Hannover dokumentiert die Stationierung dieser
Baureihe auf FRW 1, 3 und 5. Aktuelles Einzelkennzeichen und interne DL-Nummer
der FRW 5 sind nicht bestätigt; kein Kennzeichen erfunden.
Quelle: Jahresbericht Feuerwehr Hannover 2018, S. 58-59.
https://www.hannover.de/content/download/810936/file/Jahresbericht%20der%20Feuerwehr_MID_2018_Downloadversion.pdf
Weiteres Baureihen-Referenzfahrzeug (FRW 3, nicht Identität des FRW-5-Fahrzeugs):
https://bos-fahrzeuge.info/einsatzfahrzeuge/211007/Florian_Hannover_0330-01

Seriendaten L/B/H: 10,060 / 2,500 / 3,200 m; Radstand: 4,500 m.
Modellhülle inklusive Spiegel und Anbauteilen: 9,970 / 2,991 / 3,149 m.
27.861 Dreiecke, 227 Objekte inklusive beweglicher Knoten.
Eigenständige Geometrie, keine Fototexturen oder übernommenen Spielmodelle.
Details und Hersteller-/Wappenzeichen sind Annäherungen, keine 1:1-Vermessung.

Econic-Niederflurkabine, Geräteschrank, niedriges Podium, Rollläden,
Blaulichtmodule, Warnmarkierungen, Rettungskorb RC400-C, Drehstuhl,
fünf offene Fachwerk-Leiterteile, Gelenkteil und Abstützung.
Hierarchie: Drehkranz -> Aufrichten -> Leitersegmente 1-5 -> Gelenk ->
Gelenk-Teleskop -> Korb. Zusätzlich vier getrennte Ausleger mit Stützfüßen
und vier Rad-Pivots. Alle Knoten in Blender und GLB vorhanden.
Nur Modellhierarchie (in Transportlage); keine fertige Hydraulik, kein
mechanisch exaktes Ausfahrverhalten, keine Ingame-Animation und keine
tatsächlich funktionsfähige Abstützung. Kein EM20-Mesh-/Materialexport,
keine Spielphysik, keine Alarmierungsänderung. GLB ist technisch validiert;
Modellrender sind keine Ingame-Bilder. LODs und Optimierung folgen.

Dateien: FRW5-Fahrzeugmodelle.blend, models/05-30-01.glb, zwei Vorschaubilder,
Build-Bericht. Dies ist ein separates DLK-Paket; HLF-Paket 0.81.1 bleibt bestehen.
Blender: eigene Z-Achse nach oben, Front -Y, Maße in Meter.
glTF: Y oben, Front +Z.

Quellcode: EMERGENCY-Hannover, Branch test/0.81.2-frw5-dlk-detail,
vehicles/0.81.2-frw5-dlk/
Build: blender -b --python build_models.py (Blender 4.3.2)
Vorschau: blender -b --python render_dlk.py
Validierung: python validate_dlk.py
