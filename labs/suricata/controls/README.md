# Lab 06 | Does the marker rule follow content across both layouts?

1 January 2027 · Base revision eb34472 · [Previous review](../triage/README.md) · [Rule](../../../docs/reviews/suricata/marker.rules)

**Brief.** Verify that the same rule alerts when a request contains the test word and stays silent on an equal-length control, with and without a segment boundary inside the word. All four flows are authorized and benign. The positive class means **marker present**.

[Runner](evaluate.py) · [Observed summary](observed.json) · [Scoring tests](test_score.py) · [Editable diagram](matrix.svg) · [Rendered image](matrix.png)

![Two matching marker flows and two silent controls in the same two layouts](matrix.png)

## 1. Define the four cases before replay

[Lab 03](../segments/README.md) established two positive cases. This lab repeats both with fresh captures and adds two controls. [Lab 01](../README.md) repeated each word sixteen times. Its samples cannot substitute for this single-occurrence design.

Use one client request and one server reply per flow. The [generator](../../zeek/exchange.py) sends an eight-byte word followed by 120 periods. Every reply contains 1,024 bytes. The fixed client and server share an isolated loopback interface. The two input factors are the word and the layout of the request in Transmission Control Protocol (TCP) segments.

| Input label | Layout | Actual client payloads | Expected result |
| --- | --- | --- | --- |
| Present | Single | `capstone` and padding in frame 4 | Alert |
| Present | Split | `cap` in frame 4, `stone` and padding in frame 6 | Alert |
| Absent | Single | `notebook` and padding in frame 4 | No alert |
| Absent | Split | `not` in frame 4, `ebook` and padding in frame 6 | No alert |

The split cases have 3 and 125 request bytes. This is a paired functional check. Each flow changes one factor relative to a neighbor. The request label is assigned before starting the engines. The parser confirms the content independently of Suricata results.

## 2. Run locally

Use Docker Desktop with Linux containers, Python 3.11 or newer and assertions enabled. Open PowerShell in the repository root. The small scoring test uses only the committed summary and standard library. The two following commands generate fresh traffic for two trials.

```powershell
python -B labs/suricata/controls/test_score.py
python -B labs/suricata/controls/evaluate.py
python -B labs/suricata/controls/evaluate.py
```

The [shared harness](../segments/compare.py) and [capture reader](../trace/check.py) pin images by digest. Temporary workers have no external network. Only the generator gets raw socket access inside its isolated container. The engine may download missing images before startup. Zeek 9.0.2 and Suricata 8.0.2 each read the same file per case. The loopback checksum settings are unchanged from Lab 02. Suricata uses single mode and only signature 1000001 revision 1.

Each invocation generates its own original synthetic inputs. There is no outside dataset, training, evaluation split or random seed. The capture times and transport state can vary. Files remain under the ignored `labs/suricata/runs/controls/<run>/` folder. Each case stores a packet capture and engine records. The root contains `summary.json` after all four cases have been processed. The [published copy](observed.json) contains only measurements. This runner does not import events into the frozen EveBox snapshot or change its archive history.

## 3. Check evidence before counting silence

1. Verify the captured byte sequence, segment sizes, relative sequence and acknowledgement numbers and exact reply. The [earlier model](../../../docs/reviews/suricata/stream.py) independently checks the first eight bytes.
2. Require one Zeek connection and one Suricata flow per capture. Check both directions against frame counts and byte totals. Zeek must report normal establishment and termination (state `SF`) and zero reported missed bytes.
3. Verify the flow's alert flag agrees with the event records. Require every alert to have the correct flow, signature and revision. A missing flow, incomplete layout or inconsistent output stops the run. It cannot earn a true negative.
4. Count one decision per case. The list `alerts` contains frame numbers. A value of `[10]` means one alert associated with frame 10. Repeated matching alerts in a flow still count as one positive decision.

## 4. Results

Two complete trials yielded identical summaries. The initial development attempt stopped before capture because the parent folder for the control case was absent. Creating the case folder with its parents fixed setup. No partial run was scored.

| Case | Frames | Internet Protocol bytes | Frame bytes | Alert frames | Decision |
| --- | ---: | ---: | ---: | --- | --- |
| Single marker | 10 | 1,688 | 1,828 | 8 | True positive |
| Split marker | 12 | 1,792 | 1,960 | 10 | True positive |
| Single control | 10 | 1,688 | 1,828 | None | True negative |
| Split control | 12 | 1,792 | 1,960 | None | True negative |

Within each layout the marker and control had the same total frame bytes. Changing the layout added 132 bytes in both pairs. Only the marker cases produced alerts. The observed frame numbers refer to these captures and may change after regeneration.

| Independent label | Alert | No alert |
| --- | ---: | ---: |
| Marker present | 2 true positives (TP) | 0 false negatives (FN) |
| Marker absent | 0 false positives (FP) | 2 true negatives (TN) |

Using the [previous metric definitions](../../../docs/reviews/suricata/metrics.md), accuracy was 4/4, precision was 2/2, recall was 2/2, the F1 score was 1 and the false positive rate was 0/2. The repeat checks consistency. It adds no new types of input. The [scoring tests](test_score.py) also reverse row order, reject incomplete or repeated cases, duplicate alert rows and inject one error of each kind into a copy.

**Security interpretation.** A single missed marker would lower recall to 50%. One false alert on a control would raise the false positive rate to 50%. This tiny sample cannot establish a population rate. In particular, no attack was introduced, so attack recall is unmeasurable here. The [Lab 05 decision](../triage/README.md) remains valid.

## 5. Troubleshooting

An unexpected classification raises an error after saving the summary. A setup or evidence failure can leave only the available files. Check the failed stage, preserve the evidence, and do not merge partial cases across runs. Frame positions and byte counts are observations, not universal constants. If comparing results, inspect content and segmentation before attributing differences to the rule.
