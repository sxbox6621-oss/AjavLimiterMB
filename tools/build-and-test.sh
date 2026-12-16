#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
P=plugins/AjavLimiterMB
B="$P/build"
export ZIG="${ZIG:-$(python3 -c 'import pathlib,ziglang; print(pathlib.Path(ziglang.__file__).parent/"zig")')}"
mkdir -p dist docs/validation docs/screenshots
python3 sdk/tools/build.py "$P" --target all --no-ui --no-validate
python3 tools/build_console.py | tee docs/validation/console-generation.log
python3 sdk/tools/validate.py "$P" --strict | tee docs/validation/validation.log
g++ -std=c++17 -O3 tests/dsp_audit.cpp -o "$B/dsp_audit"
"$B/dsp_audit" dist | tee docs/validation/dsp-audit.log
g++ -std=c++17 -O3 tests/invariants.cpp -o "$B/invariants"
"$B/invariants" | tee docs/validation/invariants.log
sdk/.sdk-tools/host_sim "$B/native/ajavlimitermb.so" test --seconds 3 --wav dist/host-render.wav | tee docs/validation/host-test.log
g++ -std=c++17 -O2 -Isdk/framework tests/telemetry.cpp -o "$B/telemetry" -ldl
"$B/telemetry" "$B/native/ajavlimitermb.so" > docs/validation/live-values.txt 2>docs/validation/telemetry.log
cat docs/validation/telemetry.log
python3 sdk/tools/preview_ui.py "$P" | tee docs/validation/console-preview.log
python3 tools/live_preview.py
cp "$B/preview"/TUI-*.png docs/screenshots/
cp "$B/preview-active/TUI-1-MAIN.png" docs/screenshots/07-main-live-dsp-preview.png
cp "$B/preview-active/TUI-5-AUTO.png" docs/screenshots/08-auto-live-dsp-preview.png
cp "$B/preview-active/TUI-6-METER.png" docs/screenshots/09-meter-live-dsp-preview.png
cp "$B/preview-active/TUI-4-XOVER.png" docs/screenshots/10-band-energy-live-dsp-preview.png
cp "$P/README.md" "$B/Ajav - VST - AjavLimiterMB/README.md"
cp sdk/LICENSE "$B/Ajav - VST - AjavLimiterMB/THIRD_PARTY_LICENSES.txt"
mkdir -p dist/binaries
cp "$B/Ajav - VST - AjavLimiterMB/VST/"*.so dist/binaries/
python3 sdk/tools/package.py "$P" --out dist
python3 - <<'PY'
from zipfile import ZipFile,ZIP_DEFLATED
from pathlib import Path
import hashlib
if not Path('dist/ajavlimitermb-1.0.0-audio-demos.zip').exists():
 with ZipFile('dist/ajavlimitermb-1.0.0-audio-demos.zip','w',ZIP_DEFLATED) as z:
  for p in sorted(Path('dist').glob('*.wav')):z.write(p,p.name)
for p in sorted(Path('dist').glob('*.zip')):
 with ZipFile(p) as z:
  assert z.testzip() is None
  if p.name.endswith('-mpc.zip'):assert sum(x.endswith('.so') for x in z.namelist())==2
Path('dist/SHA256SUMS').write_text(''.join(f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n' for p in sorted(Path('dist').glob('*.zip'))))
PY
