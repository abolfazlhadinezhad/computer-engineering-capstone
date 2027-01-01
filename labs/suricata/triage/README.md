# Lab 05 | Triage a Suricata alert in EveBox

1 January 2027 · Based on [Lab 04](../evebox/README.md) at a415ab2 · EveBox 0.32.0 · Suricata 8.0.2

**Decision.** The marker alert correctly identifies an authorized test word. The reviewed exchange requires no incident response. The analyst note and archive history remain accessible under **Alerts**.

[Read-only verifier](verify.py) · [Editable decision diagram](decision.svg) · [Image](decision.png) · [Escalation](escalated.png) · [Comment](comment.png) · [Final history](archive.png)

![Two equal-size flows yield different rule evidence and one benign decision](decision.png)

## 1. Establish the question

An alert records a detection condition. Triage is the initial review of evidence and urgency. An incident decision needs context about harm or a policy violation. Here the [rule](../../../docs/reviews/suricata/marker.rules) asks whether the request contains the literal test word. The [authorized experiment](../README.md) explains why it appears. Neither the severity value 3 nor the loopback address alone establishes intent.

If the capture, ownership or authorization is missing, keep the conclusion open and seek corroboration. Never apply this disposition to unrelated matches by signature alone.

## 2. Validate the evidence

This exercise uses the frozen Lab 01 pair from Lab 04. It does not use the two positive cases from Lab 03. With the original private files present, run from the repository root in PowerShell with Python 3.11 or newer and assertions enabled.

```powershell
python -B labs/suricata/triage/verify.py
```

The script reads the three event records and independently decodes both capture files with the [Lab 02 reader](../trace/check.py). It checks the rule revision, links by flow identifier, matches start times and verifies request and response bytes and directional counters. It never changes EveBox. The final column indicates whether a flow was linked to the alert.

```text
marker 1209898741927049 10 1828 True
control 1213871041117424 10 1828 False
```

Both transfers used the same addresses and ports, ten frames and 1,828 captured bytes. The marker request contained sixteen copies of `capstone`. The control contained sixteen copies of `notebook`. Each received the same 1,024-byte response. The snapshot at the alert contains 1,696 bytes. Use the final flow once for volume. The control is silent for this rule in this snapshot. A silent sensor alone cannot certify safety.

If the original snapshot or captures are absent, follow [Lab 04 setup](../evebox/README.md). Regenerated identifiers and counts may vary. A failed assertion requires investigating the input pair before acting. A snapshot from another run may refer to different captures.

## 3. Review actions and observed state

Open [EveBox](https://127.0.0.1:18084/) using the [local sign-in instructions](../evebox/README.md). Set the time range to **All** because the capture is from 28 December 2026. To inspect the completed review, choose **Alerts**, open **Marker found** and read **History**. The following actions were already performed on this single occurrence.

1. **Escalate** temporarily marked the alert for closer review as a training exercise. The alert appeared in **Escalated**. No external message was sent.

![Escalated occurrence with its linked flow](escalated.png)

2. **Add Comment** recorded the reason for the decision, signature revision and control identifier. The note was saved under the local administrator account. The original input records were left unchanged.

![Saved analyst comment in EveBox](comment.png)

3. **De-escalate** cleared the temporary review flag. **Archive (1)** removed the occurrence from Inbox. After restarting only EveBox and signing in again, Escalated was empty and Alerts still held the occurrence and all four history entries.

![Archived alert after restart with the four recorded actions](archive.png)

Archiving changes the review queue. It does not block traffic, change the rule or assign an independent training label. No rule suppression was added. A repeated run of the local verifier does not create another comment or reopen the alert.

## 4. Implication for the capstone

Store detection evidence, queue state and analyst disposition separately. Retain who reviewed the case, when, the supporting records and the reason. A correct literal match on a benign fixture cannot establish how a threat classifier performs. This is one retrospective case with known provenance. No live incidents, accuracy estimate or user study were involved.

Continue to [Lab 06, the four-case marker and control comparison](../controls/README.md).
