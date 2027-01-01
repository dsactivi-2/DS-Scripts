#!/usr/bin/env python3
"""Ein neues privates Repository mit Testjob, Reparaturworkflow und main-Ruleset erstellen."""

import base64
import argparse
import json
import os
import re
import tempfile
import sys
from pathlib import Path
from wizard_common import ask, event, execute, run

KIT = "a130e0115ca5e161905e28990e8822531c38772e"
LABEL_KIT = "7320698b0f6c15965f8994f262dfe2e3ac0305c9"
FILES = {
    "project-check.yml": ".github/workflows/project-check.yml",
    "pr-recovery.yml": ".github/workflows/pr-recovery.yml",
    "recover_pr.py": ".github/automation/recover_pr.py",
}
RULE_NAME = "DS Wizard – main"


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


def sync_labels(repo, apply):
    """Fetch just the audited label tool and manifest at an immutable revision."""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for name in ("scripts/setup_labels.py", "config/labels.yml"):
            path = root / name
            path.parent.mkdir()
            content = api(f"repos/dsactivi-2/my_workflows/contents/{name}?ref={LABEL_KIT}")
            path.write_bytes(base64.b64decode(content["content"]))
        cmd = [sys.executable, "-I", str(root / "scripts/setup_labels.py"), "--repo", repo]
        run(cmd + (["--apply"] if apply else []))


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
    labels = p.add_mutually_exclusive_group()
    labels.add_argument("--with-labels", action="store_true", help="Agentenlabels nach Einrichtung abgleichen")
    labels.add_argument("--labels-only", action="store_true", help="Nur Labels eines bestehenden Repos abgleichen")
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
    if a.labels_only:
        if a.resume or a.source or a.test:
            p.error("--labels-only ist nur für den Label-Abgleich bestimmt")
        sync_labels(repo, a.apply)
        return
    if a.with_labels:
        print("Agentenlabels nach Einrichtung abgleichen, Version", LABEL_KIT)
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
            for src, dest in FILES.items():
                path = target / dest
                if any(parent.is_symlink() for parent in path.parents):
                    raise ValueError(f"Unsicheres Vorlagenziel: {dest}")
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open("x") as f:
                    print(
                        run(
                            ["git", "show", f"{KIT}:repo-kit/{src}"],
                            cwd=kit,
                            capture=True,
                        ),
                        file=f,
                    )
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
    if json.loads(base64.b64decode(marker["content"])) != {"repo": repo, "kit": KIT}:
        raise ValueError("Kein passender Wizard-Marker auf main.")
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
    if a.with_labels:
        sync_labels(repo, True)
    event(f"Eingerichtet: https://github.com/{repo} – Ruleset {actual['id']}.")
    print("Für automatische Format-Commits: gh secret set PR_REPAIR_TOKEN --repo", repo)


if __name__ == "__main__":
    execute(main)
