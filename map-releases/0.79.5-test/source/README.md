# EMERGENCY Hannover 0.79.5 – Verkehrstest
Lokale Launcher-Installation: entweder kumulativ auf 0.79.3 oder inkrementell auf 0.79.4. Öffentlicher Feed unverändert.
- 8 native Zivilfahrzeug-Eintrittspunkte, 8 Austrittspunkte, 1 Feuerwehr-Eintrittspunkt und 1 Feuerwehr-Austrittspunkt an FRW5. Native Prefab-Referenzen zur installierten EM20-Basis, keine Originalkarte, Originalprefabs oder Fahrzeugassets enthalten.
- 48 als Fahrzeuglimit für den Default-Spawn-Group, keine Personenpopulation. Alle 64 Entry/Exit-Paare offline erreichbar auf Typ-0-Netz, 6.189 Knoten im zugehörigen öffentlichen SCC. Westrand, Südrand und Umfeld FRW5; Norden/Osten sind nicht mit diesem öffentlichen Netz beidseitig verbunden und deshalb nicht als Quelle/Senke genutzt.
- UnitSpawnPoints verwenden die Standard-EM20-Einheitenliste der jeweiligen Prefabs, nicht die eigene Alarmierungslogik. Fahrzeugbestellung, Spawn-/Despawn-Laufzeit, Simulation und Bewegung müssen in EM20 bestätigt werden.
- Originale 0.79.4-Kartendaten, Geometrie, Minimap, Registry und Lane-Welten bleiben erhalten. Nur Map-Binärdatei erhält den Spawn-Layer-Inhalt und Populationseinstellungen.
- Referenzprüfung gegen lokal bereitgestellte Originaldateien; keine Originaldateien in diesem Repository.

SHA-256:
- Kumulativ: 110be3491cffd67568bd506d5273e13952e3a014b7fb12b1f3ceef3c7826deda
- Inkrementell: e4219fe1c456a8877100b4fc0347d52154a5931adb2254e21701d42cf6054d09

Build: Python 3, 0.79.4-Testarchiv, lokale Referenzdateien (Registry, 4 Spawn-Prefabs, vehicles.json, spawngroups.json, map01_munich.bin), registry_codec.py im selben Source-Verzeichnis.
