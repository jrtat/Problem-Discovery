#!/usr/bin/env python3
"""Build the masked ontology-bench T1 data lake from official upstream sources.

  python build_lake.py --out ./eob-lake                 # everything (about 13.4 GB)
  python build_lake.py --out ./eob-lake --lite          # without rel-amazon, rel-ratebeer, world_development_indicators
  python build_lake.py --out ./eob-lake --datasets kramabench relbench --units rel-f1 legal
  python build_lake.py --out ./eob-lake --verify-only   # check an existing lake against manifest.jsonl

The lake directory only ever contains data files. Downloads, the build log and the verification report go to --cache.
"""
import os, sys, json, time, argparse
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from eoblake import datasets as D                      # noqa: E402
from eoblake.hashing import file_sha256, content_hash  # noqa: E402

DATASETS = ['bi-bench', 'fdabench', 'relbench', 'kramabench']


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--out', required=True, help='lake directory to create (only data files are written here)')
    ap.add_argument('--cache', help='download cache (default: <out>-cache); resumable, finished downloads are reused')
    ap.add_argument('--datasets', nargs='*', choices=DATASETS, help='subset of datasets (default: all)')
    ap.add_argument('--units', nargs='*', help='subset of unit ids (e.g. 101102807 superstore rel-f1 legal)')
    ap.add_argument('--lite', action='store_true', help='skip rel-amazon, rel-ratebeer and world_development_indicators')
    ap.add_argument('--verify-only', action='store_true', help='do not download or build; verify --out against manifest.jsonl')
    ap.add_argument('--keep-intermediate', action='store_true', help='keep the 9.3 GB extracted BIRD train_databases.zip')
    ap.add_argument('--relbench-v2-fallback', action='store_true', help='take rel-arxiv / rel-ratebeer / rel-salt from the HF mirror')
    ap.add_argument('--jobs', type=int, default=4, help='parallel downloads (default 4)')
    a = ap.parse_args()

    cfg = json.load(open(f'{HERE}/sources.json'))
    allu = json.load(open(f'{HERE}/units.json'))
    manifest = [json.loads(l) for l in open(f'{HERE}/manifest.jsonl')]
    out = os.path.abspath(a.out)
    cache = os.path.abspath(a.cache or out.rstrip('/') + '-cache')
    os.makedirs(cache, exist_ok=True)
    logf = open(f'{cache}/build.log', 'a')

    def log(msg):
        print(msg, flush=True); logf.write(msg + '\n'); logf.flush()

    sel_ds = a.datasets or DATASETS
    lite = cfg['lite_exclude'] if a.lite else {}

    def keep(ds, u):
        return (a.units is None or u in a.units) and u not in lite.get(ds, [])

    sel = {
        'bi-bench': {u: c for u, c in allu['bi-bench'].items() if keep('bi-bench', u)},
        'fdabench': [u for u in allu['fdabench'] if keep('fdabench', u)],
        'relbench': {u: v for u, v in allu['relbench'].items() if keep('relbench', u)},
        'kramabench': [u for u in allu['kramabench'] if keep('kramabench', u)],
    }
    sel = {ds: v for ds, v in sel.items() if ds in sel_ds and v}
    if a.units:
        known = {u for v in allu.values() for u in v}
        bad = [u for u in a.units if u not in known]
        if bad:
            sys.exit(f'unknown units: {bad}')
    log(f'== {time.strftime("%Y-%m-%d %H:%M:%S")} out={out} cache={cache} units=' +
        json.dumps({ds: len(v) for ds, v in sel.items()}))

    t0 = time.time()
    if not a.verify_only:
        if 'bi-bench' in sel:
            log('== BI-Bench'); D.build_bibench(cfg, sel['bi-bench'], out, cache, log, jobs=a.jobs)
        if 'fdabench' in sel:
            log('== FDABench'); D.build_fdabench(cfg, sel['fdabench'], out, cache, log, keep_intermediate=a.keep_intermediate)
        if 'relbench' in sel:
            log('== RelBench'); D.build_relbench(cfg, sel['relbench'], out, cache, log, v2_fallback=a.relbench_v2_fallback, jobs=a.jobs)
        if 'kramabench' in sel:
            log('== KramaBench'); D.build_kramabench(cfg, sel['kramabench'], out, cache, log)
        log(f'== build done in {time.time() - t0:.0f}s')

    # ---- verification against the reference manifest
    want = [m for m in manifest if m['dataset'] in sel and m['unit'] in sel[m['dataset']]]

    def check(m):
        p = os.path.join(out, m['path'])
        if not os.path.exists(p):
            return m, 'missing', None
        sha = file_sha256(p)
        if sha == m['sha256']:
            return m, 'sha256', None
        ch = content_hash(p, sha)
        return m, ('content' if ch == m['content_hash'] else 'DIFFERENT'), ch

    with ThreadPoolExecutor(min(8, os.cpu_count() or 4)) as ex:
        res = list(ex.map(check, want))
    listed = {m['path'] for m in want}
    extra = []
    for ds, units in sel.items():
        for u in units:
            d = f'{out}/{ds}/{u}'
            for dp, _, fs in os.walk(d):
                for f in fs:
                    rel = os.path.relpath(os.path.join(dp, f), out)
                    if rel not in listed:
                        extra.append(rel)
    cnt = {}
    for _, s, _ in res:
        cnt[s] = cnt.get(s, 0) + 1
    report = dict(time=time.strftime('%Y-%m-%d %H:%M:%S'), out=out, selected={ds: len(v) for ds, v in sel.items()},
                  files=len(want), sha256_identical=cnt.get('sha256', 0), content_identical_only=cnt.get('content', 0),
                  different=[m['path'] for m, s, _ in res if s == 'DIFFERENT'], missing=[m['path'] for m, s, _ in res if s == 'missing'],
                  extra=extra)
    json.dump(report, open(f'{cache}/verify_report.json', 'w'), indent=1, ensure_ascii=False)
    log(f'== verify: {len(want)} files | sha256 identical {report["sha256_identical"]} | content-hash identical only '
        f'{report["content_identical_only"]} | different {len(report["different"])} | missing {len(report["missing"])} | extra {len(extra)}')
    for k in ['different', 'missing', 'extra']:
        for p in report[k][:30]:
            log(f'   {k}: {p}')
    ok = not (report['different'] or report['missing'] or report['extra'])
    log('== RESULT: ' + ('OK, lake matches the reference' if ok else 'MISMATCH, see verify_report.json'))
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
