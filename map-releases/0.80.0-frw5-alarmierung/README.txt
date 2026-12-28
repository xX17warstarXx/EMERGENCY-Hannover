EMERGENCY HANNOVER – 0.80.0 FRW 5 / Alarmierung – SDK-TEST FIX2
======================================================
Voraussetzung: 0.79.10 Hofmarkierungen oder 0.79.11 Baeume, funktionsfaehige 0.79.8 Torsteuerung,
Windows, bisheriges EM5 SDK, MSBuild und Python 3.8+. Kein Launcher-Release.

FIX1 (Compiler)
- Windows-TRANSPARENT-Makro vor ALLEN SDK-Includes deaktiviert.
- Ursprungszustand am Ende des Plugin-Headers wiederhergestellt.
- Keine Aenderung an Fahrzeugen, UI, Karte oder Spawnlogik.
- Kein Rollback noetig, wenn der vorige Build vor der DLL-Installation scheiterte.

FIX2 (Darstellung)
- Eigenes eingebettetes DejaVu Sans Schrift-Subset (Lizenz beiliegend), wenn die lokale SDK-Memory-API passt.
- Explizite Schriftgroesse und Pixelposition fuer jede Schaltflaeche, kein Inline-Block.
- Erst nach Klick auf Neues Menue aktivieren wird das alte Fenster ausgeblendet.
- F7 stellt das Standardfenster wieder her; im Spiel ohne lesbare Schrift sofort F7 nutzen.
- Ein bereits installiertes 0.80.0 Plugin zuerst mit Alarmierung-Rollback.cmd entfernen.
- 0.79.11 Baum-Patch wird optional unterstuetzt.

INSTALLATION
1. ZIP vollstaendig entpacken; EM20 und Editor schliessen.
2. Alarmierung-Installieren.cmd starten. Das Skript prueft den Registry-Hash,
   kompiliert hannover_dispatch.dll und registriert NUR dieses Zusatzplugin.
   Vorhandene Karte, Navigation, Bridge, Falttore und Spiel-Assets bleiben erhalten.
3. Build erfolgreich? Neues Spiel auf Hannover beginnen, KEINEN alten Spielstand laden.
4. Neues Fenster pruefen: Alarm / Feuerwehr; Rettungsdienst; Filter, Stichworte,
   Seitenwechsel und Zusammenklappen. Das Originalfenster bleibt bis zum Klick auf 'Neues Menue aktivieren' sichtbar. F7 oder 'Notfall / F7' stellt es fuer diese Sitzung wieder her.
5. ERST EIN FAHRZEUG (DLK oder RTW) waehlen und Alarmieren klicken.
   Die Engine muss das Fahrzeug am zugewiesenen Vorplatz erkennen und es muss
   steuerbar sein. Danach HLF als TLF-Ersatz testen, falls angezeigt.
6. Bei Fehler: Spiel schliessen; Alarmierung-Rollback.cmd; Buildlog und
   %TEMP%\Hannover-080-Alarmierung.log senden. Keine weiteren Versuche bei Crash.
7. Kein Speichern/Fortsetzen in diesem Test: Zuordnung und FMS sind Sitzungsspeicher.
   Mehrfachauswahl ist implementiert, engine-Auftraege laufen seriell. Erst nach
   bestaetigtem Einzelspawn testen.

UMFANG
- 22 vorlaeufige, individuelle Spawnpositionen fuer 18 FW- und 4 RD-Fahrzeuge.
- Native UnitSpawnPointComponent je Datensatz beim Spielstart; exakte native
  OrderInfo-Zuordnung; vor Ausloesung wird naechster Spawnpunkt verifiziert.
- Nicht verfuegbare Fahrzeugmodelle werden gesperrt. TLF als sichtbares
  Ersatzmodell fuer HLF/GTLF, solange kein eigener Typ vorhanden ist.
- Status 2 = HQ verfuegbar, C = Auftrag ausgelöst, 1 = Spielerfahrzeug erkannt,
  6 = nicht verfuegbar. Das sind Teststatus, keine vollstaendige FMS-Simulation.
- Keine automatische Rueckkehr in Wache/Despawn, keine Sirenensteuerung,
  keine Sonderrechte, keine Zielortwahl/Streife: diese folgen nach Spawn-Abnahme.
- Polizeitab/Sonstige enthalten noch keine lokalen Fahrzeuge.
- 22 originale PNG-Dekorboegen (Seiten links/rechts, Front, Heck); noch NICHT
  auf Fahrzeugmodelle gemappt. Kein unveraenderter Originalspielinhalt im Archiv.
  Farben/Schriften sind erste eigenstaendige Annaeherung, keine fahrzeuggenaue Lackierung.
- Export-Fahrzeugreferenz.ps1 erzeugt die Liste vorhandener Spielmodelle,
  Materialien und UV-Texturen auf dem Desktop. Nach Einzelspawn-Test ausfuehren:
  Rechtsklick 'Mit PowerShell ausfuehren' oder im PowerShell-Fenster:
  powershell -NoProfile -ExecutionPolicy Bypass -File .\Export-Fahrzeugreferenz.ps1
  CSV und Log hochladen. Danach passgenaue Texturen pro Modell ableiten.

QUELLEN
https://bos-fahrzeuge.info/wachen/386/BF_Hannover_FRW_5_FW
https://bos-fahrzeuge.info/wachen/17445/BF_Hannover_FRW_5_RD/einsatzfahrzeuge
https://bos-fahrzeuge.info/D17445
https://www.hannover.de/Leben-in-der-Region-Hannover/Sicherheit-Ordnung/Feuerwehr-Hannover/Standorte/Feuer-und-Rettungswachen-der-Berufsfeuerwehr/Feuer-und-Rettungswache-5-Roderbruch
Die Wachenverzeichnisse enthalten teilweise Reservefahrzeuge; tagesaktuelle
Besetzung und reale Hallenbelegung sind nicht verifiziert. NEF an der MHH
wird bewusst nicht auf den Hof gesetzt. AB sind keine selbstfahrenden Fahrzeuge.
Die SDK-Signaturen und Daten wurden offline geprueft. Windows-Build und
Ingame-Abnahme stehen noch aus; es wird kein fertig kompiliertes DLL versprochen.
