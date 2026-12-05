#!/usr/bin/env bash
# Optional CPU-only C++ build matching the typed-probe inputs; no engine build.
# Uses existing python3, curl, tar, sha256sum and GCC c++ (13.3.0 in the probe).
# Does not install a compiler, CUDA, Zig, CMake, or any system packages.
set -euo pipefail
HERE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=setup.sh
source "$HERE/setup.sh"
while (($#)); do
    case "$1" in
        --root) [[ $# -ge 2 ]] || { echo '--root needs a directory' >&2; exit 2; }; ROOT=$2; shift 2 ;;
        --help|-h) echo 'Usage: ./setup-grammar.sh [--root DIR]'; exit 0 ;;
        *) printf 'Unknown argument: %s\n' "$1" >&2; exit 2 ;;
    esac
done
command -v c++ >/dev/null || { echo 'Existing GCC c++ compiler required; nothing installed' >&2; exit 1; }
mkdir -p -- "$ROOT"
ROOT=$(cd -- "$ROOT" && pwd)
trap cleanup EXIT
WORK=$(mktemp -d "$ROOT/.grammar.XXXXXX")
TEMPORARIES+=("$WORK")
python3 - "$MANIFEST" > "$WORK/sources.tsv" <<'PY'
import json
from pathlib import Path
import sys
for source in json.loads(Path(sys.argv[1]).read_text())['grammar_sources']:
    print(source['name'], source['url'], source['sha256'], sep='\t')
PY
while IFS=$'\t' read -r name url digest; do
    archive="$ROOT/downloads/grammar-$name.tar.gz"
    fetch "$archive" "$url" "$digest"
    mkdir -- "$WORK/$name"
    tar -xzf "$archive" --strip-components=1 -C "$WORK/$name"
done < "$WORK/sources.tsv"
# The xgrammar archive has an empty dlpack submodule directory.
rmdir -- "$WORK/xgrammar/3rdparty/dlpack"
mv -- "$WORK/dlpack" "$WORK/xgrammar/3rdparty/dlpack"
python3 - "$MANIFEST" "$WORK" <<'PY'
import ctypes
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

manifest = json.loads(Path(sys.argv[1]).read_text())
work = Path(sys.argv[2])
xg = work / 'xgrammar'
tf = work / 'tensorfold-source'
dlp = xg / '3rdparty/dlpack'
roots = {'xgrammar': xg, 'tensorfold': tf, 'dlpack': dlp}
for name, files in manifest['grammar_files'].items():
    for entry in files:
        path = roots[name] / entry['path']
        if hashlib.sha256(path.read_bytes()).hexdigest() != entry['sha256']:
            sys.exit(f'Grammar source checksum mismatch: {name}/{entry["path"]}')
sources = sorted(p for p in (xg / 'cpp').rglob('*.cc') if 'tvm_ffi' not in p.relative_to(xg / 'cpp').parts)
sources += [tf / 'zig/src/grammar/tf_grammar.cc', tf / 'zig/src/grammar/tf_budget.cc']
flags = ['-std=c++17', '-O3', '-DNDEBUG', '-DXGRAMMAR_ENABLE_CPPTRACE=0',
         '-fexceptions', '-fPIC', '-pthread', '-w',
         f'-ffile-prefix-map={xg}=xgrammar', f'-ffile-prefix-map={tf}=tensorfold',
         '-I' + str(xg / 'include'), '-I' + str(xg / '3rdparty/picojson'),
         '-I' + str(dlp / 'include'), '-I' + str(xg / 'cpp')]
objects = []
for index, source in enumerate(sources):
    obj = work / f'{index:03d}.o'
    subprocess.run(['c++', *flags, '-c', str(source), '-o', str(obj)], check=True)
    objects.append(str(obj))
    print(f'Compiled {index + 1}/{len(sources)}: {source.name}', flush=True)
library = work / 'libtfgrammar.so'
subprocess.run(['c++', '-shared', '-pthread', '-Wl,--no-undefined',
                '-Wl,-soname,libtfgrammar.so', *objects, '-o', str(library)], check=True)
loaded = ctypes.CDLL(str(library), mode=os.RTLD_NOW | os.RTLD_LOCAL)
consumer = (tf / 'zig/src/core/lanes/grammar.zig').read_text()
block = consumer.split('const Fns = struct {', 1)[1].split('\n};', 1)[0]
symbols = re.findall(r'^\s+(\w+):', block, re.M)
for name in symbols:
    getattr(loaded, 'tfg_' + name)
(work / 'libtfgrammar.so.sha256').write_text(hashlib.sha256(library.read_bytes()).hexdigest() + '\n')
receipt = {'sources': manifest['grammar_sources'],
           'compiler': subprocess.check_output(['c++', '--version'], text=True).splitlines()[0],
           'library_sha256': hashlib.sha256(library.read_bytes()).hexdigest(),
           'abi_symbols_checked': ['tfg_' + name for name in symbols]}
(work / 'build.json').write_text(json.dumps(receipt, indent=2) + '\n')
PY
mkdir -p -- "$ROOT/grammar/lib"
mv -- "$WORK/libtfgrammar.so" "$WORK/libtfgrammar.so.sha256" "$ROOT/grammar/lib/"
mv -- "$WORK/build.json" "$ROOT/grammar/build.json"
printf 'Optional grammar built separately. Enable with ./serve.sh --grammar [--root DIR].\n'
