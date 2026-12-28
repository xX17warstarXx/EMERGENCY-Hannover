EMERGENCY Hannover 0.79.8 – FRW5 Falttore (SDK-Test)
1. EMERGENCY 20 und Editor schliessen.
2. In der alten 0.79.7-Fix5-ZIP Torsteuerung-Rollback.cmd ausfuehren.
   Nur das alte Torplugin wird entfernt; die Karte bleibt erhalten.
3. Kartenpatch Hannover-0.79.8-Falttore-Test.zip ueber den Launcher auf
   0.79.7 installieren. Dieser aendert nur Tor-Mesh, Karte und Asset-Registry.
4. Diese ZIP ganz entpacken und Torsteuerung-Installieren.cmd starten.
   Verwendet dieselbe funktionierende SDK-/Linker-Konfiguration wie Fix5.
   Die vorhandene hannover_bridge.dll bleibt unveraendert.
5. Spiel starten. 29 Tore mit je vier seitlich nach aussen faltenden Fluegeln.
   STRG+F8 haelt alle offen; STRG+F9 aktiviert die Automatik.
6. Bei Rollback zuerst Torsteuerung-Rollback.cmd dieser Version starten.
   Anschliessend Karten-Rollback im Launcher; gegebenenfalls Fix5 neu installieren.
   Bei Buildfehler: 0.79.8-Torsteuerung-Build.log.
   Laufzeitprotokoll: %TEMP%\Hannover-0798-Tore.log.
Die Falttorlogik ist separat getestet, der neue native SDK-Build und
Ingame-Test stehen aus. Die Animation bleibt rein visuell. Keine neue Navigation.
