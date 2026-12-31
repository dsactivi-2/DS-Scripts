# Betriebswissen

**Wiederholbare Jobs.** Für jedes externe Schreibziel eine stabile Vorgangskennung festlegen. Bei unklarer Antwort zuerst den Zustand beim Empfänger nachlesen. Eine Wiederholung darf eine bereits abgeschlossene Bestellung, Buchung oder Nachricht nicht duplizieren. Bei konkurrierenden Läufen Transaktionen oder Sperren verwenden.

**Pull Requests.** Der Job für fremden PR-Code braucht lesende Rechte, eine begrenzte Laufzeit und eine isolierte Umgebung. Ein Schreibjob für Inventar oder Releases gehört auf den überprüften Hauptbranch. Den gelaufenen Check über Commit-ID und Ergebnis zuordnen. Eine Freigabe des PR ersetzt keinen Test des erzeugten Artefakts.

**Dienstkonfiguration.** Eine Benutzereinheit wird vom zuständigen Linux-Benutzer unter seinem systemd-Benutzer-Manager betrieben. Für Start vor der Anmeldung muss dessen Betrieb beim Booten administrativ geklärt sein. Unit als Datei mit der Endung .service auf dem Ziel speichern und mit systemd-analyze --user verify prüfen. Vor Aktivierung die vorhandene Unit sichern. Nach einem freigegebenen Austausch daemon-reload, Dienststart, Status und Journal kontrollieren. Die Anwendung von ihrem echten Aufrufer aus prüfen. Bei Fehlern vorherige Unit und Anwendungsversion wiederherstellen, Konfiguration erneut laden und den ursprünglichen Gesundheitstest ausführen.

**Werte und Zugangsdaten.** Zielhost, Ports, Verzeichnisse und Identitäten aus bestätigter Umgebung oder Auftrag beziehen. Dienstargumente und Unit-Dateien können für andere lokale Prozesse sichtbar sein. Geheimnisse über den vorgesehenen Credential-Mechanismus übergeben. Statusberichte enthalten Dienstname, Version, Ergebnis und Zeitpunkt.
