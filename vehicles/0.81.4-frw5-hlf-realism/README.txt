EMERGENCY HANNOVER – FRW 5 – HLF 5A Q4K – 0.81.4
Fotoorientierte zweite Kabinenrevision / Entwicklungsmodell.

Basis: Florian Hannover 05/48-01, Mercedes-Benz Econic 1830 LL,
Magirus-Lohr AluFire AF3, H-FW 2013, Baujahr 2016.
Quellen: individuelles Fahrzeugprofil
https://bos-fahrzeuge.info/einsatzfahrzeuge/230338/Florian_Hannover_0548-01
Baureihenreferenz (2015/16):
https://bos-fahrzeuge.info/einsatzfahrzeuge/131071/Florian_Hannover_0148-04/photo/373531
https://mb143.ru/de/my-collection/special-cars/fire-engines/germany1/mercedes-benz-econic-1830-hlf-20-2015
Die Modellgeometrie ist eigenständig anhand der Originalfahrzeugfotos erstellt;
es wurden weder Fototexturen noch Fahrzeuge aus fremden Spielen kopiert.

Neu gegenüber 0.81.3:
- Gerundete/gewölbte Econic-Fahrerhausform mit separater Dachhaube und Rahmen.
- Panorama-Front und Eckfenster mit Dichtungen; Fahrer-/Beifahrerseite korrigiert.
- Dreiteiliger geformter Kühlergrill mit modellierter Lochstruktur.
- Gestalteter weißer Stoßfänger, runde Scheinwerfereinsätze, LED-Module,
  separate Spiegelhalter, Wischer und Frontwinde.
- Vordere Radfreigängigkeit mittels Booleans aus dem Kabinenkörper geschnitten.
- Reifenprofil, unabhängige Radknoten, 4K-Textur-Pipeline beibehalten.
- Neu berechnete 4096 x 4096 BaseColor-, Normal-, ORM-, Licht- und Reflexmasken.
- 37.237 Dreiecke, 176 Objekte inklusive Pivots, 21 Materialien.
  Drei 4K-Texturen im GLB eingebettet. Alle 171 Mesh-Primitiven haben UVs
  und Tangenten. Licht/Reflexmaske liegt separat vor. AO weiterhin weißer
  Platzhalter, kein gebackenes AO; keine korrekte physikalische Retroreflexion
  im EM20 nachgewiesen.

Der Maßstab orientiert sich an Nominaldaten (L 9,00 m, B 2,55 m, Radstand 4,20 m).
Höhenquellen widersprechen sich; 3,93 m laut einzelnem Fahrzeugprofil,
offizieller Serienbericht 2014/2015 nennt 3,30 m. Keine 1:1-Vermessung.
Fahrzeugproportionen, Lichttechnik, Aufbau und Ausstattungsdetails sind
weiterhin fotoorientierte Annäherungen. Das Fahrzeug hat noch nicht das
vollständige visuelle Niveau der mitgelieferten Ingame-Qualitätsreferenzen.
Blender Tag/Nacht-Vorschauen sind keine Ingame-Bilder und zeigen keine
fertige Beleuchtungssteuerung. Einsatzfähigkeit, LODs, EM20-Materialexport,
Prefabs, Physik und Animationen müssen in separaten Tests überprüft werden.

Dateien: HLF-5A-Q4K.blend, models/05-48-01-Q4K.glb, 5 PNG-Texturkarten,
Vorschaubilder und Berichte. Kein Launcher-Patch.
Version 0.81.3 und die bereits funktionierende Spielinstallation bleiben erhalten.

Build (Blender 4.3.2, Python 3 mit numpy/scipy/Pillow):
blender -b --python build_models.py
blender -b --python unwrap.py
python make_textures.py
blender -b --python apply_pbr.py
python validate_pbr.py
blender -b --python render_pbr.py
