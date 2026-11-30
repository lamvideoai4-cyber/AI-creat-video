#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p out
export CIT_DIR="$PWD/vendor/cit"
export LOCALAPPDATA="$PWD/out/cit-data"
export CIT_MODEL='VieNeu-TTS-v3-Turbo d3 (fp32)'
export PYTHONUNBUFFERED=1
export OMP_NUM_THREADS=4
export OPENBLAS_NUM_THREADS=4
project_root="$PWD"
stem="${OUTPUT_STEM:-sample}"
entry="${VIDEO_ENTRY:-index.tsx}"
started=$(date +%s)
start_stamp=$(date -u +%FT%TZ)
python_bin="$CIT_DIR/.venv/bin/python"
"$python_bin" start_cit.py > out/cit.log 2>&1 &
cit_pid=$!
monitor_pid=''
cleanup() {
  kill "$cit_pid" 2>/dev/null || true
  if [ -n "$monitor_pid" ]; then kill "$monitor_pid" 2>/dev/null || true; fi
}
trap cleanup EXIT
(
  while kill -0 "$cit_pid" 2>/dev/null; do
    python3 - <<'PY'
import json, time
from pathlib import Path
data = {p[0].rstrip(':'): int(p[1]) for line in Path('/proc/meminfo').read_text().splitlines() if len(p := line.split()) >= 2 and p[1].isdigit()}
print(json.dumps({'unix_time':time.time(),'system_used_mb':round((data['MemTotal']-data['MemAvailable'])/1024,1)}), flush=True)
PY
    sleep 5
  done
) > out/memory.jsonl &
monitor_pid=$!
if ! "$python_bin" generate_sample.py; then
  tail -100 out/cit.log
  exit 1
fi
mkdir -p vendor/remotion/src/Phase1
cp "$entry" vendor/remotion/src/Phase1/index.tsx
render_started=$(date +%s)
(
  cd vendor/remotion
  npx remotion render src/Phase1/index.tsx Phase1 "$project_root/out/$stem.mp4" \
    --props="$project_root/out/props.json" --codec=h264 --audio-codec=aac --crf=23 --concurrency=2
  npx remotion still src/Phase1/index.tsx Phase1 "$project_root/out/thumbnail.png" \
    --props="$project_root/out/props.json" --frame=45
)
export RENDER_SECONDS=$(($(date +%s)-render_started))
export TOTAL_SECONDS=$(($(date +%s)-started))
export START_STAMP="$start_stamp"
python3 - <<'PY'
import json, os, platform
from pathlib import Path
p = Path('out/metrics.json')
d = json.loads(p.read_text())
memory = [json.loads(line)['system_used_mb'] for line in Path('out/memory.jsonl').read_text().splitlines()]
d.update({'render_and_thumbnail_seconds':int(os.environ['RENDER_SECONDS']),
          'pipeline_seconds_excluding_install':int(os.environ['TOTAL_SECONDS']),
          'started_at_utc':os.environ['START_STAMP'], 'cpu_logical_count':os.cpu_count(),
          'peak_sampled_system_used_mb':max(memory, default=None),
          'host':platform.platform(), 'github_run_id':os.getenv('GITHUB_RUN_ID'),
          'upstream_cit_sha':Path('out/cit-sha.txt').read_text().strip(),
          'upstream_remotion_sha':Path('out/remotion-sha.txt').read_text().strip()})
p.write_text(json.dumps(d, ensure_ascii=False, indent=2))
PY
python3 verify_output.py

