"""Copy working scenes for distribution, clearing the local file browser bookmark.

Requires the zstd binary. This tool never opens the working files for writing.
The uncompressed byte stream is unchanged outside the bookmark's path slot.
"""
import hashlib, os, subprocess, tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
dest = root / 'scenes'
dest.mkdir(exist_ok=True)
home = os.fsencode(Path.home()) + b'\0'
checks = []
for name in ('Jurassic_Earth_Master.blend', 'Anatomy_of_the_Film.blend'):
    src = root / 'blender' / name
    raw = subprocess.check_output(['zstd', '-dc', src])
    assert raw.startswith(b'BLENDER') and raw.count(home) == 1
    start = raw.index(home)
    end = raw.index(bytes(64), start) + 1
    assert len(home) <= end-start < 1024
    print(name, 'Normalising', end-start, 'bytes in file browser', flush=True)
    data = raw[:start] + b'//'.ljust(end-start, b'\0') + raw[end:]
    assert len(data) == len(raw) and home not in data
    del raw
    with tempfile.TemporaryDirectory(dir=dest) as temp:
        out = Path(temp) / name
        subprocess.run(['zstd', '-q', '-4', '-T3', '--stream-size='+str(len(data)), '-o', out], input=data, check=True)
        assert subprocess.check_output(['zstd', '-dc', out]) == data
        out.replace(dest / name)
    del data
    with (dest / name).open('rb') as f:
        checks.append(hashlib.file_digest(f, 'sha256').hexdigest()+'  scenes/'+name)
    print(checks[-1], flush=True)
(dest / 'SHA256SUMS').write_text('\n'.join(checks)+'\n')
