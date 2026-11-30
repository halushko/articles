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
if [[ -e .scopus/source ]]; then
    mv -- .scopus/source "$stage.previous"
fi
mv -- "$stage" .scopus/source
if [[ -d "$stage.previous" ]]; then
    rm -rf -- "$stage.previous"
fi
