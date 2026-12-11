# T2 Downstream Evaluation Summary

| method | model | ontology | n_q | answered | pass | acc | score | bi-bench | fdabench | kramabench | wall_s | in_K | uncached_K | out_K | calls |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| dsh | deepseek-v4.1-flash | gold | 156 | 156 | 143 | 0.917 | 0.915 | 4/4 (1.00) | 55/64 (0.86) | 84/88 (0.95) | 14433 | 0.0 | 0.0 | 0.0 | 570 |
| dsh | deepseek-v4.1-flash | none | 156 | 156 | 126 | 0.808 | 0.811 | 4/4 (1.00) | 49/64 (0.77) | 73/88 (0.84) | 9157 | 0.0 | 0.0 | 0.0 | 561 |
| dsh | deepseek-v4.1-flash | pred:dsh-deepseek | 156 | 156 | 130 | 0.833 | 0.835 | 4/4 (1.00) | 53/64 (0.83) | 73/88 (0.83) | 19463 | 0.0 | 0.0 | 0.0 | 550 |
