EMERGENCY HANNOVER – FRW 5 – HLF-Detailmodelle 0.81.1 (Entwicklungsstand)

05/48-01 (5A): Mercedes-Benz Econic 1830 LL, Magirus-Lohr AluFire AF3,
H-FW 2013. Referenzabmessungen L/B/H: 9,00 / 2,55 / 3,93 m.
05/48-02 (5B): individuelle Variante auf Basis historischer Bildreferenzen;
aktuelle Zuordnung und Kennzeichen noch nicht verifiziert. Kein Kennzeichen erfunden.
Quellen und offene Zuordnungen: fleet_models.json im Quellcode.

Neu modelliert: Panoramakabine, getrennte Mannschaftskabine, Geräteraumrollläden,
Frontgrill, Blaulichtmodule, Dachleitern, Heckwarnmarkierung, Schlauchhaspel,
Beschriftungen und angenäherte Herstellerzeichen.
Eigenständige Geometrie, keine übernommenen Fototexturen. Maße und Details sind
Annäherungen; keine 1:1-Vermessung. Modellhülle inklusive Spiegeln/Anbauteilen:
L/B/H ca. 9,095 / 3,039 / 3,888 m (nominale Fahrzeugbreite schließt Spiegel aus).
Radstand: 4,2 m. HLF 5A: 24.137 Dreiecke; HLF 5B: 23.309 Dreiecke.

Lieferumfang: zwei GLB-Dateien (glTF 2.0), Blender-Quelldatei mit je einer
Collection, Modellvorschaubilder und Build-Bericht. Vier separate Rad-Pivots.
Blender-Koordinaten: Z oben, Front -Y, Maßstab Meter; glTF: Y oben, Front +Z.
GLB-Struktur und Pivot-Knoten wurden automatisiert geprüft.
Vorschauen sind Modellrender, keine Ingame-Screenshots.

KEIN installierbarer EM20-Patch! Kein Launcher-Update.
Noch offen: EM20-kompatibler Mesh-/Materialexport, LODs, Prefabs, Physik,
Animationen, reale Blaulichtsteuerung, Alarmierungszuordnung und Ingame-Test.
Die bisher funktionierende Spielinstallation wird nicht verändert.

Quellcode: EMERGENCY-Hannover, Branch test/0.81.1-frw5-hlf-detail,
vehicles/0.81.1-frw5-hlf/
Build (Blender 4.3.2): blender -b --python build_models.py
Optional HANNOVER_ONLY=05-48-01,05-48-02; HANNOVER_RENDER=0 (Standard).
Vorschau: blender -b --python render_hlf.py
Validierung: python validate_models.py
