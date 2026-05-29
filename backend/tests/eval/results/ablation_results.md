# NL2SQL Ablation Evaluation

## Summary

| Mode | Cases | Pass | SQL Success | Table Hit | Keyword Hit | Row Count OK | Hard Pass | Avg Duration |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| full | 12 | 66.7% | 100.0% | 83.3% | 90.0% | 100.0% | 0.0% | 35304.6ms |
| no_schema_linking | 12 | 58.3% | 100.0% | 66.1% | 96.7% | 100.0% | 50.0% | 48955.4ms |
| no_query_plan | 12 | 83.3% | 100.0% | 91.7% | 98.3% | 100.0% | 50.0% | 17353.7ms |
| no_correction | 12 | 66.7% | 100.0% | 83.3% | 85.1% | 100.0% | 0.0% | 27092.8ms |

## Failures

| Mode | Case | Difficulty | SQL Success | Table Hit | Keyword Hit | Row Count OK | Error |
|---|---|---|---:|---:|---:|---:|---|
| full | tc008 | medium | True | 0.0% | 100.0% | True |  |
| full | tc009 | hard | True | 100.0% | 80.0% | True |  |
| full | tc010 | hard | True | 100.0% | 0.0% | True |  |
| full | tc012 | medium | True | 0.0% | 100.0% | True |  |
| no_schema_linking | tc002 | easy | True | 0.0% | 100.0% | True |  |
| no_schema_linking | tc003 | medium | True | 0.0% | 100.0% | True |  |
| no_schema_linking | tc004 | medium | True | 0.0% | 100.0% | True |  |
| no_schema_linking | tc007 | medium | True | 33.3% | 100.0% | True |  |
| no_schema_linking | tc009 | hard | True | 60.0% | 60.0% | True |  |
| no_query_plan | tc008 | medium | True | 0.0% | 100.0% | True |  |
| no_query_plan | tc009 | hard | True | 100.0% | 80.0% | True |  |
| no_correction | tc008 | medium | True | 0.0% | 66.7% | True |  |
| no_correction | tc009 | hard | True | 100.0% | 80.0% | True |  |
| no_correction | tc010 | hard | True | 100.0% | 0.0% | True |  |
| no_correction | tc012 | medium | True | 0.0% | 75.0% | True |  |
