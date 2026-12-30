#!/usr/bin/env python3
"""Ein neues privates Repository mit Testjob, Reparaturworkflow und main-Ruleset erstellen."""
import argparse
import json
import re
import tempfile
from pathlib import Path
from wizard_common import ask, event, execute, run

KIT = "a130e0115ca5e161905e28990e8822531c38772e"
FILES = {"project-check.yml": ".github/workflows/project-check.yml",
         "pr-recovery.yml": ".github/workflows/pr-recovery.yml",
         "recover_pr.py": ".github/automation/recover_pr.py"}
RULE_NAME = "DS Wizard – main"


def rules():
    return {"name": RULE_NAME, "target": "branch", "enforcement": "active", "bypass_actors": [],
            "conditions": {"ref_name": {"include": ["refs/heads/main"], "exclude": []}},
            "rules": [{"type": "deletion"}, {"type": "non_fast_forward"},
                      {"type": "pull_request", "parameters": {"required_approving_review_count": 0,
                       "dismiss_stale_reviews_on_push": False, "require_code_owner_review": False,
                       "require_last_push_approval": False, "required_review_thread_resolution": True}},
                      {"type": "required_status_checks", "parameters": {
                        "strict_required_status_checks_policy": True, "required_status_checks": [
                            {"context": "Projektprüfung bestanden", "integration_id": 15368}]}}]}


def api(path, data=None, method=None):
    args = ["gh", "api", path]
    if method:
        args += ["-X", method]
    if data is not None:
        args += ["--input", "-"]
    output = run(args, payload=json.dumps(data) if data is not None else None, capture=True)
    return json.loads(output) if output else None


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", help="OWNER/NAME")
    p.add_argument("--test", help="Testbefehl für Ubuntu, inkl. benötigter Installation")
    p.add_argument("--source", type=Path, help="Optionaler Git-Checkout, dessen committierter Stand übernommen wird")
    p.add_argument("--policy", choices=["repair-close", "repair-open"], default="repair-close")
    p.add_argument("--apply", action="store_true")
    p.add_argument("--login", action="store_true")
    p.add_argument("--resume", action="store_true", help="Abgebrochene Einrichtung ab dem ersten Push fortsetzen")
    a = p.parse_args()
    if a.login:
        run(["gh", "auth", "login", "--hostname", "github.com", "--web"])
    repo = ask(a.repo, "GitHub-Repository (Owner/Name)")
    if not re.fullmatch(r"[\w-]+/[A-Za-z0-9][\w.-]*", repo, re.ASCII):
        raise ValueError("Repository muss Owner/Name sein.")
    test = ask(a.test, "Projekt-Testbefehl") if not a.resume else ""
    event(f"Plan für {repo}: privat, main, Pflichtcheck, {a.policy}.")
    if not a.apply:
        print("Vorschau. Zum Anlegen mit --apply starten. Testbefehl:", test)
        return
    run(["gh", "auth", "status", "--hostname", "github.com"])
    root = f"repos/{repo}"
    if not a.resume:
        with tempfile.TemporaryDirectory() as temp:
            kit, target = Path(temp)/"kit", Path(temp)/"target"
            run(["git","clone","--quiet","--no-checkout","https://github.com/dsactivi-2/my_workflows.git",str(kit)])
            if a.source:
                run(["git","clone","--no-local",str(a.source.resolve()),str(target)])
                run(["git","branch","-M","main"], cwd=target)
            else:
                run(["git","init","-b","main",str(target)])
            for src,dest in FILES.items():
                path = target/dest
                path.parent.mkdir(parents=True,exist_ok=True)
                with path.open("x") as f:
                    print(run(["git","show",f"{KIT}:repo-kit/{src}"],cwd=kit,capture=True),file=f)
            with (target/".github/project-test.sh").open("x") as f:
                print("set -euo pipefail",test,sep="\n",file=f)
            marker = target/".github/ds-wizard.json"
            with marker.open("x") as f:
                json.dump({"repo":repo,"kit":KIT}, f)
            run(["git","add","--",*FILES.values(),".github/project-test.sh",".github/ds-wizard.json"],cwd=target)
            run(["git","-c","user.name=DS Wizard","-c","user.email=wizard@users.noreply.github.com","commit","-m","ci: Tests und PR-Reparatur einrichten"],cwd=target)
            event("Erzeuge privates GitHub-Repository und übertrage main.")
            run(["gh","repo","create",repo,"--private"])
            run(["git","-c","credential.helper=","-c","credential.helper=!gh auth git-credential","push",f"https://github.com/{repo}.git","HEAD:refs/heads/main"],cwd=target)
    import base64
    marker = api(root+"/contents/.github/ds-wizard.json?ref=main")
    if json.loads(base64.b64decode(marker["content"])) != {"repo":repo,"kit":KIT}:
        raise ValueError("Kein passender Wizard-Marker auf main.")
    event("Aktiviere Fehlerregel und Branchschutz. Bei Abbruch nach dem Push --resume --apply verwenden.")
    run(["gh","variable","set","PR_FAILURE_POLICY","--repo",repo,"--body",a.policy])
    matches = [r for r in api(root+"/rulesets?includes_parents=false&per_page=100") if r["name"]==RULE_NAME]
    if matches:
        actual = api(root+"/rulesets/"+str(matches[0]["id"]))
        if any(actual.get(k)!=v for k,v in rules().items()):
            raise ValueError("Vorhandenes gleichnamiges Ruleset weicht ab. In GitHub prüfen.")
    else:
        actual = api(root+"/rulesets",rules())
    if actual.get("enforcement")!="active":
        raise ValueError("GitHub bestätigt kein aktives Ruleset.")
    event(f"Eingerichtet: https://github.com/{repo} – Ruleset {actual['id']}.")
    print("Für automatische Format-Commits: gh secret set PR_REPAIR_TOKEN --repo",repo)


if __name__ == "__main__":
    execute(main)
