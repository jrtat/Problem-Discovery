"""Per-dataset fetch + mask. Each builder yields manifest records for the files it wrote."""
import os, io, re, json, shutil, tarfile, zipfile, urllib.parse
from concurrent.futures import ThreadPoolExecutor
from .fetch import download, get_json
from .hashing import file_sha256
from . import process as P

LFS_HEAD = b'version https://git-lfs.github.com/spec/v1'


def _rec(ds, unit, out, dst, origin, processing):
    return dict(dataset=ds, unit=unit, path=os.path.relpath(dst, out), origin=origin, processing=processing)


def _strip_top(name):
    return name.split('/', 1)[1] if '/' in name else ''


# ---------------------------------------------------------------- BI-Bench
def build_bibench(cfg, units, out, cache, log, jobs=4):
    c = cfg['bi-bench']
    tgz = download(c['tarball'].format(commit=c['commit']), f'{cache}/bi-bench/bi-agent-{c["commit"]}.tar.gz')
    cases = {case: [u for u, cs in units.items() if cs == case] for case in set(units.values())}
    pointers = {}   # case -> [(file, pointer bytes or content)]
    with tarfile.open(tgz, 'r:gz') as tf:
        for m in tf:
            if not m.isfile():
                continue
            rel = _strip_top(m.name)
            parts = rel.split('/')
            if len(parts) != 3 or parts[0] != c['data_dir'] or parts[1] not in cases:
                continue
            fname = parts[2]
            if P.is_junk_name(fname) or fname.startswith('_'):
                log(f'  skip {rel}'); continue
            pointers.setdefault(parts[1], []).append((fname, tf.extractfile(m).read()))
    missing = set(cases) - set(pointers)
    if missing:
        raise RuntimeError(f'BI-Bench cases not found in tarball: {sorted(missing)}')

    items, lfs = [], {}   # lfs: oid -> (size, first path that references it)
    for case, lst in pointers.items():
        for fname, blob in lst:
            path = f'{c["data_dir"]}/{case}/{fname}'
            if blob.startswith(LFS_HEAD):
                kv = dict(l.split(' ', 1) for l in blob.decode().strip().splitlines()[1:])
                oid, size = kv['oid'].split(':', 1)[1], int(kv['size'])
                lfs.setdefault(oid, (size, path))
                src = f'{cache}/bi-bench/lfs/{oid[:2]}/{oid}'
            else:
                src = f'{cache}/bi-bench/plain/{case}/{fname}'
                os.makedirs(os.path.dirname(src), exist_ok=True)
                open(src, 'wb').write(blob)
            items.append((case, fname, path, src))

    def fetch(kv):   # one download per distinct LFS object (identical CSVs occur in several projects)
        oid, (size, path) = kv
        url = c['lfs_media'].format(commit=c['commit'], path=urllib.parse.quote(path))
        download(url, f'{cache}/bi-bench/lfs/{oid[:2]}/{oid}', size=size, sha256=oid, quiet=True)

    log(f'  BI-Bench: {len(items)} files from {len(cases)} cases, {len(lfs)} distinct LFS objects')
    with ThreadPoolExecutor(jobs) as ex:
        list(ex.map(fetch, lfs.items()))
    recs = []
    for case, fname, path, src in items:
        for u in cases[case]:
            dst = f'{out}/bi-bench/{u}/{fname}'
            P.copy_file(src, dst)
            recs.append(_rec('bi-bench', u, out, dst, f'github:{c["repo"]}@{c["commit"]}:{path}', 'copied unchanged'))
    return recs


# ---------------------------------------------------------------- FDABench (BIRD SQLite)
def _bird_sqlite(cfg, db, cache, log, keep_intermediate):
    c = cfg['fdabench']
    spec = c['databases'][db]
    dst = f'{cache}/fdabench/sqlite/{db}.sqlite'
    if os.path.exists(dst) and os.path.getsize(dst) == spec['size'] and (
            os.path.exists(dst + '.sha256') and open(dst + '.sha256').read() == spec['sha256'] or file_sha256(dst) == spec['sha256']):
        open(dst + '.sha256', 'w').write(spec['sha256'])
        return dst
    return None


def _bird_extract(cfg, dbs, cache, log, keep_intermediate):
    c = cfg['fdabench']
    outer = download(c['url'], f'{cache}/fdabench/bird_train.zip', size=c['size'], sha256=c['sha256'])
    inner = f'{cache}/fdabench/train_databases.zip'
    if not (os.path.exists(inner) and os.path.getsize(inner) == c['inner_size']):
        log('  extracting nested train_databases.zip (about 9.3 GB)')
        with zipfile.ZipFile(outer) as z, z.open(c['inner_zip']) as src, open(inner + '.part', 'wb') as f:
            shutil.copyfileobj(src, f, 1 << 22)
        os.replace(inner + '.part', inner)
    with zipfile.ZipFile(inner) as z:
        for db in dbs:
            spec = c['databases'][db]
            dst = f'{cache}/fdabench/sqlite/{db}.sqlite'
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            with z.open(c['member'].format(db=db)) as src, open(dst + '.part', 'wb') as f:
                shutil.copyfileobj(src, f, 1 << 22)
            got = file_sha256(dst + '.part')
            if got != spec['sha256']:
                raise RuntimeError(f'BIRD {db}: sha256 {got} != pinned {spec["sha256"]}')
            os.replace(dst + '.part', dst); open(dst + '.sha256', 'w').write(got)
    if not keep_intermediate:
        os.remove(inner)


def build_fdabench(cfg, dbs, out, cache, log, keep_intermediate=False):
    need = [db for db in dbs if _bird_sqlite(cfg, db, cache, log, keep_intermediate) is None]
    if need:
        _bird_extract(cfg, need, cache, log, keep_intermediate)
    recs = []
    for db in dbs:
        sq = f'{cache}/fdabench/sqlite/{db}.sqlite'
        for t in P.sqlite_tables(sq):
            dst = f'{out}/fdabench/{db}/{t}.parquet'
            dec = P.export_sqlite_table(sq, t, dst)
            recs.append(_rec('fdabench', db, out, dst, f'bird-train:{cfg["fdabench"]["member"].format(db=db)}#{t}',
                             'sqlite table exported to parquet (no constraints, no schema metadata); column types from SQLite storage classes: ' + json.dumps(dec)))
    return recs


# ---------------------------------------------------------------- RelBench
def build_relbench(cfg, dbs, out, cache, log, v2_fallback=False, jobs=4):
    c = cfg['relbench']
    recs = []
    for db, ver in dbs.items():
        srcs = []   # (table file name, local path, origin)
        if ver == 'v1' or v2_fallback:
            hc = c['v1'] if ver == 'v1' else dict(c['v1'], hf_repo=c['v2-extra']['fallback']['hf_repo'], revision=c['v2-extra']['fallback']['revision'])
            if ver != 'v1':
                log(f'  WARNING {db}: using HF fallback {hc["hf_repo"]}@{hc["revision"]}; file sha256 will not match, compare content hashes')
            tree = get_json(hc['tree_api'].format(repo=hc['hf_repo'], revision=hc['revision'], db=db))
            files = [e for e in tree if e.get('type') == 'file' and e['path'].endswith('.parquet')]

            def fetch(e):
                oid = (e.get('lfs') or {}).get('oid')
                url = hc['resolve'].format(repo=hc['hf_repo'], revision=hc['revision'], path=urllib.parse.quote(e['path']))
                p = download(url, f'{cache}/relbench/{hc["hf_repo"].replace("/", "__")}/{hc["revision"]}/{e["path"]}',
                             size=(e.get('lfs') or {}).get('size', e.get('size')), sha256=oid, quiet=True)
                return os.path.basename(e['path']), p, f'hf:{hc["hf_repo"]}@{hc["revision"]}:{e["path"]}'
            with ThreadPoolExecutor(jobs) as ex:
                srcs = list(ex.map(fetch, files))
        else:
            spec = c['v2-extra']['databases'][db]
            z = download(c['v2-extra']['url'].format(db=db), f'{cache}/relbench/v2-extra/{db}.db.zip', size=spec['size'], sha256=spec['sha256'])
            xdir = f'{cache}/relbench/v2-extra/{db}'
            with zipfile.ZipFile(z) as zf:
                for n in zf.namelist():
                    if n.startswith('db/') and n.endswith('.parquet'):
                        zf.extract(n, xdir)
                        srcs.append((os.path.basename(n), f'{xdir}/{n}', f'relbench.stanford.edu:{db}/db.zip:{n}'))
        for name, p, origin in sorted(srcs):
            dst = f'{out}/relbench/{db}/{name}'
            md, drop = P.strip_parquet(p, dst)
            recs.append(_rec('relbench', db, out, dst, origin, f'parquet rewritten without key-value metadata (removed: {md}); dropped index columns: {drop}'))
    return recs


# ---------------------------------------------------------------- KramaBench
def build_kramabench(cfg, domains, out, cache, log):
    c = cfg['kramabench']
    tgz = download(c['tarball'].format(commit=c['commit']), f'{cache}/kramabench/KramaBench-{c["commit"]}.tar.gz')
    prefixes = {d: c['data_dir'].format(domain=d) + '/' for d in domains}
    recs = []
    with tarfile.open(tgz, 'r:gz') as tf:
        for m in tf:
            if not m.isfile():
                continue
            rel = _strip_top(m.name)
            for d, pre in prefixes.items():
                if rel.startswith(pre):
                    sub = rel[len(pre):]
                    parts = sub.split('/')
                    if any(P.is_junk_name(x) for x in parts):
                        log(f'  skip {rel}'); break
                    dst = f'{out}/kramabench/{d}/{sub}'
                    os.makedirs(os.path.dirname(dst), exist_ok=True)
                    with tf.extractfile(m) as src, open(dst, 'wb') as f:
                        shutil.copyfileobj(src, f, 1 << 22)
                    recs.append(_rec('kramabench', d, out, dst, f'github:{c["repo"]}@{c["commit"]}:{rel}', 'copied unchanged'))
                    break
    return recs
