# Zeek | Which device owns a transfer?

27 December 2026 · Product review 02, step 3 · Starting revision e747533

**Question.** How can a dashboard reconcile per-device usage with traffic crossing the monitored boundary? This offline exercise uses four invented connection summaries and a time-dependent inventory. No deployment, external dataset or captured traffic is involved.

![Four transfers and the boundary of the monitored network](directions.png)

[Previous field review](fields.md) · [Synthetic input](directions.json) · [Executable calculation](directions.py) · [Editable diagram](directions.svg) · [Rendered image](directions.png)

## Resolve three separate questions

1. **Connection roles.** The originator sends orig_bytes to the responder. The responder sends resp_bytes back. Both are payload counts. A connection initiated outside can carry outbound bytes. See the [Zeek connection field definitions](https://docs.zeek.org/en/stable/scripts/base/protocols/conn/main.zeek.html).
2. **Network membership.** The exercise defines 192.0.2.0/24 as local. The first 24 bits identify this example network. We use this explicit boundary in place of optional local_orig and local_resp flags. External means outside this boundary. It does not by itself establish public Internet use.
3. **Device identity.** Map each Internet Protocol (IP) address to a device using the assignment valid at the first packet timestamp (ts). Device A holds 192.0.2.10 from second 0 up to but excluding 150. Device C takes over at 150 until 300. Replaying a record from second 100 must still credit A. Zero or multiple matching assignments yield an unassigned bucket. The example assumes ownership stays fixed during each transfer.

## Trace each connection

Each row contains two amounts. The first follows the initiating direction and the second travels back. Times are synthetic seconds.

| Time | Originator to responder | Forward bytes | Reverse bytes | Network allocation |
| ---: | --- | ---: | ---: | --- |
| 100 | A to B | 1,000 | 3,000 | 4,000 internal |
| 110 | A to external service | 200 | 1,800 | 200 outbound and 1,800 inbound |
| 120 | External service to B | 500 | 100 | 500 inbound and 100 outbound |
| 130 | Unassigned local address to external service | 50 | 350 | 50 outbound and 350 inbound |

The last row stays in the network total because membership is known. Its 400 bytes cannot be credited to a named device. The bucket may contain several devices.

| Local attribution | Sent | Received | Combined |
| --- | ---: | ---: | ---: |
| A | 1,200 | 4,800 | 6,000 |
| B | 3,100 | 1,500 | 4,600 |
| Unassigned | 50 | 350 | 400 |
| Total | 4,350 | 6,650 | 11,000 |

**Reconcile the views.** Only 2,650 inbound plus 350 outbound bytes cross the boundary. Adding 4,000 internal bytes gives 7,000 payload bytes counted once per transfer. Adding local sends and receives instead gives 11,000 because both internal endpoints receive accounting entries. Dividing the entire sum by two would incorrectly halve external traffic as well.

## Verify and interpret

Run `python docs/reviews/zeek/directions.py` from the repository root with Python 3 and assertions enabled. Expected output includes internal 4000, outbound 350 and inbound 2650. Assertions verify each device total and address reassignment at seconds 149, 150 and 300.

The input is a reduced teaching fixture. The checker requires both byte counts to be nonnegative integers and rejects missing values instead of estimating a complete total. It ignores external-to-external traffic. It assumes one record per connection and one observation point. It cannot resolve shared addresses, overlapping collection, translations, missing packets or ownership changes within a connection.

**Dashboard proposal.** Label boundary usage, internal transfers and per-device totals separately. Preserve unknown ownership and expose its volume. Avoid training a device profile on traffic whose assignment is uncertain.
