EMERGENCY Hannover 0.71.1 Test 8A - MapAudit / Gleisdiagnose

Dies ist ein Entwicklungs-Zwischenschritt, KEIN fertig spielbarer
Kartenstand 0.78 und KEIN bereits funktionierender FRW-5-Neubau.
Die Karte und ihre Assets werden nicht geaendert. Das Plugin protokolliert
die tatsaechliche Engine-Sicht auf die fehlenden Weltmodelle und Gleise.
Vorherige Compiler- und Linkerfixes bleiben erhalten.

INSTALLATION
1. Spiel und World Editor schliessen.
2. ZIP separat entpacken; NICHT in den data-Ordner.
3. Rollback.cmd ausfuehren, da Test 7 LinkerFix installiert ist.
   Wenn bereits Original 0.71 installiert ist, direkt weiter zu 4.
4. Installieren.cmd starten. Lokales Windows-SDK/MSBuild kompiliert.
5. Hannover-Karte laden, ca. 5 Sekunden warten, Spiel beenden.
6. %TEMP%\Hannover-0711-Test8A.log senden. Keine Klicks erforderlich.
   Optional TLF anklicken; Spawn bleibt gesperrt, wenn Voraussetzungen fehlen.
   Bei Buildfehler 0.78-Build.log und ggf. NativeUI\MSBuild-0783.log senden.

NEU
- WorldModelManager::isLegalWorldId(0/1) direkt vor Spawn-Freigabe
  (SDK-Header nun belegt). Kein Zugriff auf fehlende World-Objekte.
- Read-only Audit nach beobachtetem Ende des Kartenstarts:
  WorldModelManager, Welt-IDs 0..5, registrierte Gleis-Asset-IDs,
  Mesh-Instanzen, Rendererzustand, Flags, Transform.
- 8 echte lokale Gleis-Vertices aus Stable 0.71, in Weltkoordinaten
  transformiert; bei laufendem Terrain Vergleich mit Terrainhoehe.
  Kein Anheben, kein Spawnen, kein Schreiben von Kartendaten.
- Irrefuehrender Status "Wache 5: bereit" bei fehlerhaftem Start korrigiert.
- Schutz bei unbekanntem oder fehlgeschlagenem Start bleibt aktiv.

AUSWERTUNG
MAP8 RAIL placed_entities=0: Gleisprefab nicht als Mesh-Instanz erkannt.
MAP8 MESH ... ogre=0 / running=0: Rendererinitialisierung untersuchen.
MAP8 RAIL SAMPLE rail_minus_terrain<0: Punkt liegt unter Terrain.
Einzelne Samples sind kein Beweis fuer die gesamte Strecke; negative
Werte zeigen jedoch konkrete vergrabene Gleisstellen. Positive Werte
garantieren nicht, dass die Stelle sichtbar ist (Kamera, Material,
Layer, andere Geometrie, Sichtbarkeitsmasken).
MAP8 WORLD id=0/1 present=0: echte Weltmodelle fehlen; nicht nur Logfehler.

KARTENENTWICKLUNG
Siehe WorldBuilder-Plan.txt. Das SDK bestaetigt die NavigationMapGeneratorTool
und StreetNetworkTool als Editorwerkzeuge; die konkreten UI-Menues und
der lokale Kartenexport muessen im Windows-World-Builder geprueft werden.
Die vorhandene Karte darf nicht blind als binaere Datei gepatcht werden.
Eine funktionierende Feuerwache, native Navigation und Pools muessen in
einer separaten Karten-Entwicklungskopie erstellt und exportiert werden.

STABLE / ROLLBACK
Installer akzeptiert nur Original 0.71 und urspruenglichen Assetpaket-Hash.
Sicherung bleibt ausserhalb data. Rollback identisch zu Test 7.
Keine Aenderung an GitHub, Launcher, oder den Stable-Release-Dateien.
Ein spaeterer Kartenstand mit neuen Assets benoetigt seinen eigenen,
explizit validierten Installationsweg; Hash-Pruefung nicht umgehen.

PRUEFUNG
Isolierte C++14-Startschutztests, statischer Abgleich der nativen
API-Signaturen und ZIP-Integritaet. Kein Windows- oder Ingame-Test hier.
