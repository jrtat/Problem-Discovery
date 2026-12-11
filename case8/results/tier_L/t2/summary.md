# T2 Downstream Evaluation Summary

| method | model | ontology | n_q | answered | pass | acc | score | bi-bench | fdabench | kramabench | wall_s | in_K | uncached_K | out_K | calls |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| dsh | deepseek-v4.1-flash | gold | 198 | 198 | 181 | 0.914 | 0.921 | 9/10 (0.90) | 78/89 (0.88) | 94/99 (0.96) | 14626 | 0.0 | 0.0 | 0.0 | 838 |
| dsh | deepseek-v4.1-flash | none | 198 | 198 | 171 | 0.864 | 0.866 | 9/10 (0.90) | 76/89 (0.85) | 86/99 (0.87) | 17012 | 0.0 | 0.0 | 0.0 | 839 |
| dsh | deepseek-v4.1-flash | pred:dsh-deepseek | 198 | 198 | 173 | 0.874 | 0.876 | 9/10 (0.90) | 74/89 (0.83) | 90/99 (0.91) | 16396 | 0.0 | 0.0 | 0.0 | 821 |
