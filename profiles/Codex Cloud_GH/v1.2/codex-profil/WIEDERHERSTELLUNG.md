# Codex Cloud_GH 1.2 auf einem neuen Cloud-PC

Das Cloud-Profil richtet die Zusammenarbeit mit Codex für GitHub ein. Für Sprachprojekte verweist es auf den separat versionierten Voice Agent Builder 1.3.5. Nach dem Entpacken liegen die beiden Profile im selben Workspace.

1. Lade `Codex Cloud_GH-v1.2.zip` und die zugehörige Datei `SHA256SUMS` aus demselben Stand von DS-Scripts herunter. [Downloads für Codex Cloud_GH 1.2](https://github.com/dsactivi-2/DS-Scripts/tree/codex-cloud-gh-v1.2/downloads)
2. Lade für Sprachprojekte die zweite ZIP in denselben Downloadordner. [Voice Agent Builder 1.3.5](https://github.com/dsactivi-2/DS-Scripts/blob/569d2318821e7676a63af7c7bf8f315e66ac6a8c/downloads/Codex-Voice-Agent-Builder-1.3.5.zip?raw=1)
3. Öffne ein Terminal in diesem Downloadordner. Prüfe erst das Cloud-Profil. Die folgende Zeile wählt seinen Eintrag aus der Prüfsummenliste. Auf dem Cloud-PC und auf macOS meldet `shasum` bei Erfolg den Dateinamen mit `OK`.

```bash
grep -E '^[0-9a-f]{64}  Codex Cloud_GH-v1\.2\.zip$' SHA256SUMS | shasum -a 256 -c -
```

Prüfe auch den Builder, wenn du ihn heruntergeladen hast.

```bash
printf '%s  %s\n' 'df34e25fcd87699d19f8ed63c4d7ae2fb565aa84147dfef4f87eecb88670f10e' 'Codex-Voice-Agent-Builder-1.3.5.zip' | shasum -a 256 -c -
```

Entpacke die geprüften ZIPs in den Workspace. `-n` erhält bei einem Namenskonflikt die vorhandene Datei. Falls du dort schon ein Profil hast, entpacke die neue ZIP zuerst in einen leeren Ordner und vergleiche die Arbeitsregeln und den Tracker.

```bash
unzip -n 'Codex Cloud_GH-v1.2.zip' -d /workspace
```

Für Sprachprojekte kommen diese zwei Befehle hinzu.

```bash
unzip -n 'Codex-Voice-Agent-Builder-1.3.5.zip' -d /workspace
bash /workspace/Codex-Voice-Agent-Builder-1.3.5/shell/voice-builder.sh selftest
```

Öffne Codex im Workspace für die Arbeit mit GitHub. Für ein Bauinterview starte `bash /workspace/Codex-Voice-Agent-Builder-1.3.5/shell/voice-builder.sh start`. Zugangsdaten für optionale externe Dienste richtest du in der Secret-Verwaltung des neuen Cloud-PCs ein.
