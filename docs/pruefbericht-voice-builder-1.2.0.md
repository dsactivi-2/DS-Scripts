# Prüfergebnisse · Codex Voice Agent Builder 1.2.0

| Prüfung | Ergebnis |
|---|---|
| DS-Scripts-Projektprüfung | Alle 60 lokalen Tests bestanden. 72 Syntaxprüfungen, vier Plugin-Manifeste, Archivprüfsummen und byteweiser Neubau beider Builder-Archive erfolgreich. |
| Codex-Profil | Die Codex CLI 0.172.0-alpha.2 erkannte in einem separat entpackten Profil sechs aktive Projekt-Skills. Der Selbsttest lief unabhängig vom Repository und prüfte unter anderem die ECC-Dateien, den Bauplan, das Modulinventar und eine Transkriptübung. |
| Gemeinsame Hotelregel | Der Codex-Einstieg und die registrierte LiveKit-Funktion lieferten auf dieselbe Wissensfrage denselben Abschnitt und dessen Dateinamen. Unbekannte Werkzeuge führten zu einer konkreten Fehlermeldung beim Import. |
| Modulare Kaskade | 12 Python-Dateien im Katalog, einschließlich Einstieg und Paketdatei. Der temporäre Vorlagenbuild startete die LiveKit-CLI im Docker-Container. Die Paketprüfung bestand ohne Netzwerk. |
| n8n-Rückrufvertrag | Der lokale LiveKit-Sitzungstest führte einen bestätigten Rückruf aus. Mehrfache Zustellung und Antwortverlust wurden mit einem Testempfänger geprüft. Beide SQL-Abfragen der importierbaren Workflowdatei und das Schema liefen zusätzlich auf PostgreSQL 19.0 in PGlite 0.6.4. Eine zweite Zustellung erzeugte keinen weiteren Auftrag. Ein fremder Mandant und ein abweichender Lead wurden abgewiesen. |
| Transkriptauswertung | Das Werkzeug kann mit Sprecherzeilen beginnen und nach fachlicher Rückmeldung Übungen und Testfälle erzeugen. Im mitgelieferten synthetischen Versionsvergleich bestand jede Variante einen von zwei Fällen. Eine Verbesserung und ein zuvor bestandener, jetzt fehlgeschlagener Fall wurden getrennt ausgewiesen. |
| Wissen und Graph | Zwei Sätze mit je 60 synthetischen Fällen. Die lokale Zwei-Schritt-Abfrage beantwortete im Piloten die 20 Beziehungsfragen mit den beiden Belegen, die beiden einfachen Einzeldokumentsuchen enthielten sich. Die Daten sind für diesen Vergleich konstruiert. Ein realer Graphanbieter wurde damit nicht gemessen. |
| Browseransicht | Chromium lud die lokale React-Ansicht über Loopback. Modulkatalog, Rechte, Import zweier JSON-Berichte und der Filter für unveränderte Werte bestanden den Funktionstest. Auch die schmale Ansicht wurde geprüft. |
| GitHub-Workflowdateien | Beide Schemata und die Python-Prüfung bestanden. Zizmor meldete im lokalen Offline-Lauf keine aktiven Befunde und drei unterdrückte Hinweise. |

Für den Betrieb stehen der Import in eine echte n8n-Testinstanz mit den vorgesehenen Berechtigungen und ein Telefon-Gespräch mit den ausgewählten Modellen aus. Die Beispielwerte zur Audioqualität stammen aus synthetischen Protokollen. Eine GitHub-CI-Ausführung und ein externer Review sind eigene Nachweise.
