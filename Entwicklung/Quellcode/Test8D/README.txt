Hannover 0.71.1 Test 8D - FreeplayPoolFix / Registrierungstest

1. Spiel, Launcher und World Builder schliessen.
2. ZIP separat ausserhalb von data entpacken; Test 8A und 8C sowie die
   im Editor erstellten Navigationsassets bleiben erhalten.
3. Installieren.cmd starten. Keine Kompilierung.
4. Hannover im SPIEL laden. KEINE Fahrzeuge bestellen oder erzeugen.
   Fahrzeugauswahl/Originalleiste ansehen, Screenshot, 10 Sekunden warten.
5. Spiel beenden; %TEMP%\Hannover-0711-Test8A.log senden.
6. Rollback.cmd aus diesem 8D-Ordner stellt die vorherige project.json
   bytegenau wieder her und entfernt nur das neue Paket, sofern unveraendert.
   Nicht im Editor speichern, bevor 8D ausgewertet wurde; sonst kann ein
   automatischer Rollback wegen fremder Projekt-/Paket-Aenderungen abbrechen.

Eigener UnitPool: hannover_freeplay_unitpool, nur TLF Bestand 1,
alle anderen Referenztypen 0. Kein automatisch in der Karte platziertes
Fahrzeug und kein Nachweis fuer Alarmierbarkeit.
Eigener EventPool: hannover_freeplay_eventpool, absichtlich leer, da
Einsatzpunkte, Kollision und echte Strassennavigation fehlen. Wir testen
zuerst, ob der Manager den Schluessel registriert. Die Annahme eines leeren
Pools ist nicht verifiziert. Das existierende Test8A-Plugin sperrt einen
leeren Pool ausdruecklich; der Spawn-Schutz wird NICHT gelockert.

Paket hannover_pooltest: eigenstaendige v5 AssetPackage-Binaerregistrierung
mit zwei Source- und zwei Cache-Eintraegen. Format durch vollstaendiges
Parsen der vom Nutzer gelieferten em5/gamedata- und Hannover-Registrierung
belegt. Die lokalen Typ-IDs stammen aus dieser Struktur, neue globale IDs
werden bei Installation gegen lokale Registrierungen geprueft. Nur neue
JSON-Dateien mit Hannover-Konfiguration, keine Grundspielassets kopiert.
project.json erhaelt einen weiteren AssetPackages-Eintrag, vorheriger
Zustand separat gesichert. content/asset_package.bin und Map werden nicht
geaendert; der SHA256 des aktuellen Editorstands wird geprueft.

Statisch geprueft, Windows-Installation und Ingame-Akzeptanz nicht
verifiziert. GroundMap-Cachefehler, provisorische Navigation, FRW5,
Ereignispositionen und native Strassenlogik sind offen. Keine Aenderung
an Stable-Archiv, Grundspiel, GitHub oder Launcher.
