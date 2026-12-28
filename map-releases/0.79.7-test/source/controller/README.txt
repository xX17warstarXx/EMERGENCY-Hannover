EMERGENCY Hannover 0.79.7 – Torsteuerung (SDK-Test)
1. EMERGENCY 20 und World Editor schliessen.
2. Kartenpatch 0.79.7 im Launcher auf 0.79.6 installieren.
3. Diese ZIP ganz entpacken und Torsteuerung-Installieren.cmd starten.
   Benutzt dein bereits vorhandenes EMERGENCY5 SDK, Visual Studio 2022
   Community, v140, Windows SDK 10.0.19041.0 und Python 3.
   Pfade koennen ueber EMERGENCY_HANNOVER_SDK, EMERGENCY_HANNOVER_MSBUILD
   und EMERGENCY_HANNOVER_PROJECT ueberschrieben werden.
   Python wird vor dem Build automatisch gesucht und geprueft. Veraltete
   Launcher-Eintraege werden uebersprungen. Optional: EMERGENCY_HANNOVER_PYTHON
   auf den vollstaendigen Pfad einer funktionierenden python.exe setzen.
   Boost-Autolink wird deaktiviert, Boost.System als Header-only konfiguriert.
   Das bestehende SDK und hannover_bridge.dll bleiben unangetastet.
4. Bei erfolgreichem Build startet das Spiel mit separatem hannover_gates Plugin.
   Die Tore reagieren einzeln auf Fahrzeuge im Nahbereich. STRG+F8 oeffnet/haelt
   alle Tore offen, STRG+F9 kehrt zur Automatik zurueck.
   Initial offene Tore stehen einige Sekunden offen; danach gilt die Automatik.
5. Mit Torsteuerung-Rollback.cmd kann ausschliesslich dieses Plugin entfernt werden.
   Vor Karten-Rollback bitte zuerst den Torsteuerungs-Rollback ausfuehren.
   Bei Buildfehler bitte 0.79.7-Torsteuerung-Build.log zurueckgeben.
   Laufzeitprotokoll: %TEMP%\Hannover-0797-Tore.log
WICHTIG: Native SDK-Kompilierung und Spieltest sind noch ausstehend. Die
Bewegungslogik wurde separat offline getestet. Keine physische Kollision oder
Fahrzeugweg-Blockierung durch Torblaetter; Animation ist rein visuell.
