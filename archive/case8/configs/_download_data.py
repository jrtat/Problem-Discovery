import os, time
os.environ.setdefault("HTTPS_PROXY", "http://127.0.0.1:7897")
os.environ.setdefault("HTTP_PROXY", "http://127.0.0.1:7897")
from huggingface_hub import snapshot_download
t=time.time()
p=snapshot_download("Eason-nuo/OntologyBench", repo_type="dataset",
    local_dir=r"C:\JRTAT\Application\DSH\workspace\final_task_find_problem\case8\OntologyBench-Data",
    max_workers=8)
print("DONE", p, round(time.time()-t,1), "s")
