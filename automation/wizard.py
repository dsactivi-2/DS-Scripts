#!/usr/bin/env python3
"""Gemeinsames Startmenü der DS-Wizards."""

from pathlib import Path
import sys
from wizard_common import ask, execute, run


def main():
    print(
        "1  GitHub-Login\n2  Repository planen\n3  Repository erstellen\n4  Repo-Einrichtung fortsetzen"
        "\n5  LiveKit-Login\n6  Agent anlegen\n7  Agent bearbeiten\n8  Profil prüfen"
        "\n9  Agent bauen\n10 Deploy planen\n11 Deploy ausführen"
    )
    option = ask(None, "Nummer")
    if option == "1":
        run(["gh", "auth", "login", "--hostname", "github.com", "--web"])
        return
    repo = {"2": [], "3": ["--apply"], "4": ["--resume", "--apply"]}
    agent = {
        "5": ["login"],
        "6": ["new"],
        "7": ["edit"],
        "8": ["check"],
        "9": ["build"],
        "10": ["deploy"],
        "11": ["deploy", "--apply"],
    }
    if option in repo:
        script, args = "repo_wizard.py", repo[option].copy()
        if option != "4":
            source = input(
                "Optionaler lokaler Git-Projektordner (leer für neues Projekt): "
            ).strip()
            if source:
                args += ["--source", source]
        policy = ask(
            None, "Bei erneutem Fehler: repair-close oder repair-open", "repair-close"
        )
        args += ["--policy", policy]
    elif option in agent:
        script, args = "agent_wizard.py", agent[option].copy()
        if option == "6":
            template = input("Optionales Voice-Profil oder Fachprofil (Versionsordner oder profile.json): ").strip()
            if template:
                args += ["--from-profile", template]
    else:
        raise ValueError("Ungültige Menüauswahl.")
    run([sys.executable, str(Path(__file__).with_name(script)), *args])


if __name__ == "__main__":
    execute(main)
