#!/bin/sh
# Gera o ZIP para baixar: uma pasta uno_cdr/ com o mod.ini dentro, como o jogo pede.
set -e
cd "$(dirname "$0")/.."
mkdir -p download
rm -f download/uno_cdr.zip
cp LICENSE uno_cdr/LICENSE.txt
python3 - <<'PY'
import os, zipfile
with zipfile.ZipFile("download/uno_cdr.zip", "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for d, _, fs in sorted(os.walk("uno_cdr")):
        for f in sorted(fs):
            z.write(os.path.join(d, f))
PY
rm uno_cdr/LICENSE.txt
ls -l download/uno_cdr.zip
