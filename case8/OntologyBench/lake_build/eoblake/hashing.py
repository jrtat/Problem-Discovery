"""File hashes for the lake manifest.

sha256        : hash of the file bytes. Identical builds (same pyarrow version) give identical bytes.
content_hash  : for parquet, a canonical hash of column names, normalised column types and every value in row
                order; independent of row groups, compression, writer version and file metadata, so it is stable
                across pyarrow versions. For every other file it equals "sha256:<file sha256>".
"""
import hashlib
import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

CHUNK = 1 << 22


def file_sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(CHUNK), b''):
            h.update(b)
    return h.hexdigest()


def _tag(t):
    """Normalised type tag + converter to a canonical arrow array."""
    if pa.types.is_dictionary(t):
        return _tag(t.value_type)
    if pa.types.is_boolean(t):
        return 'bool', lambda a: pc.cast(a, pa.int8())
    if pa.types.is_integer(t):
        return 'int', lambda a: pc.cast(a, pa.int64())
    if pa.types.is_floating(t):
        return 'float', lambda a: pc.cast(a, pa.float64())
    if pa.types.is_timestamp(t):
        tz = t.tz or ''
        return f'ts[{tz}]', lambda a: pc.cast(pc.cast(a, pa.timestamp('ns', tz=t.tz)), pa.int64())
    if pa.types.is_date(t):
        return 'date', lambda a: pc.cast(pc.cast(a, pa.date32()), pa.int32()).cast(pa.int64())
    if pa.types.is_time(t):
        return 'time', lambda a: pc.cast(pc.cast(a, pa.time64('ns')), pa.int64())
    if pa.types.is_duration(t):
        return 'duration', lambda a: pc.cast(pc.cast(a, pa.duration('ns')), pa.int64())
    if pa.types.is_string(t) or pa.types.is_large_string(t) or getattr(pa.types, 'is_string_view', lambda _: False)(t):
        return 'str', lambda a: pc.cast(a, pa.large_binary())
    if pa.types.is_binary(t) or pa.types.is_large_binary(t) or pa.types.is_fixed_size_binary(t):
        return 'bin', lambda a: pc.cast(a, pa.large_binary())
    if pa.types.is_decimal(t):
        return 'decimal', lambda a: pc.cast(pc.cast(a, pa.string()), pa.large_binary())
    return 'repr', None


class _Col:
    def __init__(self, t):
        self.tag, self.conv = _tag(t)
        self.h_null, self.h_len, self.h_val = hashlib.sha256(), hashlib.sha256(), hashlib.sha256()

    def update(self, arr):
        if isinstance(arr, pa.ChunkedArray):
            arr = arr.combine_chunks()
        if pa.types.is_dictionary(arr.type):
            arr = arr.dictionary_decode()
        self.h_null.update(pc.is_null(arr).to_numpy(zero_copy_only=False).astype(np.uint8).tobytes())
        if self.conv is None:   # nested or exotic types: canonical python repr per value
            for v in arr.to_pylist():
                b = repr(v).encode('utf-8')
                self.h_len.update(len(b).to_bytes(8, 'little')); self.h_val.update(b)
            return
        a = self.conv(arr)
        if pa.types.is_large_binary(a.type):
            a = pc.fill_null(a, pa.scalar(b'', pa.large_binary()))
            if isinstance(a, pa.ChunkedArray):
                a = a.combine_chunks()
            off = np.frombuffer(a.buffers()[1], dtype='<i8')[a.offset:a.offset + len(a) + 1]
            self.h_len.update(np.diff(off).astype('<i8').tobytes())
            if len(a) and a.buffers()[2] is not None:
                self.h_val.update(memoryview(a.buffers()[2])[off[0]:off[-1]])
        else:
            if pa.types.is_floating(a.type):
                v = a.to_numpy(zero_copy_only=False).astype('<f8')
                v = np.where(np.isnan(v), np.float64('nan'), v)          # canonical NaN (nulls become NaN too)
                v = np.where(pc.is_null(a).to_numpy(zero_copy_only=False), 0.0, v)
                self.h_val.update(v.astype('<f8').tobytes())
            else:
                v = pc.fill_null(a, 0).to_numpy(zero_copy_only=False).astype('<i8')
                self.h_val.update(v.tobytes())

    def digest(self):
        return f'{self.tag}:{self.h_null.hexdigest()}:{self.h_len.hexdigest()}:{self.h_val.hexdigest()}'


def parquet_content_hash(path, batch_size=1 << 20):
    pf = pq.ParquetFile(path)
    sch = pf.schema_arrow
    cols = [_Col(f.type) for f in sch]
    n = 0
    for b in pf.iter_batches(batch_size=batch_size):
        n += b.num_rows
        for c, arr in zip(cols, b.columns):
            c.update(arr)
    h = hashlib.sha256(b'EOB-PARQUET-CONTENT-v1\n')
    h.update(f'rows={n}\n'.encode())
    for f, c in zip(sch, cols):
        h.update(f'{f.name}\t{c.digest()}\n'.encode('utf-8'))
    return 'parquet-v1:' + h.hexdigest()


def content_hash(path, sha=None):
    if str(path).endswith('.parquet'):
        return parquet_content_hash(path)
    return 'sha256:' + (sha or file_sha256(path))
