# EMERGENCY Hannover 0.79.9 – Fahrzeughof und Navigation
Inkrementeller Testpatch fuer 0.79.8. Oeffentlicher Launcher-Feed unveraendert.
- Hofplatte vom Gebaeudemesh getrennt: keine erhabenen Seitenflaechen, eigene WalkableComponent wie am getesteten Strassenmesh, CastShadows=false.
- Strassenoberflaeche y=0,260 m, Hofflaeche y=0,257 m (3 mm unterhalb der Strasse gegen Z-Fighting); zuvor Hof y=0,315 m.
- Befestigte Zufahrt vom westlichen Strassennetz zum Hof sowie Verbindung Vorplatz zur Hauptstrasse; Parkmarkierungen angepasst.
- Je 6 neue Knoten / 16 gerichtete Verbindungen im Strassen- und freien Lane-Netz. Nur Einsatzfahrzeuge auf neuen Routen; Fahrgaenge um die Parkflaechen.
- Alle 170 vorigen Map-Entities, alle 9577 oeffentlichen Fahrspuren und Spurwechseldefinitionen unveraendert. Falttore und Hallenbeleuchtung unangetastet.
- Statische Format-, Erreichbarkeits-, Installations- und Rollback-Pruefung. Klickbarkeit und Fahrverhalten im Spiel muessen noch bestaetigt werden; keine neue Navigation in die Fahrzeughalle.
- Bereits erfolgreich installierte 0.79.8 Falttorsteuerung bleibt unveraendert. Kartenpatch ueber Launcher installieren (EM20 vorher schliessen). Keine Neuberechnung der DLL.
