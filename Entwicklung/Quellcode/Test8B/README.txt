Hannover 0.71.1 Test 8B - MeshRepair

Separater visueller Modelltest auf Stable 0.71. Test 8A Plugin bleibt
installiert. Keine Neukompilierung, keine Aenderung an Launcher, GitHub,
Stable-Archiv, Asset-Paket, Map, Projektdatei, Materialien oder Navigation.

1. Spiel, Launcher und World Builder schliessen.
2. ZIP separat ausserhalb von data entpacken.
3. Installieren.cmd starten. Hash-Pruefung der Kartenbasis und beider
   Originaldateien, Sicherung in Dokumente (ausserhalb data).
4. Hannover im World Builder laden. Sichtbarkeit von Schienen und
   Gewaessern kontrollieren (auch mit Terrain ausgeblendet). Nicht speichern.
5. Hannover im Spiel laden und Screenshot senden. Bei Fehlern den
   Test8A-Log sowie gegebenenfalls den Engine-Log senden.
6. Rollback.cmd aus DIESEM Paket stellt nur die zwei Originalmodelle
   wieder her; Test8A Plugin-Rollback ist separat und hier nicht noetig.

Reparatur: Original 0.56 Dreiecke anhand X/Z und UV an die Stable-Vertices
zuordnen. 5 Railway-Vertices mit eindeutiger Rundungsdifferenz <=0.0001 m,
max. 0.000061035 m; alle anderen exakt. Normale/winding (Y positiv),
Dreieckskoordinaten, Indexbereich, Format und Dateilaenge geprueft.
Railway: 3548 nichtdegenerierte Dreiecke; Waterway: 1671.
Ausschliesslich Indexbuffer ersetzt. Keine neue Geometrie erfunden.
Rebuild.py samt Manifest dokumentiert reproduzierbaren Aufbau.

Nur statisch getestet. Engine-Laden, Asset-Caching, Sichtbarkeit und
lokale Gelaendehoehen muessen auf Windows getestet werden. Kein blindes
Cache-Loeschen. Bei weiter unsichtbarem Modell erst Engine-Log pruefen.
Dies ist kein fertiges Kartennetz, keine FRW5 und keine Fahrzeugfreigabe.
Die fehlenden Navigation-Weltmodelle und Unit-/Event-Pools sind weiterhin
separate Kartenentwicklungsaufgaben.
