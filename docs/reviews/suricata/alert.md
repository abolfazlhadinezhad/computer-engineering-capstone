# Suricata | Reading one published alert

28 December 2026 · Review 03, step 2 · [Previous exercise](README.md) · [Editable diagram](alert.svg) · [Rendered image](alert.png)

**Brief.** A device opens a connection. A later packet triggers a rule in the opposite direction. Which endpoint should a dashboard show as the initiator, and can it report a block?

**Source.** In the [Suricata 8.0.2 event format reference](https://docs.suricata.io/en/suricata-8.0.2/output/eve/eve-json-format.html), locate section 15.1.2.1.1 and the first alert under flow 1676750115612680. Compare sections 15.1.2.2.1 and 15.1.2.2.2 for action and verdict. This is a published example, with no independent confirmation of an incident. We use selected facts and endpoint aliases A and B. No original traffic or executable content is needed.

![Client A opens a flow toward server B. Packet 130 travels back to A. The final verdict is unknown.](alert.png)

## 1. Read the outer event before the nested objects

The record uses JavaScript Object Notation (JSON). A dot below means “open the named object and read its field”. For example, `src_port` and `flow.src_port` occur at different levels. All times below are on 18 September 2023 in Coordinated Universal Time (UTC).

| Field | Observation | How to read it |
| --- | --- | --- |
| `event_type` | `alert` | This record reports a rule match. Other event types can describe the same conversation. |
| `timestamp` | 06:13:41.532140 | Event time. Keep collection and dashboard arrival times separate. |
| `flow_id` | 1676750115612680 | Flow identifier for related Suricata records. Scope it to the capture or sensor run. It cannot identify a device across sessions. |
| `pcap_cnt` | 130 | Packet capture counter locating the triggering packet in this capture. It does not count alerts. |
| `proto`, `app_proto` | TCP, HTTP | Transmission Control Protocol carries Hypertext Transfer Protocol traffic. These describe different layers. |
| `src_ip`, `src_port` | B, 35361 | Source Internet Protocol (IP) address and port for this event. |
| `dest_ip`, `dest_port` | A, 49175 | Event destination. |
| `direction` | `to_client` | Traffic is heading toward the client. This agrees with the reversed endpoint pairs. |
| `tx_id` | 1 | Application transaction identifier within this flow. |

## 2. Compare the flow and transaction

The nested `flow` object starts at 06:13:33.324862. Its source is A on port 49175 and its destination is B on port 35361. The event occurs **8.207278 seconds** after that start. This interval measures neither detector latency nor total connection duration.

| Direction | Packet counter | Byte counter |
| --- | --- | --- |
| A to B | `pkts_toserver` = 13 | `bytes_toserver` = 1,616 |
| B to A | `pkts_toclient` = 12 | `bytes_toclient` = 8,044 |

These are flow counters at the alert. Do not equate them with Zeek application payload totals or add them again for every alert on the same flow.

The nested `http` object describes a POST request and response status 200 (OK). The request method can appear on a response-side alert because it describes the transaction. A successful application response tells us nothing about whether the content was safe. The associated file entry has `stored: false`, so this entry does not supply a saved file for analysis.

**A misleading join.** The separate HTTP example further down the same source uses this flow identifier but transaction 0. Joining on flow alone would attach the wrong request to transaction 1. Retain the flow link, require matching transaction identifiers for transaction details and leave missing matches unresolved.

## 3. Read the rule evidence

| Nested field | Value or paraphrase | Meaning |
| --- | --- | --- |
| `alert.gid` | 1 | Generator identifier. Keep it alongside the signature identifier. |
| `alert.signature_id` | 2045001 | Identifies the matching signature. Many events may share it. |
| `alert.rev` | 1 | Rule revision. Preserve it when comparing runs after rule updates. |
| `alert.signature` | Inbound configuration associated with LeftHook | The rule author's description. The exact matching condition requires the rule text. |
| `alert.category` | Network Trojan classification | A classification assigned to the rule. Host compromise remains unverified. |
| `alert.severity` | 1 | Numeric priority. It gives no probability of infection. |
| `alert.metadata` | Client target, severity label Major | Publisher annotations. A target label does not establish the device's actual operating system. |
| `alert.action` | `allowed` | This match reports no block. Other decisions can still affect the packet. |
| `verdict.action` | Absent | The outer record has no verdict object. Preserve an unknown final decision. |

For comparison, in inline Intrusion Prevention System (IPS) mode another matching rule can cause a final `drop` even when this alert says `allowed`. A drop means the engine decided to discard the packet. An explicit pass decision still cannot prove end-to-end delivery. The separate verdict example in the manual does not belong to packet 130.

## 4. Check the interpretation offline

Run this in PowerShell with Python 3 and assertions enabled. Inputs are hand-selected facts from the source. The second verdict case is invented to check the distinction.

```powershell
@'
from datetime import timedelta
start = timedelta(seconds=33, microseconds=324862)
event = timedelta(seconds=41, microseconds=532140)
assert event - start == timedelta(seconds=8, microseconds=207278)
flow = (("A", 49175), ("B", 35361))
packet = (("B", 35361), ("A", 49175))
assert packet == flow[::-1]
key = (1676750115612680, 1)
other = (1676750115612680, 0)
assert key[0] == other[0] and key != other
for verdict, expected in [({}, "unknown"), ({"action": "drop"}, "drop")]:
    row = {"alert": {"action": "allowed"}, "verdict": verdict}
    if not verdict:
        del row["verdict"]
    assert row.get("verdict", {}).get("action", "unknown") == expected
print(event - start, "B to A | separate transactions | unknown / drop")
'@ | python -B -
```

Expected output is `0:00:08.207278 B to A | separate transactions | unknown / drop`. This checks arithmetic and interpretation only. It cannot validate the original capture, rule or sensor.

**Proposed dashboard wording**

Traffic from B toward client A. Rule 2045001 matched. Final packet decision unknown. Avoid assigning an attacker role or counting a confirmed infection.

Next, return to the [benign marker](README.md) and identify which conditions belong in the rule header and which belong in its options.
