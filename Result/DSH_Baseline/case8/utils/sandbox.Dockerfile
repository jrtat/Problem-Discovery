# case8 OntologyBench T2 sandbox image.
#
# The shared DSH sandbox has pandas/numpy/pyarrow/duckdb/openpyxl etc. but is
# missing the scientific/geospatial packages that the official T2 task prompt
# promises (and that the wildfire lake's .gpkg files need): scipy, scikit-learn,
# cdflib, pyogrio, geopandas. Keep this as a derived adapter image so the shared
# tag and every other case stay untouched; case8/utils/run.py selects it.
FROM dsh-bench-sandbox:0.3.0-rc.2

RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 \
    && rm -rf /var/lib/apt/lists/*

RUN python3 -m pip install --no-cache-dir --break-system-packages \
        scipy \
        scikit-learn \
        cdflib \
        pyogrio \
        geopandas

RUN mkdir -p /workspace
