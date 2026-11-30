#!/usr/bin/env bash
# Export only exact tracked source versions, including the tests and docs.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
mkdir -p .scopus
stage=$(mktemp -d .scopus/source.XXXXXXXX)
trap 'rm -rf -- "$stage"' EXIT
while read -r component revision; do
    if [[ ! "$component" =~ ^(portal|contracts|signing|billing|documentation|api-tests)$ ||
          ! "$revision" =~ ^[0-9a-f]{40}$ ]]; then
        echo "Invalid components.lock entry: $component $revision" >&2
        exit 1
    fi
    if ! git cat-file -e "$revision^{commit}" 2>/dev/null; then
        echo "Missing commit $revision for $component. Fetch the component branch." >&2
        exit 1
    fi
    mkdir -- "$stage/$component"
    git archive "$revision" | tar -x -C "$stage/$component"
done < components.lock
python3 - "$stage" <<'PYTHON'
import json
import sys
from pathlib import Path
components = dict(line.split() for line in Path("components.lock").read_text().splitlines())
(Path(sys.argv[1]) / "version.json").write_text(json.dumps({
    "baseline": "Лінія teaching ISP v0", "apiVersion": "0.1.0",
    "schemaVersion": "1", "catalogVersion": "linea-v0-1", "components": components
}))
PYTHON
if [[ -e .scopus/source ]]; then
    mv -- .scopus/source "$stage.previous"
fi
mv -- "$stage" .scopus/source
if [[ -d "$stage.previous" ]]; then
    rm -rf -- "$stage.previous"
fi
