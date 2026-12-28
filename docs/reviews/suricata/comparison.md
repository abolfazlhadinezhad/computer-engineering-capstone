# Zabbix, Zeek and Suricata | What can we establish about a device?

28 December 2026 · Suricata review, step 7 · Evidence through 7c79b59

**Brief.** A workstation receives an unexpected burst of data during an update window. Can we tell whether the download was routine? Compare evidence available on one computer before choosing any production dependency.

[Editable diagram](comparison.svg) · [Rendered image](comparison.png) · [Zabbix findings](../zabbix/summary.md) · [Zeek findings](../zeek/summary.md) · [Suricata evaluation](metrics.md)

![Three independent views of an unexpected update, with checks required before attribution](comparison.png)

**Proposal.** Start device behavior experiments with one source of connection summaries. Zeek already passed a small local check. Test whether Suricata flow records could serve the same purpose before requiring both sensors. Add interface counters when the question requires peak timing or host health. No deployment stack, research claim or mandatory integration follows from this comparison.

## 1. Evidence ledger

| Source | Evidence available | Boundary of the result |
| --- | --- | --- |
| Zabbix 8.0.1 | [Eleven local labs](../zabbix/summary.md) with one configured host. [Lab 11](../../../labs/zabbix/windows/README.md) recomputed receive rates from a counter trace. The peak fell from 4.646 to 0.472 megabits per second when bins changed from one to ten seconds. | The same 10,579,633 bytes were distributed over 180 seconds. This is a windowing effect, not packet loss or a detector accuracy result. |
| Zeek 9.0.2 | [Local experiment](../../../labs/zeek/README.md) and [archived record](../../../labs/zeek/observed.json). The originator sent 128 payload bytes and the responder sent 1,024. | A loopback exchange inside one container verifies direction and payload counts. It cannot verify physical device ownership or capture completeness on a real network. |
| Suricata 8.0.2 reference | [Five published records](events.md) share one flow. Its summary reports 3,630,504 bytes. Adding the earlier alert snapshot would count 9,660 bytes twice. | Published facts and local Python models only. The [synthetic 99% example](metrics.md) supplies no estimate of sensor performance. |

These are different inputs. Dividing one product's recorded bytes by another's would have no useful interpretation. The only common scenario here is hypothetical.

## 2. Compare the processing paths

| Dimension | Zabbix | Zeek | Suricata |
| --- | --- | --- | --- |
| Input in scope | Agent measurements from a configured host | Live packets or saved packet capture | Live packets or saved packet capture plus enabled rules |
| Architecture | Server collects items, stores history in a database and evaluates triggers. A web frontend presents the result. Proxies are optional. | Protocol analyzers generate events. Scripts interpret them, write logs and can raise notices. Workers can share processing in a cluster. | Decode packets, track flows and streams, parse protocols, select rule candidates and log results. Worker arrangement varies by run mode. |
| Natural observation | Host, item, timestamp and value | Connection plus related protocol events | Flow, transaction, alert, file or parser event |
| Identity | A configured host represents a monitored target. Verify its mapping to the asset. | Endpoint address and role at observation time. A connection identifier links related records. | Flow identifier within a source run, with transaction identifier where present. |
| Detection | Trigger expressions over measurements and history | Scripted policy and notice handling alongside protocol analysis | Rule matches and protocol anomalies. Inline blocking requires an appropriate traffic path and configuration. |
| Management | Host inventory, templates, dashboards and problem history | Network visibility and programmable analysis. The [local dashboard](../../../labs/zeek/console.md) was built for this lab. | Detection configuration and event output. The sensor alone does not provide our proposed device-management interface. |
| Extension path | Templates, triggers and an application programming interface (API) | Scripts, notice policies and structured connection logs | Rules and Extensible Event Format (EVE) logs using JavaScript Object Notation (JSON) |
| Candidate model inputs | Rate, availability, rolling peak and change | New peers, role, connection count, payload asymmetry | Matched rule families, flow direction, application events and parser issues |
| Main pitfall | A long interval can hide a burst. | A final connection total cannot locate each byte in time. | One transaction can create several rows. Alert absence has several explanations. |

Primary references by product:

- Zabbix [overview](https://www.zabbix.com/documentation/8.0/en/manual/introduction/overview), [trigger expressions](https://www.zabbix.com/documentation/8.0/en/manual/config/triggers/expression) and [API](https://www.zabbix.com/documentation/8.0/en/manual/api).
- Zeek [architecture](https://docs.zeek.org/en/stable/about.html), [connection log](https://docs.zeek.org/en/current/reference/logs/conn.html), [notice policy](https://docs.zeek.org/en/current/frameworks/notice.html) and [cluster](https://docs.zeek.org/en/current/cluster-setup.html).
- Suricata [run modes](https://docs.suricata.io/en/suricata-8.0.2/performance/runmodes.html), [rules](https://docs.suricata.io/en/suricata-8.0.2/rules/intro.html), [event output](https://docs.suricata.io/en/suricata-8.0.2/output/eve/eve-json-output.html) and [packet path](stream.md).

## 3. Investigate the update without assuming a verdict

1. **Establish ownership.** Check which device owned the observed address during the transfer. Record the observation point and clock offset. A shared gateway address could represent multiple devices. If attribution is ambiguous, keep the flow unassigned.
2. **Locate the increase.** Compare Zabbix inbound rate with the same interface's previous windows. A burst can include concurrent applications. A short gap in monitoring should remain unknown.
3. **Identify the peer.** In Zeek, a workstation initiating a download is the originator even when it receives most of the data. In this case the reply contributes to `resp_bytes`. Check [history coverage](../zeek/novelty.md) before calling a peer new.
4. **Inspect security context.** In Suricata, examine the rule revision, direction, related transaction and any packet verdict. A response-side alert does not make the workstation the sender. [An allowed rule action](alert.md) alone cannot establish packet delivery.
5. **Seek independent evidence.** Compare the observed device, time, destination and installed package with an authorized update job and endpoint record. A matching schedule alone cannot account for every connection. Until resolved, describe the observation as an unusual transfer with uncertain cause.

### Three integration errors to prevent

- **Merging by identifier alone.** Zeek's `uid` and Suricata's `flow_id` are independent. Compare protocol, both addresses and ports, direction, overlapping time and sensor placement. Keep multiple candidates unresolved. An interface time series can contextualize many flows.
- **Mixing units.** Zabbix bits per second, Zeek payload bytes and Suricata flow counters have different scopes. Converting a rate to bytes requires a matching interval and compatible accounting. Preserve the original fields. Never sum the three feeds.
- **Leaking the answer.** If the target label comes from a rule hit, feeding that same rule into the model rewards reproducing the rule. Use independent labels and report missing evidence by source.

## 4. Resource and deployment trade-offs

At review time the local Docker engine reported 12 logical processors and about 7.66 gibibytes of memory. This is shared capacity, not free memory or a per-tool requirement. No concurrent performance test was run.

| Product | Primary sizing inputs | First local measurement |
| --- | --- | --- |
| [Zabbix sizing](https://www.zabbix.com/documentation/8.0/en/manual/installation/requirements) | Items, collection frequency, database writes and retention | Fix the host and item set. Measure values per second, database growth and collection delays. |
| [Zeek workers](https://docs.zeek.org/en/current/cluster-setup.html) | Traffic, simultaneous connections, protocol parsing, scripts and log volume | Replay a fixed capture with one worker. Record elapsed time, peak memory and bytes logged. |
| [Suricata tuning](https://docs.suricata.io/en/suricata-8.0.2/performance/tuning-considerations.html) | Packet rate, stream state, active rules, inspection depth and logging | Use the same capture. Record rule loading separately from replay, peak memory and output size. |

For the two packet sensors, pin images, record capture provenance and configuration, repeat runs separately on the same host and distinguish startup from sustained cost. Compare data completeness before speed. A tiny loopback capture tests correctness only. Evaluate Zabbix against a live measurement interval because a saved capture does not recreate historical host counters. No hardware winner can be inferred.

## 5. What could justify another dependency?

| Question | Minimum candidate | Add another source only if… |
| --- | --- | --- |
| Did host health or a short peak change? | Zabbix measurements | The investigation needs to identify the peer or transaction. |
| Did this device initiate contact with an unfamiliar destination? | Zeek summaries plus verified inventory and history | Suricata contributes useful context beyond equivalent flow fields. |
| Was a known rule condition observed? | Suricata with a pinned rule set | Historical behavior changes prioritization at a measured cost. |

**Candidate study.** Compare a history-only device baseline with the same baseline plus role-matched peer context. Evaluate routine group updates, isolated incidents and shared incidents separately. A common shift can hide an incident affecting the whole group. Keep device history visible. Hold the evaluation period, labels and observation coverage constant. Compare false alerts per 100 verified benign device-hours at similar incident recall. Also report time to first alert and collection cost. Only test added rule context in a separate comparison so its contribution is identifiable.

The one-computer lab can verify counting logic. A claim about peer groups needs concurrent devices, independently established roles and trustworthy labels. A literature review is still required to establish novelty. For the three-to-five-month project and manuscript, defer mandatory three-tool deployment, inline intervention and a new monitoring engine.

## 6. Recheck the archive

From the repository root in PowerShell with Python 3.11 or newer and assertions enabled, run the following read-only checks. They use independent archives and create no traffic.

```powershell
@'
import csv, json
from pathlib import Path
with Path("labs/zabbix/windows/bins.csv").open() as source:
    rows = list(csv.DictReader(source))
for width, expected in [(1, 4646104), (10, 472422.4)]:
    rates = [float(r["bps"]) for r in rows if int(r["width_s"]) == width]
    assert max(rates) == expected
    assert round(sum(rates) * width / 8) == 10579633
record = json.loads(Path("labs/zeek/observed.json").read_text())
assert (record["orig_bytes"], record["resp_bytes"]) == (128, 1024)
print("Archive checks passed")
'@ | python -B -
if ($LASTEXITCODE) { throw "Archive check failed" }
foreach ($name in 'events','metrics') {
    python -B "docs/reviews/suricata/$name.py"
    if ($LASTEXITCODE) { throw $name }
}
```

Expect the archive confirmation, 120 successful orderings, and the two synthetic 99% results. These checks do not start sensors.

**Next step.** In an isolated offline Suricata lab, validate the [marker rule](marker.rules) and compare the fixed request with the [equal-length control](README.md). Check for the expected signature on the marker and its absence on the control after confirming successful input processing. Retain the engine version and diagnostic evidence if either expectation fails.
