#!/usr/bin/env python3
"""Ein neues privates Repository mit Testjob, Reparaturworkflow und main-Ruleset erstellen."""

import base64
import argparse
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path
from wizard_common import ask, event, execute, run

KIT = "94da86a4142644ce2307c4f56a0e4240912d9f18"
PREVIOUS_KIT = "a130e0115ca5e161905e28990e8822531c38772e"
FILES = {
    "repo-kit/project-check.yml": ".github/workflows/project-check.yml",
    "repo-kit/pr-recovery.yml": ".github/workflows/pr-recovery.yml",
    "repo-kit/recover_pr.py": ".github/automation/recover_pr.py",
    "scripts/sync_repo.py": "scripts/sync_repo.py",
    ".github/workflows/inventory.yml": ".github/workflows/inventory.yml",
}
RULE_NAME = "DS Wizard – main"


def install_kit(kit, target):
    missing = {}
    for src, dest in FILES.items():
        path = target / dest
        if path.is_symlink() or any(parent.is_symlink() or (parent.exists() and not parent.is_dir())
                                    for parent in path.parents):
            raise ValueError(f"Unsicheres Vorlagenziel: {dest}")
        try:
            content = subprocess.check_output(["git", "show", f"{KIT}:{src}"], cwd=kit)
        except subprocess.CalledProcessError as exc:
            raise ValueError(f"Vorlage {src} fehlt im Kit {KIT}.") from exc
        if path.exists():
            if not path.is_file() or path.read_bytes() != content:
                raise ValueError(f"Vorlagenkonflikt im Quellrepository: {dest}")
        else:
            missing[path] = content
    for path, content in missing.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as f:
            f.write(content)


def validate_marker(marker, repo):
    if marker == {"repo": repo, "kit": PREVIOUS_KIT}:
        raise ValueError(f"Älteres Repo-Kit erkannt. Vor --resume die Vorlagen und den Marker auf {KIT} aktualisieren.")
    if marker != {"repo": repo, "kit": KIT}:
        raise ValueError("Kein passender Wizard-Marker auf main.")


def rules():
    return {
        "name": RULE_NAME,
        "target": "branch",
        "enforcement": "active",
        "bypass_actors": [],
        "conditions": {"ref_name": {"include": ["refs/heads/main"], "exclude": []}},
        "rules": [
            {"type": "deletion"},
            {"type": "non_fast_forward"},
            {
                "type": "pull_request",
                "parameters": {
                    "required_approving_review_count": 0,
                    "dismiss_stale_reviews_on_push": False,
                    "require_code_owner_review": False,
                    "require_last_push_approval": False,
                    "required_review_thread_resolution": True,
                },
            },
            {
                "type": "required_status_checks",
                "parameters": {
                    "strict_required_status_checks_policy": True,
                    "required_status_checks": [
                        {"context": "Projektprüfung bestanden", "integration_id": 15368}
                    ],
                },
            },
        ],
    }


def api(path, data=None, method=None):
    args = ["gh", "api", path]
    if method:
        args += ["-X", method]
    if data is not None:
        args += ["--input", "-"]
    output = run(
        args, payload=json.dumps(data) if data is not None else None, capture=True
    )
    return json.loads(output) if output else None


def contains_rule(actual, expected):
    """GitHub may add defaults or reorder rules when reading them back."""
    if isinstance(expected, dict):
        return isinstance(actual, dict) and all(
            contains_rule(actual.get(k), v) for k, v in expected.items()
        )
    if isinstance(expected, list):
        return (
            isinstance(actual, list)
            and len(actual) == len(expected)
            and all(any(contains_rule(a, e) for a in actual) for e in expected)
        )
    return actual == expected


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", help="OWNER/NAME")
    p.add_argument(
        "--test", help="Testbefehl für Ubuntu, inkl. benötigter Installation"
    )
    p.add_argument(
        "--source",
        type=Path,
        help="Optionaler Git-Checkout, dessen committierter Stand übernommen wird",
    )
    p.add_argument(
        "--policy", choices=["repair-close", "repair-open"], default="repair-close"
    )
    p.add_argument("--apply", action="store_true")
    p.add_argument("--login", action="store_true")
    p.add_argument(
        "--resume",
        action="store_true",
        help="Abgebrochene Einrichtung ab dem ersten Push fortsetzen",
    )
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
    state = (
        Path(
            os.getenv("DS_WIZARD_STATE_DIR", str(Path.home() / ".ds-wizard" / "state"))
        )
        / repo
    )
    bundle = state / "initial.bundle"
    url = f"https://github.com/{repo}.git"
    if not a.resume:
        if state.exists():
            raise ValueError(
                f"Vorhandener Einrichtungsstand in {state}. --resume prüfen."
            )
        with tempfile.TemporaryDirectory() as temp:
            kit, target = Path(temp) / "kit", Path(temp) / "target"
            run(
                [
                    "git",
                    "clone",
                    "--quiet",
                    "--no-checkout",
                    "https://github.com/dsactivi-2/my_workflows.git",
                    str(kit),
                ]
            )
            if a.source:
                run(
                    ["git", "clone", "--no-local", str(a.source.resolve()), str(target)]
                )
                run(["git", "branch", "-M", "main"], cwd=target)
            else:
                run(["git", "init", "-b", "main", str(target)])
            install_kit(kit, target)
            if not (target / "README.md").exists():
                with (target / "README.md").open("x") as f:
                    print("# " + repo.split("/")[-1], file=f)
            with (target / ".github/project-test.sh").open("x") as f:
                print("set -euo pipefail", test, sep="\n", file=f)
            marker = target / ".github/ds-wizard.json"
            with marker.open("x") as f:
                json.dump({"repo": repo, "kit": KIT}, f)
            run(
                [
                    "git",
                    "add",
                    "--",
                    *FILES.values(),
                    "README.md",
                    ".github/project-test.sh",
                    ".github/ds-wizard.json",
                ],
                cwd=target,
            )
            run(
                [
                    "git",
                    "-c",
                    "user.name=DS Wizard",
                    "-c",
                    "user.email=wizard@users.noreply.github.com",
                    "commit",
                    "-m",
                    "ci: Tests und PR-Reparatur einrichten",
                ],
                cwd=target,
            )
            event("Erzeuge privates GitHub-Repository und übertrage main.")
            state.mkdir(mode=0o700, parents=True, exist_ok=False)
            run(
                ["git", "bundle", "create", str(bundle.resolve()), "refs/heads/main"],
                cwd=target,
            )
            run(["gh", "repo", "create", repo, "--private"])
            (state / "created").write_text(repo)
            run(
                [
                    "git",
                    "-c",
                    "credential.helper=",
                    "-c",
                    "credential.helper=!gh auth git-credential",
                    "push",
                    url,
                    "HEAD:refs/heads/main",
                ],
                cwd=target,
            )
    elif bundle.is_file() and (state / "created").is_file():
        refs = run(["git", "ls-remote", url, "refs/heads/main"], capture=True)
        if not refs:
            with tempfile.TemporaryDirectory() as tmp:
                run(["git", "clone", "-b", "main", str(bundle.resolve()), tmp])
                validate_marker(json.loads((Path(tmp) / ".github/ds-wizard.json").read_text(encoding="utf-8")), repo)
                run(
                    [
                        "git",
                        "-c",
                        "credential.helper=",
                        "-c",
                        "credential.helper=!gh auth git-credential",
                        "push",
                        url,
                        "HEAD:refs/heads/main",
                    ],
                    cwd=tmp,
                )
    marker = api(root + "/contents/.github/ds-wizard.json?ref=main")
    validate_marker(json.loads(base64.b64decode(marker["content"])), repo)
    if api(root)["default_branch"] != "main":
        api(root, {"default_branch": "main"}, method="PATCH")
    event(
        "Aktiviere Fehlerregel und Branchschutz. Bei Abbruch nach dem Push --resume --apply verwenden."
    )
    run(
        [
            "gh",
            "variable",
            "set",
            "PR_FAILURE_POLICY",
            "--repo",
            repo,
            "--body",
            a.policy,
        ]
    )
    matches = [
        r
        for r in api(root + "/rulesets?includes_parents=false&per_page=100")
        if r["name"] == RULE_NAME
    ]
    if matches:
        actual = api(root + "/rulesets/" + str(matches[0]["id"]))
        if not contains_rule(actual, rules()):
            raise ValueError(
                "Vorhandenes gleichnamiges Ruleset weicht ab. In GitHub prüfen."
            )
    else:
        actual = api(root + "/rulesets", rules())
    if actual.get("enforcement") != "active":
        raise ValueError("GitHub bestätigt kein aktives Ruleset.")
    event(f"Eingerichtet: https://github.com/{repo} – Ruleset {actual['id']}.")
    print("Für automatische Format-Commits: gh secret set PR_REPAIR_TOKEN --repo", repo)


if __name__ == "__main__":
    execute(main)
