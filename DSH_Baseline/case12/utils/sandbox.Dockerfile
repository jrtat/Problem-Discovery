# case12 AgenticDataBench sandbox image.
# The shared DSH benchmark sandbox plus the general data-science stack that the
# official AgenticDataBench agent image installs.  Keeping this as a derived
# image leaves the other cases' shared image untouched; case12/utils/run.py
# points bench_core.container.IMAGE at this tag before calling run_oneshot.
FROM dsh-bench-sandbox:0.3.0-rc.2

RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 \
    && rm -rf /var/lib/apt/lists/*

RUN python3 -m pip install --no-cache-dir --break-system-packages \
        matplotlib \
        seaborn \
        scipy \
        scikit-learn \
        statsmodels \
        xgboost \
        lightgbm \
        plotly \
        tabulate \
        geopandas \
        opencv-python-headless \
        pillow \
        fuzzywuzzy \
        python-Levenshtein \
        xlrd \
        dbfread \
        pyshp

# Reproducible numerical stack for grading-sensitive statistics.
# The unpinned image above resolved to pandas 3.1.2 / scipy 1.17.1, whose
# different summation order in a repeated-constant groupby mean changed a
# near-zero Spearman p-value by 8.1% (ecommerce_01).  Pinning to the versions
# that reproduce the reference within the official 2% tolerance removes this
# adapter-side environment drift; no prompt or scoring logic is changed.
RUN python3 -m pip install --no-cache-dir --break-system-packages --force-reinstall \
        pandas==3.0.3 \
        numpy==2.4.6 \
        scipy==1.17.1

RUN mkdir -p /workspace
