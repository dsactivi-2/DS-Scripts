# Downloadpakete

## Codex Voice Agent Builder

[Codex-Voice-Agent-Builder-1.3.5.zip](Codex-Voice-Agent-Builder-1.3.5.zip) aktualisiert die Prüfung bestehender Rückrufdaten und den Build der lokalen Berichtsansicht. [Start auf dem Mac](../docs/voice-builder-profil.md) · [Prüfbericht 1.3.5](../docs/pruefbericht-voice-builder-1.3.5.md)

[Codex-Voice-Agent-Builder-1.3.4.zip](Codex-Voice-Agent-Builder-1.3.4.zip) unterstützt einzelne Namen und Listen für die Freigabe von Datenbankregeln beim Upgrade. [Start auf dem Mac](../docs/voice-builder-profil.md) · [Prüfbericht 1.3.4](../docs/pruefbericht-voice-builder-1.3.4.md)

[Codex-Voice-Agent-Builder-1.3.3.zip](Codex-Voice-Agent-Builder-1.3.3.zip) enthält den aktualisierten Skill-Selbsttest und die Migration für bestehende Rückrufdatenbanken. [Start auf dem Mac](../docs/voice-builder-profil.md) · [Prüfbericht 1.3.3](../docs/pruefbericht-voice-builder-1.3.3.md)

[Codex-Voice-Agent-Builder-1.3.2.zip](Codex-Voice-Agent-Builder-1.3.2.zip) verbindet die modulare Sprachvorlage mit den Korrekturen aus dem LiveKit-Wizard. [Start auf dem Mac](../docs/voice-builder-profil.md) · [Bedienung des Wizards](../docs/agent-wizard.md) · [Prüfbericht 1.3.2](../docs/pruefbericht-voice-builder-1.3.2.md)

[Codex-Voice-Agent-Builder-1.3.1.zip](Codex-Voice-Agent-Builder-1.3.1.zip) enthält den korrigierten Builder mit neun Skills, den lokalen Werkzeugen und der aktualisierten Rückrufintegration. [Mac-Start und Bedienung](../docs/voice-builder-profil.md) · [Korrekturen und Prüfungen](../docs/pruefbericht-voice-builder-1.3.1.md)

[Codex-Voice-Agent-Builder-1.3.0.zip](Codex-Voice-Agent-Builder-1.3.0.zip) enthält neun projektlokale Skills, Shell-Befehle, Werkzeuge, Vorlagen, ADR und Issue-Tracker. Neu sind die Modulprüfung, die MCP-Prüfung und der Kostenvergleich. [Bedienung und Selbsttest](../docs/voice-builder-profil.md) · [Prüfbericht 1.3.0](../docs/pruefbericht-voice-builder-1.3.0.md)

Vorgängerversion: [Codex-Voice-Agent-Builder-1.2.0.zip](Codex-Voice-Agent-Builder-1.2.0.zip) enthält das lokale Entwicklungsprofil, seine sechs Skills, die modularen Vorlagen, die Browseransicht und die Werkzeuge für Training und Vergleiche. [Bedienung und Selbsttest](../docs/voice-builder-profil.md)

## Aktueller Prüfstand

- [DS-Scripts-9b9a91d9edee.zip](DS-Scripts-9b9a91d9edee.zip) · Wizards 1.3.2, DevOps 1.0.5 und Engineering 1.1.5 aus [Commit 9b9a91d9edee](https://github.com/dsactivi-2/DS-Scripts/commit/9b9a91d9edee5a2621a01dcd307c85c0cc7d5151)
- [my_workflows-6382a06a4699.zip](my_workflows-6382a06a4699.zip)
- [voice-hormones-und-berater-f29234dbfefe.zip](voice-hormones-und-berater-f29234dbfefe.zip)

Das Hormonpaket enthält das Runtime-Wheel sowie die Plugin- und Skill-Archive für die Entwicklung. Das DS-Scripts-Archiv enthält die Python-3.13-Sprachvorlage, DevOps 1.0.5 mit geprüftem kubeadm-Pfad und beiden K3s-Beitrittsformen, Engineering 1.1.5 mit feldbezogenen Manifestdiagnosen und Unicode-Leerzeichen in der Planung sowie die [Prüfbelege zu PR 5](../docs/pruefung-pr5.md).

Du kannst die DS-Scripts-ZIP aus einem Git-Checkout bytegleich reproduzieren.

```bash
git archive --format=zip --prefix=DS-Scripts/ --output=DS-Scripts-9b9a91d9edee.zip 9b9a91d9edee5a2621a01dcd307c85c0cc7d5151 -- . ':(exclude)downloads'
```

## Frühere Stände

- [DS-Scripts-7abde8c6d2c6.zip](DS-Scripts-7abde8c6d2c6.zip) · Wizards 1.3.2, DevOps 1.0.5 und Engineering 1.1.4 aus [Commit 7abde8c6d2c6](https://github.com/dsactivi-2/DS-Scripts/commit/7abde8c6d2c6a1fe3ef61345c024b64bb2748b65)
- [DS-Scripts-acae406c3d36.zip](DS-Scripts-acae406c3d36.zip) · Wizards 1.3.2, DevOps 1.0.4 und Engineering 1.1.4 aus [Commit acae406c3d36](https://github.com/dsactivi-2/DS-Scripts/commit/acae406c3d369e5db8ea9c5a05385a0395357ee6)
- [DS-Scripts-778f9c4a9157.zip](DS-Scripts-778f9c4a9157.zip) · Wizards 1.3.1, DevOps 1.0.3 und Engineering 1.1.3 aus [Commit 778f9c4a9157](https://github.com/dsactivi-2/DS-Scripts/commit/778f9c4a91571385e55afe95c41654593ab901ed)

- [DS-Scripts-c54058098572.zip](DS-Scripts-c54058098572.zip) · vorheriger geprüfter DS-Scripts-Quellstand

| Paket | Inhalt | Git-Quelle |
| --- | --- | --- |
| [DS-Scripts-v1.zip](DS-Scripts-v1.zip) | Wizard-Menü, GitHub- und LiveKit-Wizards, Agentenvorlage, Tests und Anleitungen | [ff49d213099376abd5f0335f82f48c89b5bcdd90](https://github.com/dsactivi-2/DS-Scripts/tree/ff49d213099376abd5f0335f82f48c89b5bcdd90) |
| [agent-workflows-v1.zip](agent-workflows-v1.zip) | Agenteninventar, fünf Rollen, wiederverwendbarer PR-Workflow, Repo-Kit und alle Einzelvorlagen | [48acb0174cb9e4526ad01b9d70be794f8a468c92](https://github.com/dsactivi-2/my_workflows/tree/48acb0174cb9e4526ad01b9d70be794f8a468c92) |

Nach dem Herunterladen der beiden Archive und der Datei SHA256SUMS im selben Ordner mit `sha256sum -c SHA256SUMS` prüfen. Unter macOS funktioniert `shasum -a 256 -c SHA256SUMS`. Die ZIPs enthalten die versionierten Dateien des jeweiligen Quellstands.
- [DS-Scripts-59d92ae45b1d.zip](DS-Scripts-59d92ae45b1d.zip) · geprüfter Quellstand `59d92ae45b1d`
- [my_workflows-b0e3da1d3f82.zip](my_workflows-b0e3da1d3f82.zip) · geprüfter Quellstand `b0e3da1d3f82`
