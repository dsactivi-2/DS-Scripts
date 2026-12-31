#!/usr/bin/env bash
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
export PYTHONDONTWRITEBYTECODE=1
python -m pip check
python -m unittest discover -s tests -v

python plugins/ds-engineering/tools/engineering.py verify .
for manifest in plugins/*/.codex-plugin/plugin.json; do
  python plugins/ds-engineering/tools/engineering.py plugin "${manifest%/.codex-plugin/plugin.json}"
done
(cd downloads && sha256sum --check SHA256SUMS)
python scripts/package_voice_builder.py --check
python scripts/package_voice_builder.py --plugin-resources --check
logdir=$(mktemp -d)
trap 'rm -rf -- "$logdir"' EXIT
DS_WIZARD_LOG_DIR="$logdir" python automation/repo_wizard.py --repo beispiel/demo --test true
