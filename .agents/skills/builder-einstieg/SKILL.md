---
name: builder-einstieg
description: Plane im DS-Scripts-Checkout einen deutschsprachigen Firmen-, Fach- oder Sprachagenten anhand eines Beispielgesprächs und überprüfbarer Abnahmekriterien.
---

Wenn Codex den Plugin-Skill `ds-agent-builder:agent-builder` anzeigt, nutze ihn für das Bauinterview und den Plan. Ohne Plugin führst du das Gespräch mit dieser Anleitung im Chat.

Frage zuerst nach Zielgruppe, Beispielgespräch, Sprache, erlaubten Quellen, möglichen Aktionen und Übergabe an Menschen. Ermittle, ob Text, Telefon oder beides gebraucht wird. Halte fehlende Angaben ausdrücklich offen.

Wähle die Fachmethode passend zum Auftrag. Verkauf klärt Bedarf und akzeptiert ein Nein. Support reproduziert ein Problem und dokumentiert den nächsten Schritt. Research sammelt datierte Belege und Gegenbelege. Umfragen verwenden konsistente Fragen und respektieren Überspringen und Abbruch. Rezeption prüft Zuständigkeit, Hotelrezeption zusätzlich Buchungsstatus und Verfügbarkeit im Hotelverwaltungssystem. Medizinische Rezeption bearbeitet organisatorische Anliegen und übergibt klinische Fragen an Fachpersonal.

Trenne im Plan Rolle, fachliche Quellen, Gesprächsverhalten und Aktionsrechte. Lege für native Sprache und Kaskade denselben Hörtest zugrunde.

Ordne stabile Fakten den freigegebenen Dokumenten zu, aktuelle Vorgänge dem Fachsystem und den Gesprächsfaden der Sitzung. Schlage Graph-Memory nur für wiederkehrende Beziehungsfragen mit messbarem Zusatznutzen vor. Ergänze für jede reale Anbindung Datenumfang, Leserechte, Fehlerfall und Testzugang. Dokumentiere für Schreibaktionen Bestätigung, Wiederholschutz und Erfolgskriterium.

Schließe die Planung im Chat mit Abnahmefällen ab, darunter eine fachlich richtige Antwort, fehlendes Wissen, ein widersprüchliches Dokument, eine Unterbrechung und ein Toolfehler. Erst bei einem ausdrücklichen Bauauftrag mit Zielordner erstellst oder erweiterst du dort ein Profil mit AGENTS.md, freigegebenem Wissen und Abnahmefällen. Für Audio prüfst du dann die Optionen von `python3 automation/agent_wizard.py --help` und die SDK-Version. Benenne beim Bau, welche Fälle tatsächlich geprüft wurden.
