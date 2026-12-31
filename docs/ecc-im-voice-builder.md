# ECC im Codex Voice Agent Builder

**Entscheidung für 1.2.0.** Das Profil enthält die ECC-Anleitung `agent-harness-construction` vollständig, mit MIT-Lizenz und Herkunftsnachweis, im Builder-Skill `werkzeugvertrag`. Sie hilft, Eingaben, Antworten, Wiederholversuche und Abbruchbedingungen eines Werkzeugs zu entwerfen. Beispielsweise muss ein Buchungswerkzeug nach einem Timeout mit derselben Auftragskennung den Status feststellen können. Die Vorlage und ihre Tests setzen das Verhalten um.

| Gegenstand | Entscheidung und Beleg aus dem npm-Release 2.2.3 |
|---|---|
| Ausgewählte Anleitung | **PASS.** Die Datei enthält ausschließlich Erläuterungen zum Werkzeugdesign. Sie ruft keine Skripte oder Dienste auf. Die ausgelieferte Kopie und die Originallizenz haben dieselben SHA-256-Werte wie im veröffentlichten Paket. |
| Gesamtplugin | **REVIEW.** Das Manifest verweist auf `./skills/`, `./.mcp.json` und `./hooks/codex-hooks.json`. Im Release liegen 293 direkt unter `skills/` registrierbare Skill-Dateien. Die Beschreibung im Manifest nennt 281. Die übrigen Skills sind nicht einzeln freigegeben. |
| Start-Hook | Der Abschnitt `SessionStart` in `hooks/codex-hooks.json`, Zeilen 4–14, startet bei entsprechendem Hook-Vertrauen Node und den Session-Bootstrap. Laut Upstream-README werden dabei vorheriger Kontext und Paketmanager ermittelt. Für ein separates lokales Bautest-Profil ist dieser Zugriff entbehrlich. |
| Browser-MCP | `.mcp.json` enthält `npx -y chrome-devtools-mcp@1.10.1`. Bei Aktivierung kann Codex über den Server einen zum Debugging verbundenen Browser untersuchen. Der offline arbeitende Werkzeug-Skill braucht diesen Zugriff nicht. |

Geprüft wurden das veröffentlichte Paket mit SHA-512-Integritätswert aus npm, das Codex-Manifest, der Katalog, die Hook- und MCP-Deklarationen, die ausgewählte Textdatei und die Lizenz. Der Cloud-PC hat für den GitHub-Branch `affaan-m/ECC:main` HTTP 403 erhalten. Ein Abgleich dieser beweglichen Branchspitze ist deshalb offen. Die verwendete Ausgabe und die zugehörigen Hashes stehen beim Skill in `references/upstream.json`. Bei einem Update zuerst diese Dateien und Berechtigungen vergleichen, den Selbsttest wiederholen und eine neue Profilversion ausliefern.

[Veröffentlichter ECC-Release 2.2.3](https://www.npmjs.com/package/ecc-universal/v/2.2.3) · [Codex-Verzeichnis des Upstream-Projekts](https://github.com/affaan-m/ECC/tree/main/.codex-plugin)
