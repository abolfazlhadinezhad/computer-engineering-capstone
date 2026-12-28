# Suricata | Which records describe the same transaction?

28 December 2026 · Review 03, step 5 · Follows [packet processing](stream.md) at 5f5a0b8

**Brief.** Revisit the [published alert](alert.md) with four neighboring records. Can a dashboard show the correct request context and count the observed traffic once, even when records arrive in a different order?

[Selected fields](events.jsonl) · [Offline exercise](events.py) · [Editable diagram](events.svg) · [Rendered image](events.png)

![One flow with transaction identifiers 0, 1 and 3. Only transaction 0 links the separate web and file records.](events.png)

## 1. Read the envelope

Suricata calls its Extensible Event Format **EVE**. The [output configuration](https://docs.suricata.io/en/suricata-8.0.2/output/eve/eve-json-output.html) controls which records are written. A typical file is named `eve.json`. Read one JavaScript Object Notation (JSON) object per line. Each event can contain several nested objects. Use the top-level `event_type` to decide what the line represents.

The [8.0.2 format reference, section 15.1.2.1.1](https://docs.suricata.io/en/suricata-8.0.2/output/eve/eve-json-format.html) groups five examples under flow identifier 1676750115612680. The local JSON Lines file retains selected facts from those examples in publication order. It omits network addresses, header contents and file data. This is a partial teaching sample, with no original capture, incident labels or claim of exhaustiveness.

| Field | Scope | Mistake to avoid |
| --- | --- | --- |
| `timestamp` | Time reported on this event | Treating file position as time or silently replacing an inconsistent clock value |
| `event_type` | Kind of record | Counting every embedded `http` object as a new request |
| `flow_id` | Conversation within the observation context | Using it as a long-lived device identity |
| `pcap_cnt` | Packet number in a packet capture (PCAP), when available | Dropping all but one record for a packet |
| `tx_id` | Transaction identifier within the flow | Treating zero as missing or assuming a transaction has just one event |

## 2. Follow the records

The application protocol here is Hypertext Transfer Protocol (HTTP). The packet numbers below help locate evidence in the original capture. The summary describes a broader interval.

| Record | Packet | Transaction | Interpretation |
| --- | ---: | ---: | --- |
| `http` | 70 | 0 | Status 200 (OK), reported length 212. |
| `fileinfo` | 70 | 0 | File size 137. Read the identifier inside `fileinfo.tx_id`. File size and HTTP length describe different fields. |
| `alert` | 130 | 1 | Signature 2045001. Its nested HTTP context reports status 200 and length 5,362. No separate HTTP row for transaction 1 appears in this excerpt. |
| `anomaly` | 2878 | 3 | The application parser could not pair a response with its request. The cause is unresolved. This does not classify the device's behavior. |
| `flow` | absent | absent | Summary for the conversation. The `alerted` flag is true. It cannot tell us the number of alerts. |

**Why keep both rows for packet 70?** Their timestamps and packet numbers coincide, yet one describes an application exchange and the other a file. Removing duplicates by timestamp or packet number would discard evidence. Conversely, joining the alert with every HTTP row by flow would attach details from transaction 0 to transaction 1. Keep the embedded context and leave the separate link unresolved. The absence of transaction 2 from the excerpt proves nothing about the underlying traffic.

## 3. Choose the counting unit

For this exercise scope a flow by source run and flow identifier. Add the transaction identifier to group application evidence. Store a list of events per group. Missing transaction identifiers remain unassigned within the flow. Two missing identifiers never justify a transaction link. Conflicting nested and outer file identifiers trigger an error. For a future importer, retain a separate source file and record position to recognize an exact replay of the same input.

| Observation | Toward server | Toward client | Sum in bytes |
| --- | ---: | ---: | ---: |
| Alert snapshot | 1,616 | 8,044 | 9,660 |
| Flow summary | 3,536,402 | 94,102 | 3,630,504 |

Use the summary once. Adding its earlier snapshot would report 3,640,164 bytes, an overcount of 9,660. The example uses the reported flow counters without equating them with application payload or bytes in a particular minute. For a missing or repeated summary the exercise returns an unknown total. It does not choose one by file order.

**Time check.** On 18 September 2023 in Coordinated Universal Time (UTC), the summary's outer timestamp is 06:13:21.216460. Its nested start is 06:13:33.324862 and end is 06:14:13.752399. The outer timestamp precedes the stated start by 12.108402 seconds. Preserve all three values and flag this sample before time-window analysis. The source does not establish a cause.

## 4. Replay without a sensor

Run from the repository root with Python 3.11 or newer and assertions enabled. Keep the fixture beside the script. The standard library reads the five fixed lines without network access.

```powershell
python -B docs/reviews/suricata/events.py
```

Expected output

```text
120 orders passed | tx 0: fileinfo + http | tx 1: alert | tx 3: anomaly
Flow bytes: 3630504 | excluded snapshot: 9660
Review timestamp: precedes start by 12.108402 seconds
```

All five factorial (120) input orders should give the same memberships and volume. Synthetic controls check separate runs, missing or conflicting identifiers, and missing or repeated summaries. The script assumes one known flow for the total. It is an example-specific check, with no live Suricata execution or general ingestion benchmark.

**Device profile implication.** Keep directional totals, observed transaction groups, rule hits and parser issues as separate features. Before attributing any to a device, require a time-valid address assignment and a known observation point as in the [Zeek review](../zeek/directions.md). The reduced fixture cannot establish an owner. Next, examine which independent labels would justify calling a match a true or false positive.
