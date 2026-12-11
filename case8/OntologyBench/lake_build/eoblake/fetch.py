"""Resumable HTTP downloads with size / sha256 checks (standard library only)."""
import os, time, urllib.request, urllib.error, json
from .hashing import file_sha256

UA = {'User-Agent': 'eob-lake-build/1.0'}


def get_json(url, retries=5):
    for i in range(retries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return json.load(r)
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if i == retries - 1:
                raise
            time.sleep(2 ** i)


def download(url, dest, size=None, sha256=None, retries=8, quiet=False, _fresh=False):
    """Download url to dest. Resumes from dest + '.part'. Skips if dest exists and matches.
    A verified file gets a sidecar dest + '.sha256' so later runs do not re-hash it."""
    os.makedirs(os.path.dirname(dest) or '.', exist_ok=True)
    side = dest + '.sha256'
    if os.path.exists(dest):
        if size is None or os.path.getsize(dest) == size:
            if sha256 is None:
                return dest
            if os.path.exists(side) and open(side).read().strip() == sha256:
                return dest
            if file_sha256(dest) == sha256:
                open(side, 'w').write(sha256)
                return dest
        os.remove(dest)
    part = dest + '.part'
    for attempt in range(retries):
        have = os.path.getsize(part) if os.path.exists(part) else 0
        if size is not None and have == size:
            break
        headers = dict(UA)
        if have:
            headers['Range'] = f'bytes={have}-'
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=120) as r:
                if have and r.status != 206:      # server ignored the range: restart
                    have = 0
                total = r.headers.get('Content-Length')
                if not quiet:
                    print(f'  download {url} ({int(total) + have if total else "?"} bytes, resume at {have})', flush=True)
                with open(part, 'ab' if have else 'wb') as f:
                    while True:
                        b = r.read(1 << 22)
                        if not b:
                            break
                        f.write(b)
            if size is None or os.path.getsize(part) == size:
                break
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as e:
            if attempt == retries - 1:
                raise RuntimeError(f'download failed: {url}: {e}')
            time.sleep(min(60, 2 ** attempt))
    if size is not None and os.path.getsize(part) != size:
        raise RuntimeError(f'size mismatch for {url}: {os.path.getsize(part)} != {size}')
    if sha256 is not None:
        got = file_sha256(part)
        if got != sha256:
            os.remove(part)
            if not _fresh:   # a resumed partial file may be corrupt: retry once from scratch
                return download(url, dest, size, sha256, retries, quiet, _fresh=True)
            raise RuntimeError(f'sha256 mismatch for {url}: {got} != {sha256}')
        open(side, 'w').write(sha256)
    os.replace(part, dest)
    return dest
