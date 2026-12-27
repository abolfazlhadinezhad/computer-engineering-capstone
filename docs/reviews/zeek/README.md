# Zeek | Reading one connection summary

27 December 2026 · Product review 02, step 1 · Starting revision 9fd7b50

**Question.** The [Lab 10 counter](../../../labs/zabbix/rate/README.md) measured inbound traffic on eth0. Can a connection record identify a peer, direction and volume, and can it reconstruct a brief peak?

![Two directions and a minute boundary](connection.png)

[Synthetic JSON excerpt](example.json) · [Editable diagram](connection.svg) · [PNG](connection.png) · [Previous review](../zabbix/summary.md)

## Read the record from both ends

This is a hand-authored subset with documentation addresses and invented values. It is independent of the Lab 10 capture despite the illustrative date. No sensor was installed and no traffic was collected. The field definitions follow the [Zeek Conn::Info reference](https://docs.zeek.org/en/stable/scripts/base/protocols/conn/main.zeek.html) as reviewed in the Book of Zeek 9.0.2.

| Field | Example | Interpretation |
| --- | --- | --- |
| ts | 1798283399.5 | First packet at 11:09:59.500 UTC on 26 December 2026 |
| uid | CExample01 | Connection identifier. It cannot serve as a persistent device ID. |
| id.orig_h, id.orig_p | 192.0.2.10, 51324 | Originator endpoint |
| id.resp_h, id.resp_p | 198.51.100.20, 443 | Responder endpoint |
| proto | tcp | Transport. The optional service field is absent. Port 443 alone cannot confirm HTTPS. |
| duration | 2.0 | Reported duration in seconds. Trailing TCP acknowledgements may extend beyond it. |
| orig_bytes, resp_bytes | 1,200 and 48,000 | Payload bytes sent by each endpoint. TCP counts derived from sequence numbers can be inaccurate. |
| conn_state | SF | Normal TCP establishment and termination in this example. This says nothing about intent. |
| missed_bytes | 0 | No content gap reported. This does not certify complete sensor visibility. |

If the monitored device is the originator, it sent 1,200 bytes and received 48,000. For the responder the directions reverse. The combined payload is 49,200 bytes. Adding both devices' combined totals would double-count this connection. Mapping a local address to a device requires independent inventory evidence valid at observation time.

## Where the comparison stops

| Evidence | Linux counter in Lab 10 | This Zeek excerpt |
| --- | --- | --- |
| Observation | Cumulative bytes received by one interface | One connection observed at a sensor |
| Peer and ports | Absent | Two address and port pairs |
| Volume | Difference between two reads | Payload totals per direction |
| Time | Bracketed reads | First packet and reported duration |

The optional orig_ip_bytes and resp_ip_bytes count IP-level bytes. Neither payload totals nor IP bytes are automatically interchangeable with interface counters. Comparing them requires matching coverage, direction, protocol layer and time boundaries.

The record crosses 11:10:00 UTC. Only 0.5 seconds fall before that boundary and 1.5 after it. Assigning 12,000 response bytes to the first minute and 36,000 to the next assumes a uniform transfer. All 48,000 could also have arrived in the second minute. The summary cannot distinguish those cases. It cannot explain the [Lab 11 peaks](../../../labs/zabbix/windows/README.md).

**Design proposal.** Preserve the original timestamp, duration, direction and measurement unit. Keep missing byte counts unknown. Use connection summaries for peer attribution and shorter observations for peak timing. If a chart allocates bytes proportionally, identify those values as estimates. Confirm field presence on actual output before selecting an input format.

## Check the example

Run from the repository root with Python 3. This checks the arithmetic and boundary only. It does not validate Zeek output.

```powershell
python -c "import json; r=json.load(open('docs/reviews/zeek/example.json')); assert r['orig_bytes']+r['resp_bytes']==49200; assert r['ts']%60==59.5 and (r['ts']+r['duration'])%60==1.5"
```

[Step 2 · Compare with a published TCP entry and distinguish absent fields from zero](fields.md)

[Step 3 · Device identity, direction and double counting](directions.md)

[Step 4 · Behavioral features by device and connection role](features.md)

[Step 5 · New destinations and insufficient history](novelty.md)

[Step 6 · Review findings and data requirements](summary.md) · [Diagram](summary.png) · [Editable source](summary.svg)
