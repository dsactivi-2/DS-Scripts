# Prüfergebnisse · Codex Voice Agent Builder 1.3.0

Geprüft wurde die ZIP mit SHA-256 `a606d818a96d242f2af65c4e4677b9d11b754700d42ade13d7b4fbe08eb0d02f`. Die 79 Dateien im installierten Profil stimmen mit den Einträgen dieser ZIP überein. Der Bericht liegt neben dem Paket im Repository und bezieht sich auf genau diesen Archivinhalt.

| Prüfung | Beobachtetes Ergebnis |
|---|---|
| DS-Scripts-Projektprüfung | `bash plugins/ds-wizards/scripts/check.sh` erfolgreich. 91 lokale Tests, 83 Syntaxprüfungen, vier Plugin-Prüfungen, neun Archivprüfsummen sowie bytegleicher Neubau des Profil- und des Vorlagenarchivs. Auch die Python-Paketabhängigkeiten wurden geprüft. |
| Codex-Profil | Die Codex CLI 0.172.0-alpha.2 meldete über `skills/list` alle neun projektlokalen Skills als aktiv und keine lokalen Ladefehler. |
| Installation aus den beiden Marktplätzen | Zwei isolierte Linux-Container mit deaktiviertem Netzwerk installierten das Plugin unabhängig aus dem Git-Katalog und aus der Profil-ZIP. Beide meldeten 1.3.0. Im jeweiligen Installationscache bestanden Selbsttest und Wizard-Einstieg. |
| Moduländerung | Neun eigene Tests decken u. a. bedingte Importe, Zyklen, offene dynamische Importe und falsche Pfade ab. Beim Lookup-Modul der Vorlage fand der Scanner den direkten Verbraucher `voice_runtime/knowledge.py` und fünf nachgelagerte Dateien einschließlich `agent.py`. Im Dinko-Checkout `3c5b66fb0f85` ermittelte er für `dinko_kampagne/prompts.py` drei Testdateien einschließlich des Auflegetests. Dieser Dinko-Lauf erzeugte einen Prüfplan. |
| MCP-Konfiguration | Zwölf eigene Tests prüfen JSON/TOML, Versionsselektoren, ungeklärte Konfigurationen und ausgabefreie Behandlung der eingegebenen Werte. Die tatsächlichen `.mcp.json`-Dateien von ECC 2.2.3 und dem geprüften main meldeten je eine exakte direkte Version. Das gemischte Beispiel meldete wie vorgesehen einen beweglichen Eintrag sowie manuell zu prüfende Dienste. |
| Kostenrechnung | Neun eigene Tests, darunter Null-Erfolge, inkompatible Eingaben und ein isolierter Python-Aufruf. Vier synthetische Rückruffälle ergaben für Realtime 0,092 EUR und für die Kaskade 0,173 EUR je Erfolg. Die Tarife dienen als Rechenbeispiel. |
| Browseransicht | Chromium lud die lokale React-Ansicht. Die drei Werkzeuge wurden im Reiter **Prüfwerkzeuge** angezeigt. Modul- und Anbindungsansicht, Import zweier JSON-Berichte sowie Vergleichsfilter und schmale Ansicht funktionierten. |
| Herkunft und Automatisierung | Der reproduzierte ECC-Bericht war bytegleich mit `knowledge/ecc-vergleich.json`. Beide Workflow-Schemata sowie die Ruff-Prüfung von 49 Python-Dateien bestanden. Die lokale Zizmor-Prüfung meldete null aktive Befunde und drei unterdrückte Hinweise. |

Dieses Protokoll dokumentiert lokale Prüfungen. Ein Anbieterpreis, die Hörqualität, die Berechtigungen eines echten MCP-Dienstes und die Wirkung eines produktiven Webhooks benötigen Nachweise aus dem vorgesehenen Testsystem. Die Projektprüfung in GitHub Actions ist für PRs, Pushes auf `main` und manuelle Starts konfiguriert.
