# AlephN Pairs

Measure the difference in success rates between two conditions on matched trials. Pairs reads a local CSV file and writes text or JSON to standard output. It uses only the Python 3.10+ standard library.

## Try the synthetic example

From the directory containing `pairs.py`, run

```sh
python3 pairs.py synthetic.csv A B --vary plan
python3 pairs.py synthetic.csv A B --vary plan --json > report.json
python3 -B -m unittest -v test_pairs
```

All observations in [synthetic.csv](synthetic.csv) are fictional. In five complete pairs, A passed twice and B passed three times. The paired difference is +20 percentage points. The other three pairs include a timeout, a missing row and an unscored response. Across all eight keys, the difference could range from −12.5 to +25 points. The direction of the effect is uncertain.

## Prepare a comparison

Use the [observation log](https://alephn.org/research/evaluation/observations.csv) and [protocol](https://alephn.org/research/evaluation/). Define a binary success criterion before collecting results. Interleave runs, keep the rest of the conditions fixed and use only material you may evaluate.

```sh
python3 pairs.py observations.csv standard premium --vary plan
```

Pass the exact baseline label first, then the comparison label. The tool checks these fields in a UTF-8 CSV with a header. It trims surrounding whitespace and compares strings case-sensitively. Use the same spelling for every repeated value, including trial numbers and settings.

| Columns | Requirements |
| --- | --- |
| `run_id`, `utc_time` | Each row needs its own ID and a UTC time such as `2026-01-10T10:01:10Z`. |
| `task_id`, `prompt_set_version`, `criterion`, `trial` | Together identify a pair. Use one trial ID for the two observations. Start a fresh ID for a repeat. |
| `condition` | One of the two requested labels, at most once per pair. A duplicate invalidates the file. |
| `plan`, `advertised_model`, `region`, `settings`, `tool_access` | Supply all five values. Name the one factor under study with `--vary`. It must differ between the two rows and remain fixed per condition within a report group. The other four must match within the pair. |
| `reported_model` | Record the observed label when available. A difference appears in the report because it could help explain an outcome. |
| `score`, `error_code` | Use `1` for success or `0` for failure. Leave the score empty on service errors and supply an error code. Both fields empty mean unscored. |

Optional columns such as latency, notes and evidence references are ignored. Keep these for your own review. A file containing more than two conditions must be split into planned comparisons first. Exit code 0 means each group has a complete pair, 1 means at least one group lacks any complete pair and 2 indicates an input error.

## Interpret the estimates

Each version and criterion gets a separate report. The estimate weights every complete pair equally. Subtract the count of pairs where only the baseline passed from the count where only the comparison passed. Divide by the number of complete pairs and multiply by 100 for percentage points.

**Sampling uncertainty.** A conservative 95% Hoeffding interval allows repeated trials within a task to be dependent. It assumes independent tasks, fixed trial counts and a fixed selection of complete pairs. For each task let `w` be its fraction of the complete pairs. The interval extends `100 × sqrt(2 × ln(40) × sum(w²))` points on either side, clipped to the possible range of −100 to +100. Small samples can yield the entire range. The interval concerns the expected difference for this design. Shared outages, correlated tasks, selective missingness or stopping on a favorable result can undermine that interpretation. Intervals apply separately to each group.

**Missing observations.** The possible range assigns each missing score its most favorable and least favorable value for the difference, holding every observed score fixed. This is a sensitivity check on the recorded keys. It cannot account for pairs missing from both conditions. Reconcile the keys against the planned trial list.

Check which condition ran first, account and time differences, model labels and omitted rows before interpreting any change. A score difference alone cannot identify hidden routing, intent or legal status. The JSON report includes task IDs and row references. Review them before sharing.

## License

The code, tests, documentation and synthetic sample in this directory are licensed under the [AlephN Reciprocal License, version 1.0](https://alephn.org/licenses/arl-1.0). The complete terms are in [LICENSE](LICENSE). The custom reference is `LicenseRef-AlephN-ARL-1.0`. ARL is a source-available license with eligibility conditions. This notice applies only to Pairs.
