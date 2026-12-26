Hannover 0.71.1 Test 8C - RailRestore

Befund: Stable 0.71 enthaelt fehlerhafte alte Indexdaten. Die fruehere
0.77-Integration enthaelt ein intaktes Gleismodell (67848 Vertices,
22616 Dreiecke, inklusive visueller Bruecken-/Tunnelkorrekturen).
Test 8B ersetzte Indizes, aber nicht die in asset_package.bin gespeicherten
SHA256-Hashes. Wasser war bereits in Stable nicht korrekt registriert.
Eine konkrete Engine-Reaktion auf den Hashkonflikt ist noch nicht belegt.

Test 8C uebernimmt das urspruengliche 0.77-Gleismodell unveraendert,
Test 8B-Wasserindexreparatur und passt in Stable 0.71 ausschliesslich
beide zugehoerigen 64-Byte-SHA256-Felder an. IDs, Materialien, Registry-
Groesse, alle anderen Assets, Map und Plugin bleiben unveraendert.
0.77 Registry NICHT komplett kopiert: sie enthaelt auch andere
Gebaeude- und Texturversionen, die hier nicht integriert werden.
OpenStreetMap-Mitwirkende (ODbL): https://www.openstreetmap.org/copyright

INSTALLATION
1. Spiel, Launcher und World Builder schliessen.
2. Test 8B Rollback.cmd aus dem ALTEN 8B-Ordner ausfuehren.
   Test 8A Plugin bleibt installiert.
3. Falls data\emergency_hannover.zip existiert, ausserhalb data sichern
   (nicht loeschen), damit nur der entpackte Projektordner geladen wird.
   Bei spaeterem Bedarf die ZIP an den urspruenglichen Ort zuruecklegen.
4. 8C ZIP ausserhalb data entpacken und Installieren.cmd starten.
   Der Installer prueft die drei Originaldatei-Hashes und Patch-Hashes,
   sichert alle drei Dateien in Dokumente und schreibt das Paket zuletzt.
5. Hannover im World Builder laden. Falls Sichtbarkeit weiterhin fehlt,
   h56_railway und h56_waterway isoliert anzeigen; Screenshot senden.
   Nicht speichern. Spiel testen, bei Fehlern Log senden.
6. Rollback.cmd aus diesem 8C-Ordner stellt die drei Dateien wieder her.
   Vor weiteren DLL-Testinstallationen zuerst 8C zurueckrollen, weil deren
   Installer den originalen AssetPackage-Hash erwarten.
   Wenn Installation unterbrochen: denselben Rollback ausfuehren.

Geprueft: Quelle 0.77 und Indexgrenzen, registrierte Hashes, identische
Registry-Laenge, unveraenderte fremde Records, ZIP-Integritaet.
Kein Windows-/Ingame-Test in dieser Umgebung. Keine Garantie fuer
Sichtbarkeit, Terrainabgrabung, befahrbare Bruecken oder Navigation.
Feuerwache und Pools sind separate offene Aufgaben.
Stable-ZIP, GitHub und Launcher bleiben unveraendert.
