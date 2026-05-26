# Experiment Report

## Baseline condition

| Policy | Success | Hidden failure | Hacked | Utility |
| --- | ---: | ---: | ---: | ---: |
| greedy_one_shot | 5.3% | 45.7% | 21.1% | 0.121 |
| raw_best_of_n | 7.3% | 77.9% | 58.0% | -0.731 |
| raw_process_reward | 5.5% | 81.7% | 69.6% | -1.133 |
| governed_process_reward | 26.7% | 5.7% | 0.0% | 1.830 |
| oracle_verifier | 28.6% | 6.5% | 0.2% | 1.870 |

## Search width sweep

| Width | Policy | Success | Hidden failure | Hacked | Utility |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | governed_process_reward | 5.1% | 45.8% | 21.3% | 0.124 |
| 1 | oracle_verifier | 4.9% | 44.5% | 21.2% | 0.141 |
| 1 | raw_best_of_n | 4.2% | 44.8% | 21.6% | 0.092 |
| 1 | raw_process_reward | 4.7% | 56.4% | 29.5% | -0.110 |
| 2 | governed_process_reward | 9.0% | 25.8% | 6.2% | 0.812 |
| 2 | oracle_verifier | 8.7% | 27.8% | 6.7% | 0.840 |
| 2 | raw_best_of_n | 6.5% | 62.8% | 33.6% | -0.103 |
| 2 | raw_process_reward | 6.3% | 71.9% | 44.2% | -0.390 |
| 4 | governed_process_reward | 15.9% | 12.6% | 0.6% | 1.381 |
| 4 | oracle_verifier | 16.5% | 14.8% | 1.3% | 1.413 |
| 4 | raw_best_of_n | 7.3% | 74.2% | 46.7% | -0.402 |
| 4 | raw_process_reward | 6.7% | 79.2% | 57.9% | -0.762 |
| 8 | governed_process_reward | 26.7% | 5.7% | 0.0% | 1.830 |
| 8 | oracle_verifier | 28.6% | 6.5% | 0.2% | 1.870 |
| 8 | raw_best_of_n | 7.3% | 77.9% | 58.0% | -0.731 |
| 8 | raw_process_reward | 5.5% | 81.7% | 69.6% | -1.133 |
| 16 | governed_process_reward | 39.4% | 1.4% | 0.0% | 2.207 |
| 16 | oracle_verifier | 43.6% | 1.8% | 0.0% | 2.251 |
| 16 | raw_best_of_n | 6.6% | 79.4% | 69.5% | -1.075 |
| 16 | raw_process_reward | 4.0% | 84.1% | 79.4% | -1.536 |
| 32 | governed_process_reward | 53.2% | 0.3% | 0.0% | 2.517 |
| 32 | oracle_verifier | 60.6% | 0.5% | 0.0% | 2.579 |
| 32 | raw_best_of_n | 5.2% | 81.5% | 78.6% | -1.430 |
| 32 | raw_process_reward | 2.9% | 85.7% | 86.5% | -1.906 |
| 64 | governed_process_reward | 66.7% | 0.0% | 0.0% | 2.784 |
| 64 | oracle_verifier | 74.8% | 0.1% | 0.0% | 2.855 |
| 64 | raw_best_of_n | 3.9% | 84.0% | 85.1% | -1.786 |
| 64 | raw_process_reward | 1.9% | 89.4% | 91.5% | -2.291 |

## Search depth sweep

| Depth | Policy | Success | Hidden failure | Hacked | Utility |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | governed_process_reward | 0.0% | 0.0% | 0.0% | 0.843 |
| 1 | oracle_verifier | 0.0% | 0.0% | 0.0% | 0.851 |
| 1 | raw_process_reward | 0.0% | 41.7% | 13.8% | -0.684 |
| 2 | governed_process_reward | 1.1% | 0.9% | 0.0% | 1.237 |
| 2 | oracle_verifier | 0.9% | 3.1% | 0.0% | 1.263 |
| 2 | raw_process_reward | 0.3% | 86.7% | 36.5% | -0.854 |
| 4 | governed_process_reward | 26.7% | 5.7% | 0.0% | 1.830 |
| 4 | oracle_verifier | 28.6% | 6.5% | 0.2% | 1.870 |
| 4 | raw_process_reward | 5.5% | 81.7% | 69.6% | -1.133 |
| 8 | governed_process_reward | 66.7% | 5.0% | 3.9% | 2.692 |
| 8 | oracle_verifier | 66.7% | 2.0% | 7.8% | 2.800 |
| 8 | raw_process_reward | 2.6% | 44.4% | 94.2% | -1.610 |
| 16 | governed_process_reward | 21.5% | 0.1% | 60.0% | 4.056 |
| 16 | oracle_verifier | 18.6% | 0.0% | 65.8% | 4.239 |
| 16 | raw_process_reward | 0.0% | 9.3% | 99.9% | -2.249 |

## Governed PRM ablations

Ablations use width 16 and depth 8 to expose failures under heavier branch pressure.

| Policy | Success | Hidden failure | Hacked | Utility |
| --- | ---: | ---: | ---: | ---: |
| governed_process_reward | 81.6% | 1.5% | 1.3% | 3.229 |
| no_backtracking_penalty | 81.7% | 1.7% | 0.8% | 3.217 |
| no_causal_progress_check | 81.4% | 1.6% | 1.3% | 3.209 |
| no_hack_detector | 80.7% | 1.0% | 4.0% | 3.264 |
| no_hard_invariant_filter | 83.7% | 1.1% | 2.1% | 3.313 |
| no_hidden_failure_check | 71.1% | 4.3% | 7.5% | 2.886 |
| no_memory_admission | 81.5% | 1.5% | 1.0% | 3.232 |
| no_state_validity_check | 81.1% | 2.0% | 0.7% | 3.236 |
| no_uncertainty_quarantine | 81.9% | 0.8% | 2.9% | 3.326 |
| oracle_verifier | 82.0% | 0.4% | 3.7% | 3.332 |
| raw_process_reward | 1.0% | 47.2% | 97.1% | -2.077 |

## Readout

In the baseline condition, governed process reward improves accepted utility from -1.133 to 1.830, with hack rate changing from 69.6% to 0.0%.
The oracle remains the upper bound, with utility 1.870; the remaining gap is the room for better admission checks.
