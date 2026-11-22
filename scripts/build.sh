#!/usr/bin/env bash
# Membangun ulang gambar, docx, dan pdf Milestone 1-3 ke folder out/.
# Milestone 3 membaca data/staging, jadi jalankan etl/run_etl.py lebih dulu.
# Langkah pdf memakai Microsoft Word (Windows) lewat finish.ps1.
set -e
cd "$(dirname "$0")"
mkdir -p ../out
python figs.py ../gambar
python figs_m3.py ../gambar
python m1.py ../gambar ../out/M1.docx
python m2.py ../gambar ../out/M2.docx
python m3.py ../gambar ../out/M3.docx
if command -v powershell >/dev/null 2>&1; then
  for m in M1 M2 M3; do
    powershell -NoProfile -ExecutionPolicy Bypass -File finish.ps1 \
      -file "$(cygpath -w "$PWD/../out/$m.docx" 2>/dev/null || echo "$PWD/../out/$m.docx")" \
      -pdf  "$(cygpath -w "$PWD/../out/$m.pdf"  2>/dev/null || echo "$PWD/../out/$m.pdf")"
  done
fi
