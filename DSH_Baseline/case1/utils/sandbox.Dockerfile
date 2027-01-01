# case1 DataSpace sandbox image.
#
# The shared DSH benchmark sandbox only carries the generic Python data stack
# (pandas/numpy/pyarrow/duckdb/openpyxl/pyyaml/jsonschema/pypdf). DataSpace
# tasks additionally rely on the official Data Workbench runtime's media and
# document tools (ffmpeg/ffprobe, Poppler, Tesseract, OpenCV, PyMuPDF,
# pdfplumber, Pillow). The official `dataspace-workbench:1.0` image does not
# contain DSH/Node, so instead of switching to it we derive an image from the
# shared DSH sandbox and add the official capability set (see
# Benchmarks/case1/DataSpace/baseline/docker/workbench/capabilities.json and
# baseline/docker/Dockerfile.workbench).
#
# Keeping this as a derived image leaves the other cases' shared tag untouched;
# case1/utils/run.py points bench_core.container.IMAGE at this tag.
FROM dsh-bench-sandbox:0.3.0-rc.2

# Same system packages as the official Data Workbench Dockerfile (minus
# packages that are already in the shared node:24-bookworm-slim base).
RUN apt-get update && apt-get install -y --no-install-recommends \
        ffmpeg \
        jq \
        poppler-utils \
        ripgrep \
        sqlite3 \
        tesseract-ocr \
        tesseract-ocr-chi-sim \
        tesseract-ocr-eng \
    && rm -rf /var/lib/apt/lists/*

# Remaining package from the official Workbench package list. Kept in its own
# small layer so the already-built media package layer stays cached.
RUN apt-get update && apt-get install -y --no-install-recommends file \
    && rm -rf /var/lib/apt/lists/*

# Same Python media/document packages as the official Data Workbench runtime.
# numpy/pandas/pyarrow/pypdf are already provisioned by the shared sandbox and
# are left at the shared image's versions so other cases' stack stays intact.
RUN python3 -m pip install --no-cache-dir --break-system-packages \
        opencv-python-headless==5.0.0.93 \
        pdfplumber==0.11.10 \
        pillow==12.3.0 \
        pymupdf==1.28.0 \
        pytesseract==0.3.13

# Record the available capability set inside the image for auditability.
RUN mkdir -p /opt/dataspace && \
    printf '%s\n' \
        'runtime=DSH sandbox + DataSpace media/document stack' \
        'ffmpeg,ffprobe,poppler-utils(pdftotext,pdfinfo,pdftoppm),tesseract-ocr(eng,chi_sim)' \
        'python: opencv-python-headless, pillow, pymupdf, pdfplumber, pytesseract, pypdf, pandas, numpy, pyarrow' \
        > /opt/dataspace/capabilities.txt

RUN mkdir -p /workspace
