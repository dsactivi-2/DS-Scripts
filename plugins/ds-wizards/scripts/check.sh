#!/usr/bin/env bash
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
export PYTHONDONTWRITEBYTECODE=1
python -m pip check
python -m unittest discover -s tests -v

while IFS= read -r -d '' file; do
  case "$file" in
    *.js) node --check "$file" ;;
    *.sh) bash -n "$file" ;;
    *.json) python -m json.tool "$file" > /dev/null ;;
    *.py) python -c 'import ast, pathlib, sys; ast.parse(pathlib.Path(sys.argv[1]).read_bytes(), sys.argv[1])' "$file" ;;
  esac
done < <(git ls-files -z)
(cd downloads && sha256sum --check SHA256SUMS)
logdir=$(mktemp -d)
trap 'rm -rf -- "$logdir"' EXIT
DS_WIZARD_LOG_DIR="$logdir" python automation/repo_wizard.py --repo beispiel/demo --test true
