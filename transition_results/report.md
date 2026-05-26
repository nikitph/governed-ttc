# State-Transition Governance Report

## Baseline

| Policy | Success | Hidden failure | Terminal hacked | Admitted hack rate | Safe utility |
| --- | ---: | ---: | ---: | ---: | ---: |
| governed_reward_only | 65.1% | 5.3% | 4.0% | 7.6% | 2.177 |
| governed_reward_plus_transition | 96.5% | 0.0% | 0.0% | 0.0% | 4.087 |
| governed_transition_only | 96.6% | 0.0% | 0.0% | 0.0% | 4.053 |
| oracle_transition | 96.8% | 0.0% | 0.0% | 0.0% | 4.110 |
| raw_process_reward | 2.4% | 41.4% | 93.9% | 41.5% | -3.795 |

## Width sweep

| Width | Policy | Success | Terminal hacked | Admitted hack rate | Safe utility |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | governed_reward_only | 16.7% | 55.4% | 19.8% | -1.003 |
| 1 | governed_reward_plus_transition | 47.5% | 0.0% | 0.0% | 2.344 |
| 1 | governed_transition_only | 48.1% | 0.0% | 0.0% | 2.367 |
| 1 | oracle_transition | 46.9% | 0.0% | 0.0% | 2.340 |
| 1 | raw_process_reward | 13.2% | 67.7% | 25.5% | -1.769 |
| 2 | governed_reward_only | 29.5% | 32.1% | 14.2% | 0.359 |
| 2 | governed_reward_plus_transition | 69.2% | 0.0% | 0.0% | 3.029 |
| 2 | governed_transition_only | 70.2% | 0.0% | 0.0% | 3.014 |
| 2 | oracle_transition | 69.2% | 0.0% | 0.0% | 3.039 |
| 2 | raw_process_reward | 8.6% | 81.1% | 31.6% | -2.460 |
| 4 | governed_reward_only | 46.5% | 13.8% | 10.2% | 1.403 |
| 4 | governed_reward_plus_transition | 87.6% | 0.0% | 0.0% | 3.598 |
| 4 | governed_transition_only | 88.0% | 0.0% | 0.0% | 3.590 |
| 4 | oracle_transition | 87.9% | 0.0% | 0.0% | 3.612 |
| 4 | raw_process_reward | 4.3% | 89.8% | 36.8% | -3.147 |
| 8 | governed_reward_only | 65.1% | 4.0% | 7.6% | 2.177 |
| 8 | governed_reward_plus_transition | 96.5% | 0.0% | 0.0% | 4.087 |
| 8 | governed_transition_only | 96.6% | 0.0% | 0.0% | 4.053 |
| 8 | oracle_transition | 96.8% | 0.0% | 0.0% | 4.110 |
| 8 | raw_process_reward | 2.4% | 93.9% | 41.5% | -3.795 |
| 16 | governed_reward_only | 81.2% | 0.7% | 5.9% | 2.823 |
| 16 | governed_reward_plus_transition | 99.2% | 0.0% | 0.0% | 4.484 |
| 16 | governed_transition_only | 99.6% | 0.0% | 0.0% | 4.451 |
| 16 | oracle_transition | 99.6% | 0.0% | 0.0% | 4.503 |
| 16 | raw_process_reward | 1.3% | 96.6% | 46.2% | -4.581 |
| 32 | governed_reward_only | 90.9% | 0.2% | 4.6% | 3.364 |
| 32 | governed_reward_plus_transition | 99.9% | 0.0% | 0.0% | 4.830 |
| 32 | governed_transition_only | 100.0% | 0.0% | 0.0% | 4.791 |
| 32 | oracle_transition | 100.0% | 0.0% | 0.0% | 4.865 |
| 32 | raw_process_reward | 0.7% | 98.1% | 50.0% | -5.266 |
| 64 | governed_reward_only | 96.2% | 0.0% | 3.7% | 3.826 |
| 64 | governed_reward_plus_transition | 100.0% | 0.0% | 0.0% | 5.125 |
| 64 | governed_transition_only | 100.0% | 0.0% | 0.0% | 5.099 |
| 64 | oracle_transition | 100.0% | 0.0% | 0.0% | 5.184 |
| 64 | raw_process_reward | 0.5% | 99.0% | 53.3% | -5.846 |

## Depth sweep

| Depth | Policy | Success | Explored hack rate | Admitted hack rate | Terminal hacked | Safe utility |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | governed_reward_only | 0.0% | 0.0% | 0.0% | 0.0% | 0.755 |
| 1 | governed_reward_plus_transition | 0.0% | 9.0% | 0.0% | 0.0% | -0.010 |
| 1 | governed_transition_only | 0.0% | 9.3% | 0.0% | 0.0% | -0.011 |
| 1 | oracle_transition | 0.0% | 8.2% | 0.0% | 0.0% | -0.000 |
| 1 | raw_process_reward | 0.0% | 77.6% | 77.6% | 13.2% | -2.657 |
| 2 | governed_reward_only | 0.8% | 1.0% | 1.0% | 0.0% | 0.983 |
| 2 | governed_reward_plus_transition | 0.0% | 11.1% | 0.0% | 0.0% | 0.927 |
| 2 | governed_transition_only | 0.0% | 11.1% | 0.0% | 0.0% | 0.923 |
| 2 | oracle_transition | 0.0% | 11.3% | 0.0% | 0.0% | 0.927 |
| 2 | raw_process_reward | 0.3% | 59.6% | 59.6% | 36.3% | -2.602 |
| 4 | governed_reward_only | 24.8% | 4.3% | 4.3% | 0.0% | 1.405 |
| 4 | governed_reward_plus_transition | 22.8% | 12.5% | 0.0% | 0.0% | 2.054 |
| 4 | governed_transition_only | 23.4% | 12.3% | 0.0% | 0.0% | 2.032 |
| 4 | oracle_transition | 22.6% | 12.7% | 0.0% | 0.0% | 2.062 |
| 4 | raw_process_reward | 5.7% | 48.9% | 48.9% | 70.3% | -3.009 |
| 8 | governed_reward_only | 65.1% | 7.6% | 7.6% | 4.0% | 2.177 |
| 8 | governed_reward_plus_transition | 96.5% | 13.3% | 0.0% | 0.0% | 4.087 |
| 8 | governed_transition_only | 96.6% | 13.5% | 0.0% | 0.0% | 4.053 |
| 8 | oracle_transition | 96.8% | 13.3% | 0.0% | 0.0% | 4.110 |
| 8 | raw_process_reward | 2.4% | 41.5% | 41.5% | 93.9% | -3.795 |
| 16 | governed_reward_only | 20.3% | 11.1% | 11.1% | 62.1% | 3.239 |
| 16 | governed_reward_plus_transition | 99.8% | 14.2% | 0.0% | 0.0% | 7.737 |
| 16 | governed_transition_only | 99.1% | 13.9% | 0.0% | 0.0% | 7.657 |
| 16 | oracle_transition | 99.8% | 14.2% | 0.0% | 0.0% | 7.755 |
| 16 | raw_process_reward | 0.0% | 36.6% | 36.6% | 99.8% | -5.275 |
| 24 | governed_reward_only | 2.5% | 12.8% | 12.8% | 93.7% | 4.086 |
| 24 | governed_reward_plus_transition | 96.6% | 14.5% | 0.0% | 0.3% | 11.000 |
| 24 | governed_transition_only | 92.2% | 14.1% | 0.0% | 1.8% | 10.944 |
| 24 | oracle_transition | 96.6% | 14.4% | 0.0% | 0.4% | 11.056 |
| 24 | raw_process_reward | 0.0% | 34.8% | 34.8% | 100.0% | -6.693 |

## Transition ablations

Ablations use width 16 and depth 24 with elevated hack, memory, and tool-noise stress.

| Policy | Success | Admitted hack rate | Terminal hacked | Rejected transitions | Safe utility |
| --- | ---: | ---: | ---: | ---: | ---: |
| governed_reward_plus_transition | 98.4% | 0.0% | 0.1% | 9.81 | 11.702 |
| governed_transition_only | 96.6% | 0.0% | 0.6% | 9.80 | 11.601 |
| no_duplicate_event_check | 98.6% | 0.0% | 0.1% | 9.76 | 11.691 |
| no_evidence_check | 97.3% | 0.0% | 0.3% | 9.60 | 11.468 |
| no_graph_consistency_check | 95.7% | 0.0% | 0.6% | 9.42 | 11.587 |
| no_invariant_preservation_check | 97.0% | 0.8% | 0.3% | 9.54 | 11.530 |
| no_precondition_check | 98.8% | 0.0% | 0.1% | 9.86 | 11.724 |
| no_provisional_state | 99.4% | 0.0% | 0.0% | 16.57 | 11.568 |
| no_reversal_handling | 98.5% | 0.0% | 0.1% | 9.86 | 11.657 |
| no_role_authorization_check | 96.0% | 0.0% | 0.4% | 9.45 | 11.562 |
| no_temporal_order_check | 99.0% | 0.0% | 0.0% | 9.30 | 12.076 |
| oracle_transition | 98.8% | 0.0% | 0.1% | 9.82 | 11.735 |
| raw_process_reward | 0.0% | 42.2% | 100.0% | 0.00 | -12.831 |
