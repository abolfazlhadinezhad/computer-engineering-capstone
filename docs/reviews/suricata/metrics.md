# Suricata | Can 99% accuracy hide every threat?

28 December 2026 · Review 03, step 6 · [Previous exercise](events.md)

**Brief.** Evaluate whether a labeled flow generated at least one relevant alert. Compare a silent baseline with an invented detector on the same 1,000 flows. This exercise measures the consequences of counting choices. Neither scenario reports Suricata performance.

[Python exercise and synthetic inputs](metrics.py) · [Editable diagram](metrics.svg) · [Rendered image](metrics.png)

![Both scenarios are 99 percent accurate. Only the second detects eight of ten threats.](metrics.png)

## 1. Fix the question before counting

The [marker rule](marker.md) intentionally reports a harmless word. Finding it is a correct result for the question “is the word present?” Treating that same alert as evidence of a hostile flow would be a false positive on the benign fixture. Decide what the label means before judging the alert.

Here the positive class is a threat-bearing flow. Labels are independently assigned by construction. Within one run, flow identifiers 1 through 10 are threats and 11 through 1,000 are benign. Assume complete coverage and a closed observation interval. Every flow belongs to exactly one class.

- **Silent baseline.** Predict benign for every flow. This control illustrates class imbalance.
- **Example detector.** Flag flows 1 through 8 and 11 through 18. Repeat the alert for flow 1. Seventeen rows represent sixteen flagged flows. Preserve the extra row for workload analysis.
- **Unit.** Score each flow once. Several flows could belong to one incident. This exercise makes no incident-level claim.

## 2. Read the confusion matrix

Rows represent independent labels. Columns represent decisions from the example detector.

| Actual class | Alert present | No alert | Total |
| --- | ---: | ---: | ---: |
| Threat | 8 true positives (TP) | 2 false negatives (FN) | 10 |
| Benign | 8 false positives (FP) | 982 true negatives (TN) | 990 |
| Total | 16 | 984 | 1,000 |

Both scenarios make ten errors. The silent baseline misses ten threats. The example misses two and flags eight benign flows. Accuracy weights those errors equally. Whether that trade is acceptable depends on the harm from missed threats and the review workload.

## 3. Check each denominator

| Metric | Formula | Silent | Example |
| --- | --- | ---: | ---: |
| Accuracy | (TP + TN) / all labeled flows | 99% | 99% |
| Precision | TP / (TP + FP) | Undefined | 50% |
| Recall or sensitivity | TP / (TP + FN) | 0% | 80% |
| F1 score | 2TP / (2TP + FP + FN) | 0% | 61.54% |
| False positive rate | FP / (FP + TN) | 0% | 0.81% |

Eight false positives account for half of the 16 flagged flows, yet only 8 of 990 benign flows. The two percentages answer different questions. F1 combines precision and recall using their harmonic mean when defined. The counts formula still gives zero for the silent example because ten positives were missed. F1 ignores true negatives. See [classification metrics in the scikit-learn guide](https://scikit-learn.org/stable/modules/model_evaluation.html#precision-recall-and-f-measures).

The script preserves undefined ratios as missing. With no alerts, precision has no denominator. With no labeled threats, recall has no denominator. A zero in either place would suggest a measurement we did not make.

## 4. What a Suricata evaluation needs

| Limitation | Risk | Proposed check |
| --- | --- | --- |
| A rule condition also occurs in normal use | Benign flows can trigger the rule. | Include independently verified benign examples with similar traffic. Review the intended rule meaning. |
| Incomplete capture, encrypted content or a stream inspection limit | Required bytes may be unavailable to a content rule. | Record visibility and [inspection depth](https://docs.suricata.io/en/suricata-8.0.2/devguide/internals/engines/stream/inspection_raw_data.html). Check sensor coverage before interpreting silence. |
| Alert limits | [Thresholding](https://docs.suricata.io/en/suricata-8.0.2/rules/thresholding.html) can reduce logged alerts even when rule conditions match. | Pin the rule revision, thresholds and logging settings. State whether the study evaluates delivered alerts or internal matches. |
| Repeated observations | Multiple rows can represent one flow. | Use the [run and flow key](events.md). Report review volume separately from flow counts. |
| Only alerts were retained | Neither silent threats nor silent benign flows can be enumerated. | Start from an independent roster of labeled flows. Link [event records](https://docs.suricata.io/en/suricata-8.0.2/output/eve/eve-json-format.html) to that roster. |

For an end-to-end test of delivered alerts, keep known threats without an alert in the missed count, including failures caused by collection outages. For a separate sensor-only analysis, define visibility criteria in advance and disclose exclusions by class. Never silently discard difficult cases. Keep unlabeled flows outside scored counts and report their number. A parser anomaly or a rule match cannot supply independent truth for its own evaluation.

For a future comparison, freeze the sensor configuration and selected rules before scoring. If tuning is required, use a separate development period and reserve later observations for evaluation. Report the positive fraction, absolute counts and alerts per monitored hour alongside rates. This fixture has no time span. Its ten positives mean one changed decision shifts recall by ten percentage points.

## 5. Reproduce the arithmetic

From the repository root at the step following 1597f6a, use Python 3.8 or newer with assertions enabled. Inputs are original, deterministic and generated in memory. There is no training, data split, random seed, external dataset or sensor dependency.

```powershell
python -B docs/reviews/suricata/metrics.py
```

Compare both printed matrices and rates with the tables. The checks cover repeated alerts, no predicted positives, no actual positives, an empty cohort, conflicting labels and alerts outside the roster. Invalid cohorts raise a validation error. No local Suricata run or detection benchmark was performed.

Next, compare the evidence available from Zabbix, Zeek and Suricata for a single device before deciding which signals to combine.
