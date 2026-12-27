# Zeek | What does an absent field mean?

27 December 2026 · Product review 02, step 2 · Starting revision c1070f6

**Question.** Can we assign the bytes in one published record to a local device without guessing? The record supports directional totals. It leaves local membership unspecified.

[Step 1 and synthetic example](README.md) · [Editable diagram](fields.svg) · [Rendered image](fields.png) · [Arithmetic and missing-value checks](verify_fields.py)

![Directional payload and IP totals with explicit zero and omitted fields](fields.png)

## Read one published record

Use the second JSON entry in the [Book of Zeek conn.log walkthrough](https://docs.zeek.org/en/current/reference/logs/conn.html), UID `C5bLoe2Mvxqhawzqqd`. The reference displayed version 9.0.2 at review time. This is a secondary analysis of published measurements. No local deployment, packet capture or address lookup was performed. The diagram and check retain only selected facts.

| Question | Step 1 synthetic excerpt | Published TCP entry |
| --- | --- | --- |
| What did the originator send? | 1,200 payload bytes | 77 payload bytes in a direction with 6 packets and 397 IP bytes |
| What did the responder send? | 48,000 payload bytes | 295 payload bytes in a direction with 4 packets and 511 IP bytes |
| Is the service identified? | Port 443, service absent | Port 80 and an explicit http service |
| How long did it last? | 2 seconds | About 254 ms |
| Was a content gap reported? | Zero missed bytes | Zero missed bytes |
| Which side was local? | Neither locality field supplied | Neither locality field supplied |

The total payload is 77 + 295 = 372 bytes. The IP total is 397 + 511 = 908 bytes. Adding those two totals would double-count payload. The 536-byte difference alone does not identify a cause or measure packet loss. Keep the measurement layer visible when comparing with the [Lab 10 interface counter](../../../labs/zabbix/rate/README.md).

If inventory independently identifies the originator as the monitored device, the inbound payload is 295 bytes. For the responder it is 77. A dashboard cannot choose between them from the two missing locality flags. A private address may be a clue, but the monitored network boundary still needs to be defined.

## Distinguish evidence states

The [Conn::Info field definitions](https://docs.zeek.org/en/stable/scripts/base/protocols/conn/main.zeek.html) describe optional fields, state codes and byte semantics.

| Evidence | Interpretation | Proposed handling |
| --- | --- | --- |
| missed_bytes explicitly equals 0 | No content gap reported by this field | Preserve zero. Capture completeness remains unproven. |
| local_orig or local_resp omitted | No explicit classification for that side | Keep unknown distinct from an explicit false. |
| A directional byte count is absent | Overall payload cannot be calculated from the pair | Keep the available direction and mark the total unknown. |
| SF in the reviewed TCP entry | Normal establishment and termination | Keep protocol state separate from a security verdict. |
| S0 in the reference definitions | Attempt observed without an observed reply | Do not infer the remote cause or fill absent fields with zeros. |

The S0 case is a documented contrast. The reviewed entry was SF. In the separate OSPF illustration on the same walkthrough page, four originator packets account for 768 IP bytes even though orig_bytes is explicitly zero. This demonstrates why a zero in one measurement cannot stand for no network activity.

## Reproduce the narrow check

From the repository root run `python docs/reviews/zeek/verify_fields.py` with assertions enabled. It checks the two totals and both possible inbound directions. The missing-count, explicit-zero and false cases are constructed tests. The script does not parse a live log or independently establish which endpoint was local.

**Next decision.** Before selecting a schema, define how an authorized local inventory maps an endpoint to a device at the observation time. Handle internal-to-internal traffic separately to avoid counting the same connection twice in network totals.
