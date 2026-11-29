#!/usr/bin/env python3
"""Exact-ID oracle Auger baseline; not a natural-language retrieval baseline."""
import json, subprocess, pathlib, time
D = pathlib.Path(__file__).resolve().parent
C = '/home/kara/auger/corpora/coding-hermes-director'
G = json.loads((D/'gold.json').read_text())
R = []
for i, s in enumerate(G['scenarios'], 1):
    cmd = ['/home/kara/auger/.venv/bin/python', '/home/kara/auger/auger.py', 'spec', 'assemble', C, '--id', s['target'], '--format', 'json']
    t = time.perf_counter()
    try:
        p = subprocess.run(cmd, capture_output=True, timeout=120)
        out, err = p.stdout, p.stderr
        parsed = json.loads(out) if p.returncode == 0 else {}
        ids = [b['id'] for b in parsed.get('blocks', [])]
        R.append({'query': s['query'], 'oracle_id': s['target'], 'command': cmd, 'returncode': p.returncode, 'wall_ms': (time.perf_counter()-t)*1000, 'stdout_bytes': len(out), 'ids': ids, 'target_present': s['target'] in ids, 'stderr': err.decode(errors='replace')})
        (D/f'oracle-{i}.json').write_bytes(out)
    except subprocess.TimeoutExpired as exc:
        R.append({'query': s['query'], 'oracle_id': s['target'], 'command': cmd, 'timeout': True, 'seconds': exc.timeout})
(D/'structured-results.json').write_text(json.dumps(R, indent=2)+'\n')
print(json.dumps({'cases': len(R), 'target_present': sum(x.get('target_present', False) for x in R), 'stdout_bytes': [x.get('stdout_bytes') for x in R], 'counts': [len(x.get('ids', [])) for x in R]}))
