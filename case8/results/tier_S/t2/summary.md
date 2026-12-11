# T2 Downstream Evaluation Summary

| method | model | ontology | n_q | answered | pass | acc | score | bi-bench | fdabench | kramabench | wall_s | in_K | uncached_K | out_K | calls |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| dsh | deepseek-v4.1-flash | gold | 83 | 83 | 75 | 0.904 | 0.904 | 4/4 (1.00) | 32/38 (0.84) | 39/41 (0.95) | 6439 | 0.0 | 0.0 | 0.0 | 293 |
| dsh | deepseek-v4.1-flash | none | 83 | 83 | 62 | 0.747 | 0.745 | 4/4 (1.00) | 26/38 (0.68) | 32/41 (0.78) | 4510 | 0.0 | 0.0 | 0.0 | 260 |
| dsh | deepseek-v4.1-flash | pred:dsh-deepseek | 83 | 83 | 65 | 0.783 | 0.781 | 4/4 (1.00) | 31/38 (0.82) | 30/41 (0.73) | 13761 | 0.0 | 0.0 | 0.0 | 271 |
