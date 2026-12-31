EMERGENCY Hannover | 0.81.6 – FRW 5 RTW 92 | Q4K Modellprototyp – überarbeitete Karosserie
Fahrzeug: Florian Hannover 05/83-01, H-FW 2592
Vorbild: Mercedes-Benz Sprinter 519 CDI (VS30), 2022, WAS 500.
Quelle: https://bos-fahrzeuge.info/einsatzfahrzeuge/189427/Florian_Hannover_0583-01/tab/detail
Referenzfoto: https://files.bos-fahrzeuge.info/vehicles/photos/3/0/3/e/620381-large.jpg
Eigene Geometrie, keine aus dem Spiel oder fremden Modellen kopierten Assets.
Maße, seitliche/rear Markierung, Innenraum und einzelne Details sind nicht vermessen.
Der Außenaufbau ist ein Prototyp, kein identischer Fahrzeugscan.

Inhalt:
- RTW-05-83-01-Q4K.blend (Blender 4.3; eingebettete Materialkarten)
- models/05-83-01-Q4K.glb (Meter, Y-up glTF; Fahrzeugfront ursprünglich -Y in Blender)
- 5 separate 4096x4096 Texturen: BaseColor, Normal, ORM, LightMask, RetroreflectMask.
  ORM: R=AO Platzhalter (weiß), G=Roughness, B=Metallic.
- 4 separate Rad-Pivots, Profilgeometrie, UV-Atlas, Tangenten
- Tag- und Nachtansicht (Blender; keine Ingame-Aufnahmen)
- Quellskripte zur reproduzierbaren Erzeugung und technische Berichte.

Reproduktion (Linux, Blender 4.3, Python mit Pillow, numpy, scipy):
mkdir -p models previews textures
blender -b --python build_models.py
blender -b --python unwrap.py
python make_textures.py
blender -b --python apply_pbr.py
python validate_pbr.py
blender -b --python render_pbr.py

WICHTIG: Kein Launcher-Update, kein EM20-Installationspatch.
Die vorhandene Alarmierung und die installierte Mod bleiben unverändert.
Für die Spielintegration fehlen Engine-Mesh-/Materialkonvertierung, Prefab, Collider,
LOD-Stufen, Animationen, Beleuchtungssteuerung und Ingame-Abnahme.

0.81.6: neue parametrische, gekrümmte Sprinter-Kabine. Frontscheibe,
Lackflächen, Türen, Kühlergrill, Scheinwerfer, Folierung und Schrift
werden auf die Karosserieoberfläche projiziert. WAS-Lichtmodule,
Gerätefach und Radnaben ergänzt. Maße und Details bleiben Schätzungen;
insbesondere Rückseite und Beifahrerseite sind noch nicht vollständig
an Originalfotos abgeglichen.
