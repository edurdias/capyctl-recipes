#!/usr/bin/env bash
# Download and verify inputs only; never execute the engine or install packages.
set -euo pipefail
HERE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$HERE/.local"
MANIFEST="$HERE/artifacts.json"
TEMPORARIES=()

cleanup() {
    if ((${#TEMPORARIES[@]})); then rm -rf -- "${TEMPORARIES[@]}"; fi
}

verify_file() {
    local path=$1 digest=$2
    printf '%s  %s\n' "$digest" "$path" | sha256sum --check --status || {
        printf 'Checksum mismatch: %s (left unchanged)\n' "$path" >&2
        return 1
    }
}

fetch() {
    local path=$1 url=$2 digest=$3 temporary
    if [[ -e "$path" || -L "$path" ]]; then
        verify_file "$path" "$digest"
        return
    fi
    mkdir -p -- "$(dirname -- "$path")"
    temporary=$(mktemp "${path}.partial.XXXXXX")
    TEMPORARIES+=("$temporary")
    curl --fail --location --proto '=https' --tlsv1.2 --limit-rate 64M \
        --output "$temporary" "$url"
    verify_file "$temporary" "$digest"
    mv -- "$temporary" "$path"
}

# Shared with serve.sh: snapshots remain untouched; only the overlay uses links.
model_layout() {
    python3 - "$MANIFEST" "$ROOT" "$1" <<'PY'
import json
import os
from pathlib import Path
import sys
import tempfile

manifest = json.loads(Path(sys.argv[1]).read_text())
root = Path(sys.argv[2])
create = sys.argv[3] == 'create'
target = root / 'models' / ('target-' + manifest['models']['target']['revision'])
serve = root / 'models/serve'
links = {}
for entry in manifest['models']['target']['files']:
    path = Path(entry['path'])
    if len(path.parts) == 1 and path.suffix in ('.json', '.safetensors'):
        links[path.name] = target / path
for entry in manifest['models']['target']['files']:
    path = Path(entry['path'])
    if path.parts[0] == 'tokenizer-compat':
        links[path.name] = target / path
for path in links.values():
    if not path.is_file():
        sys.exit(f'Missing model input: {path}; run setup.sh')
drafter = root / 'models' / ('drafter-' + manifest['models']['drafter']['revision'])
for entry in manifest['models']['drafter']['files']:
    if not (drafter / entry['path']).is_file():
        sys.exit(f'Missing drafter input: {entry["path"]}; run setup.sh')
if not os.path.lexists(serve) and create:
    with tempfile.TemporaryDirectory(prefix='.serve-', dir=serve.parent) as temporary:
        overlay = Path(temporary) / 'serve'
        overlay.mkdir()
        for name, source in links.items():
            (overlay / name).symlink_to(os.path.relpath(source, serve))
        overlay.rename(serve)
if serve.is_symlink() or not serve.is_dir() or set(p.name for p in serve.iterdir()) != set(links):
    sys.exit('Missing or conflicting models/serve; no existing files were replaced')
for name, source in links.items():
    link = serve / name
    if not link.is_symlink() or link.resolve() != source.resolve():
        sys.exit(f'Conflicting overlay entry: {name}; left unchanged')
PY
}

setup_main() {
    while (($#)); do
        case "$1" in
            --root) [[ $# -ge 2 ]] || { echo '--root needs a directory' >&2; return 2; }; ROOT=$2; shift 2 ;;
            --help|-h) echo 'Usage: ./setup.sh [--root DIR]'; return ;;
            *) printf 'Unknown argument: %s\n' "$1" >&2; return 2 ;;
        esac
    done
    mkdir -p -- "$ROOT"
    ROOT=$(cd -- "$ROOT" && pwd)
    trap cleanup EXIT
    local rows url digest binary_digest path temporary
    rows=$(mktemp "$ROOT/.inputs.XXXXXX")
    TEMPORARIES+=("$rows")
    python3 - "$MANIFEST" > "$rows" <<'PY'
import json
from pathlib import Path
import sys
from urllib.parse import quote

m = json.loads(Path(sys.argv[1]).read_text())
r = m['release']
print(r['url'], r['sha256'], r['binary_sha256'], sep='\t')
for kind, model in m['models'].items():
    prefix = 'models/' + kind + '-' + model['revision'] + '/'
    for f in model['files']:
        url = 'https://huggingface.co/' + model['repository'] + '/resolve/' + model['revision'] + '/' + quote(f['path'], safe='/')
        print(prefix + f['path'], url, f['sha256'], sep='\t')
PY
    {
        IFS=$'\t' read -r url digest binary_digest
        fetch "$ROOT/downloads/release-v1.1.tar.gz" "$url" "$digest"
        if [[ ! -e "$ROOT/release" && ! -L "$ROOT/release" ]]; then
            temporary=$(mktemp -d "$ROOT/.release.XXXXXX")
            TEMPORARIES+=("$temporary")
            mkdir -- "$temporary/release"
            tar -xzf "$ROOT/downloads/release-v1.1.tar.gz" --strip-components=1 -C "$temporary/release"
            verify_file "$temporary/release/bin/tensorfold-native" "$binary_digest"
            mv -- "$temporary/release" "$ROOT/release"
        fi
        verify_file "$ROOT/release/bin/tensorfold-native" "$binary_digest"
        while IFS=$'\t' read -r path url digest; do
            printf 'Verifying %s\n' "$path"
            fetch "$ROOT/$path" "$url" "$digest"
        done
    } < "$rows"
    model_layout create
    printf 'Setup complete (engine not started). Root: %s\n' "$ROOT"
}

if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then setup_main "$@"; fi
