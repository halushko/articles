#!/usr/bin/env python3
"""Restore exactly the pinned Stanford artifact; never select a different tool."""
import hashlib,json,os,urllib.request,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent;cache=Path(os.environ.get('STANFORD_PCFG_CACHE','/tmp/stanford-pcfg-4.2.0'));cache.mkdir(parents=True,exist_ok=True)
manifest=json.loads((ROOT/'toolchain.json').read_bytes());expected={f['name']:f for f in manifest['files']}
def verify(path):assert hashlib.sha256(path.read_bytes()).hexdigest()==expected[path.name]['sha256'],path.name
archive=cache/'distribution.zip'
if not archive.exists():
 with urllib.request.urlopen(manifest['download_url'],timeout=60) as source,archive.open('xb') as target:
  while True:
   chunk=source.read(1024*1024)
   if not chunk:break
   target.write(chunk)
verify(archive)
with zipfile.ZipFile(archive) as z:
 for name in expected:
  if name in ['distribution.zip','englishPCFG.ser.gz']:continue
  path=cache/name
  if not path.exists():path.write_bytes(z.read(next(n for n in z.namelist() if n.endswith('/'+name))))
  verify(path)
model=cache/'englishPCFG.ser.gz'
if not model.exists():
 with zipfile.ZipFile(cache/'stanford-parser-4.2.0-models.jar') as z:model.write_bytes(z.read(manifest['model_resource']))
verify(model);print('Pinned Stanford files restored and SHA-256 verified; no parser or LLM executed.')
