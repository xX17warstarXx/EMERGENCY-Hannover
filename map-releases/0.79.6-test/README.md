# EMERGENCY Hannover 0.79.6 – Spurführungstest
Inkrementeller Launcher-Testpatch für 0.79.5. Öffentlicher Release/Updatefeed bleibt unverändert.
- Durchgehende, seitlich versetzte Fahrkorridore statt Rückkehr zur Straßenmitte an jedem Zwischenknoten.
- 200 ausgewählte OSM-Straßenwege im Umfeld von FRW5/Weidetorkreisel (ca. 850 m Auswahlradius; gesamte ausgewählte Wege werden angepasst). 3,1 m Mindestbreite pro Fahrspur plus Rand. Native 2-, 3- und 4-Spur-Korridore; 218 gerichtete Spurwechselzuordnungen.
- Direkte Kurvenverbindungen für Tore 4/6; alle 18 vorhandenen Eintritts-/Austrittspunkte neu auf passende Fahrspuren gesetzt (max. 1,6 m Verschiebung). Alle 64 Zivilfahrzeug-Eintritt/Austritt-Kombinationen und Feuerwehr-Verbindung statisch erreichbar.
- Native WalkableComponent an Straßenmesh/Prefab als Kandidat für Klickziel-Fix. Laufzeit in EM20 noch nicht bestätigt, insbesondere Klickerkennung, Spurwahl, Kurven und Rückkehr zur Wache.
- 5 geänderte Assets, 5 Hash-Guards für unveränderte Assets (FRW5-Mesh, Atlas, Minimap, freie Lane-Welt, Straßenmaterialtextur). Gesamtinstallation und Rollback statisch verifiziert.
- Build-Skripte benötigen lokale 0.79.0 Vollinstallation, 0.79.5 Patch, Geodaten und Entwicklungsdaten sowie eigene GEOS-/OGRE-Hilfsskripte aus vorherigen Projektständen. Keine EM20-Originalreferenzen enthalten.
SHA-256: 6087a24e473d668f163d1bf4617e545d81e7b8ccaf76708fa4c8778fc53314c9
