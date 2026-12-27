# Zeek | Can connection summaries support device profiles?

27 December 2026 · Review 02, step 6 · Evidence through 99ea372

**Recommendation.** Keep Zeek as a candidate source for connection summaries. Verify a small offline sample before committing to an integration. Device attribution and coverage need separate evidence. The [capstone scope](../../scope.md), implementation language and research question remain open.

[Editable diagram](summary.svg) · [Rendered image](summary.png) · [Prior product review](../zabbix/summary.md)

![A single connection yields different conclusions under different coverage assumptions](summary.png)

## What the five steps established

| Evidence | Finding | Limit |
| --- | --- | --- |
| [1. Read a summary](README.md) | The invented connection carries 49,200 payload bytes across a minute boundary. | Its totals cannot locate bytes within either minute. |
| [2. Interpret fields](fields.md) | One published example has 372 payload bytes and 908 Internet Protocol (IP) bytes. Locality fields are absent. | Zero missed bytes cannot certify collection coverage. |
| [3. Attribute transfers](directions.md) | Four synthetic connections total 7,000 bytes counted once. Local endpoint totals are 11,000 and only 3,000 cross the boundary. | Assignment history and a single observation point were assumed. |
| [4. Preserve direction](features.md) | A and B appear twice each. A initiated both connections while B appeared twice as responder. | A responder role alone cannot establish that a reply arrived. |
| [5. Compare history](novelty.md) | A has two distinct initiated destinations in each window. One changed. Of four current device-target pairs, one was seen, one was new and two had insufficient history. | Under uncertain coverage, only the previously seen pair remains confirmed. |

These are linked examples using invented records and selected published facts. They do not measure sensor performance, real-world device identification or detection accuracy. No live traffic, labeled dataset or trained model was used.

## Minimum evidence by task

Candidate requirements apply per feature. Missing volume should not discard an otherwise usable pair of addresses. Field meanings follow the [Zeek connection reference](https://docs.zeek.org/en/stable/scripts/base/protocols/conn/main.zeek.html) and [published examples](https://docs.zeek.org/en/current/reference/logs/conn.html).

| Task | Connection evidence | Additional input and failure behavior |
| --- | --- | --- |
| Count initiated connections | First packet time (ts), originator and responder addresses (id.orig_h and id.resp_h) | Record source and observation point. Preserve connection identifier (uid) when present. Establish duplicate handling before merging feeds. Reject invalid times or addresses with a reason. |
| Identify a device | Endpoint address and event time | Use inventory assignments valid at that time. Keep unmatched or conflicting ownership unassigned. A connection identifier cannot track a device across sessions. |
| Separate internal and boundary traffic | Optional local_orig and local_resp or addresses | Require an explicit monitored boundary. Unknown membership differs from a known local address with unknown owner. |
| Measure volume | orig_bytes and resp_bytes for payload or orig_ip_bytes and resp_ip_bytes for IP totals | Label layer and direction. Preserve a missing side as unknown. Report incomplete totals separately. |
| Describe services and outcomes | Ports, proto, optional service, duration and conn_state | Interpret state by protocol. Never infer service or malicious intent from a port. |
| Detect a new destination | Distinct prior and current responder addresses per initiating device | Verify earlier coverage, sufficient history and matching device identity. A new address may represent an existing service. |
| Compare peers | Aligned observations for several devices | Require independently verified roles and comparable exposure. Without labels and concurrent groups, defer claims about peer detection. |

## When is history trustworthy?

For the [step 5 replay](novelty.py), history_complete was an input. An operational collector would need a way to justify it. Proposed checks include expected sensor uptime, observation scope, source heartbeats, rejected records, late arrivals and known interruptions. Store observation time separately from arrival time. A quiet device cannot establish that the sensor was running.

Zeek documents [capture loss and reporter logs](https://docs.zeek.org/en/lts/reference/logs/capture-loss-and-reporter.html). The loss estimate relies on Transmission Control Protocol (TCP) sequence evidence. It can flag a concern without proving that every device or protocol was visible. No loss threshold has been calibrated here.

When evidence is weak, preserve positive observations and withhold absence-based claims. A fresh device with no earlier outgoing history is a different case from a known device during a collection outage. Report both separately in evaluation.

## Fit with the earlier experiments

[Zabbix Lab 11](../../../labs/zabbix/windows/README.md) demonstrated peak loss under longer averaging. Zeek adds endpoint context, but a connection spanning two windows still lacks an exact within-window byte distribution. Use short counter intervals for peak timing and connection records for observed peers. Joining those sources requires a shared clock, compatible observation points and explicit units. The earlier experiments never measured the same traffic in both tools.

## One proposed adoption check

On one computer, process one authorized, locally generated offline trace with a known exchange. Record the version, configuration, expected endpoints, direction and application byte counts. Compare those expectations against the emitted record and report absent fields. Keep raw traffic and private identifiers out of the repository.

Proceed to an input adapter only if the expected pair and direction are reproducible, units are understood and missing fields survive import. If timing or ownership remains ambiguous, retain the replay path and narrow the claim. This check cannot establish general coverage or research novelty. No live deployment is proposed in this step.

## Reproduce the review

From the repository root with Python 3 and assertions enabled, run the following in PowerShell.

```powershell
foreach ($name in 'verify_fields','directions','features','novelty') {
    python -B "docs/reviews/zeek/$name.py"
    if ($LASTEXITCODE) { throw $name }
}
```

All four offline checks passed. The published figures were checked as selected constants. The other scripts share synthetic fixtures. A passing replay does not validate an installed Zeek instance.
