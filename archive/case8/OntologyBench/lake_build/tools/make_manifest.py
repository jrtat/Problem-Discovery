"""Maintainer tool: turn the reference lake's internal manifest into the repo manifest.jsonl (adds content hashes,
replaces build-host paths with upstream origins). Usage: python tools/make_manifest.py <lake_dir> <internal_manifest.jsonl> <out>"""
import sys, os, json, re
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from eoblake.hashing import content_hash

cfg = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'sources.json')))
lake, src_man, dst = sys.argv[1:4]


def origin(m):
    s = m['source']
    if m['dataset'] == 'bi-bench':
        case, f = s.split('/bi-bench/')[1].split('/', 1)
        return f'github:{cfg["bi-bench"]["repo"]}@{cfg["bi-bench"]["commit"]}:bi-bench/{case}/{f}'
    if m['dataset'] == 'fdabench':
        db, t = re.match(r'.*/bird/([^/]+)/[^/]+\.sqlite#(.+)$', s).groups()
        return f'bird-train:{cfg["fdabench"]["member"].format(db=db)}#{t}'
    if m['dataset'] == 'relbench':
        if '/v2-extra/' in s:
            db, f = re.match(r'.*/v2-extra/([^/]+)/(db/.+)$', s).groups()
            return f'relbench.stanford.edu:{db}/db.zip:{f}'
        db, f = re.match(r'.*/relbench/([^/]+)/(db/.+)$', s).groups()
        return f'hf:{cfg["relbench"]["v1"]["hf_repo"]}@{cfg["relbench"]["v1"]["revision"]}:{db}/{f}'
    rel = s.split('/Kramabench/')[1]
    return f'github:{cfg["kramabench"]["repo"]}@{cfg["kramabench"]["commit"]}:{rel}'


def one(m):
    return dict(dataset=m['dataset'], unit=m['unit'], path=m['path'], size=m['size'], sha256=m['sha256'],
                content_hash=content_hash(os.path.join(lake, m['path']), m['sha256']), origin=origin(m), processing=m['processing'])


rows = [json.loads(l) for l in open(src_man)]
with ProcessPoolExecutor(16) as ex:
    out = list(ex.map(one, rows, chunksize=8))
with open(dst, 'w') as f:
    for r in out:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
print('rows', len(out))
