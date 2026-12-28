# EMERGENCY Hannover 0.79.7 — Fahrzeughallen und Tore
Inkrementeller Testpatch auf 0.79.6. Öffentlicher Release/Updatefeed bleibt unverändert.
- 29 einzelne Tor-Entities (8 Front, 8 Hofseite, 10 hintere Halle, 3 Werkstatt); 8 stehen initial offen. Bewegungsachse oben im Torblatt.
- Freie Toröffnungen, Hallenboden, Stellplatzlinien, Deckenleuchten, Führungsschienen, Stützen und Schränke; 29 native Punktlicht-Entities.
- Alle 25 vorherigen Map-Entities byte-identisch erhalten. Navigation, Straße, Minimap, Atlas und Fahrzeugspawnpunkte unverändert.
- Separates optionales natives Torsteuerungsmodul hannover_gates: erkennt Fahrzeuge in Nähe einzelner Tore, öffnet animiert und schließt nach Wartezeit. Strg+F8 hält alle offen, Strg+F9 Automatik. Reine visuelle Animation, keine Kollisionssperre. Logiktest erfolgreich; Windows/SDK-Build und Ingame-Test noch ausstehend.
- Für den SDK-Test 0.79.7 Kartenpatch installieren, Torsteuerung-ZIP vollständig entpacken und Torsteuerung-Installieren.cmd auf dem Windows-PC starten. Das vorhandene Bridge-Plugin bleibt unverändert. Bei Rollback zunächst Torsteuerung-Rollback.cmd starten.
- Modellvorschau ist kein Ingame-Screenshot. Innenausstattung ist eine plausible spielerische Modellierung, nicht als exaktes Aufmaß der echten Innenräume verifiziert.
