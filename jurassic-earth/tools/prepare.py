"""Verify a fresh checkout and install independent working copies for rendering."""
import hashlib
import json
import shutil
from pathlib import Path

project = Path(__file__).resolve().parents[1]
scenes = project / 'scenes'
expected = [(s.split('  ')[0], project/s.split('  ')[1])
            for s in (scenes/'SHA256SUMS').read_text().splitlines() if s]
caches = json.loads((project/'documentation/cache_index.json').read_text())
for digest, src in expected + [(r['sha256'],project/r['path']) for r in caches]:
    if not src.is_file():
        raise SystemExit(f'Missing {src.name}. Run git lfs pull in a fresh checkout.')
    with src.open('rb') as handle:
        if hashlib.file_digest(handle, 'sha256').hexdigest() != digest:
            raise SystemExit(f'Unexpected content in {src.name}. Check for edits or run git lfs pull.')
print(f'Checked {len(expected)} scenes and {len(caches)} cache files.')
for folder in ['blender','checkpoints','logs','renders','previews','covers']:
    (project/folder).mkdir(exist_ok=True)
for _, src in expected:
    dst = project/'blender'/src.name
    if dst.exists():
        print('Keeping existing working file', dst.name)
        continue
    with src.open('rb') as original, dst.open('xb') as working:
        shutil.copyfileobj(original, working)
    print('Copied', src.name)
