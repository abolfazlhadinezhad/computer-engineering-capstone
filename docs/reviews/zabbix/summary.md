# Zabbix | What the eleven labs establish

26 December 2026 · Evidence through revision 8725a55 · Product comparison for Intelligent Network Behavior Monitoring & Anomaly Detection

**Recommendation.** Keep Zabbix as a reference for operating a monitoring service and a possible comparator for defined rules. Close the hands-on review here. The next comparison should address a question the interface counter left unanswered. Which source communicated with which destination, when, and in what volume?

[Original product and source review](README.md) · [Four concept diagrams](boards.md) · [Editable summary](summary.svg) · [Rendered summary](summary.png) · [Proposed scope](../../scope.md) · [Research question](../../problem.md)

![Coverage, incident timing and peak visibility](summary.png)

## 1. What an administrator can decide

Suppose a workstation appears to have received far more data than usual. Before assigning a security label, an administrator needs answers at several levels.

| Question | Strongest evidence in this review | Remaining uncertainty |
| --- | --- | --- |
| Is the source reporting? | A passive response, scheduled history, age and gap information | Device state during missing periods |
| Which resource changed? | Discovery chain from Linux template to eth0 receive rate | Identity of remote endpoints and applications |
| How unusual is the rate? | Same trace at six resolutions | Typical range for that device, role and time of day |
| Did the monitoring rule fire? | An availability expression replayed against recorded events | How a traffic detector would perform |
| Did anyone act? | Problem, recovery and action-log lookups | Delivery outside the retained records and human judgment |

A practical dashboard could show a device, observation time, sampling coverage and units beside each graph. Opening a warning could reveal the contributing values, rule, decision time, recovery and any recorded operator outcome. These are design proposals. No application stack or schema has been selected.

## 2. Evidence and scope

The [initial review](README.md) on 24 December examined documentation and selected source files. Its statement about no deployment applies to that phase. Subsequent labs used Zabbix 8.0.1 and PostgreSQL 17 on Docker Desktop for Windows. The frontend, server, database and passive Linux agent supported one configured host. The server and agent shared a network namespace. The agent's filesystem and process view remained separate.

The eleven labs form a connected investigation. Several reuse the same observations. Lab 06 revisits the early availability incident, Lab 08 follows Lab 07, and Lab 11 reuses Lab 10. Counting them as eleven independent trials would overstate the evidence. No organization, production workload, labeled attack corpus or administrator study was involved.

### Collection, inventory and reusable configuration

| Record | Evidence | Consequence |
| --- | --- | --- |
| [01 · Deployment](../../../labs/zabbix/README.md) | The initial internal network did not publish the web port. A frontend bridge made the UI reachable on 127.0.0.1:18081. Agent requests still failed. | Test frontend access and collection separately. A local binding says little about production access control. |
| [02 · Passive agent](../../../labs/zabbix/agent/README.md) | Direct ping, a scheduled sample and UI history agreed. Twelve items were still unsupported in that snapshot. | Expose collection failures per metric. A manual probe does not populate scheduled history. |
| [03 · Host identity](../../../labs/zabbix/hosts/README.md) | The Linux template applied while the Linux servers group was empty. Group membership was checked through API and SQL. | Record the source of a device's role before using it for peer selection. |
| [04 · Item history](../../../labs/zabbix/items/README.md) | Eleven successful samples span ten one-minute intervals. The preceding sample was 17 h 03 min earlier. | Show age, expected cadence and gaps. No conclusion about uptime inside that gap is justified. |
| [05 · Inheritance](../../../labs/zabbix/templates/README.md) | Template item 42197 supplied host item 42237. History belonged to the host. The 158 UI items comprised 126 ordinary and 32 discovered items. Six rules and 54 prototypes brought the table total to 218. | Keep definition, instance and observation distinguishable. Cancelling an edit established no behavior for saved overrides. |

![How inherited and discovered items account for the inventory](../../../labs/zabbix/templates/inheritance.png)

A useful troubleshooting order is to verify the correct host and interface, inspect the item key and source template, then check support status and the latest timestamp. Only then interpret the displayed value. This order explains how a functioning dashboard, a reachable agent and incomplete measurements can coexist.

### From availability to a human response

The passive-agent rule reads `zabbix[host,agent,available]`. The separate `agent.ping` item had no direct trigger function here. The availability codes were 0 unavailable, 1 available and 2 unknown. The trigger uses 1 for a problem and 0 for OK. Reusing these numbers without their field names would reverse the meaning of a zero.

| Record | Observation | Interpretation |
| --- | --- | --- |
| [06 · Historical replay](../../../labs/zabbix/triggers/README.md) | The maximum over three minutes equaled zero for [0, 0]. A later [0, 0, 1] cleared the problem. Events 2 and 3 were 29 minutes apart. | A time window can contain fewer than three samples. Unknown is an explicit value. An empty window was untested. |
| [07 · Controlled interruption](../../../labs/zabbix/outage/README.md) | The first network error appeared 0.156 s after exit. The interface was declared unavailable at 45.154 s. The first stored zero arrived at 80.333 s. Event 9 followed at 200.512 s after exit. | Retry timing, observation cadence and the rule window all affected the result. |
| [08 · Action history](../../../labs/zabbix/actions/README.md) | Event 10 resolved event 9. Both alert ID fields and the UI log returned no matching attempts. The only trigger action was disabled at review time. | Recovery, notification attempts, delivery and operator review need separate evidence. Historical action configuration remains uncertain. |

![Container state, recorded samples and the open problem](../../../labs/zabbix/outage/timeline.png)

**Why one minute appeared in the UI.** The container stayed stopped for 203.354 seconds. The problem opened 200.512 seconds after exit. Restart followed about 2.84 seconds later. The first stored successful ping came 24.809 seconds after restart and the problem cleared after 57.228 seconds. The event pair therefore spans about 60.07 seconds. The UI accurately describes its own interval.

Restart was intentionally tied to observing the problem. The intervention duration depends on that decision. Container timestamps approximate service boundaries. The event interval is unsuitable as an independent estimate of downtime, a service guarantee or an average detection latency.

### From an interface name to a behavioral feature

| Record | Observation | Interpretation |
| --- | --- | --- |
| [09 · Discovery](../../../labs/zabbix/discovery/README.md) | The agent returned lo and eth0. The filter excluded lo. Rule 66354 and prototype 66371 created receive item 72262. Eleven interface and 21 filesystem items accounted for all 32 discovered items. | Resource discovery within a known host does not establish visibility into other devices. |
| [10 · Rate validation](../../../labs/zabbix/rate/README.md) | Timed Linux reads gave 470,186.217 bps versus 470,240 bps stored. The 0.01144% difference was consistent with endpoint timing. | Both paths share the Linux counter. One interval supports the calculation only. Upstream history was disabled, and capture ended with a pipe error after the required interval. |
| [11 · Aggregation](../../../labs/zabbix/windows/README.md) | All six partitions preserved 10,579,633 bytes. The one-second peak was 4.646 Mbps and the ten-second peak 0.472 Mbps. | Changing the average changed peak visibility by 89.83%. The source and intent of the activity remain unknown. |

![Six views of the same three minutes](../../../labs/zabbix/windows/windows.png)

The transformations matter. The master item retrieved interface data. Discovery read configuration while the dependent value path extracted the cumulative inbound byte count. The change per second multiplied by eight yielded bps. A second difference of the stored rate would measure a different quantity.

Lab 10 used read midpoints 180.007539 seconds apart. Lab 11 interpolated exact second boundaries and divided the same byte difference by 180 seconds, giving 470,205.911 bps. Zabbix recorded 179.983918 seconds between the two scheduled timestamps. These are three closely related estimates with different time boundaries.

The 1 Mbps illustration was selected after inspecting the trace. Twenty-one one-second bins crossed it and contained 98.11% of the bytes. No longer bin crossed it. These are bins, not verified incidents. Periodic workload, poll alignment and collection overhead remain possible explanations. No causal attribution follows from the trace.

## 3. Product strengths and trade-offs

| Area | Strength | Cost or limitation | Candidate response |
| --- | --- | --- | --- |
| Configuration | Templates and prototypes reuse definitions | Similar names can conceal different IDs, owners and inputs | Show the effective metric definition and its source |
| Collection | One master response can supply several dependent metrics | Discarded raw inputs hinder retrospective checks | Keep enough bounded evidence to reconstruct decisions |
| Inventory | Host groups and templates serve different purposes | Membership alone may be an unreliable role label | Let an administrator confirm roles and record changes |
| Detection | A deterministic rule can be replayed and explained | Retries and averaging can obscure short changes | Display the exact input window, sample count and decision time |
| Investigation | Event IDs join incident history across views | A recovered state alone cannot establish review or delivery | Preserve technical recovery and a separate human outcome |
| Operations | Components can be checked independently | Loopback and container boundaries complicate interpretation | Verify visibility, freshness and unsupported checks during setup |
| Security | The local deployment limited web exposure | Permissions, remote access and production hardening were not validated | Test authenticated access to records and exports before deployment |

**Documented but untested here.** The initial review covers active agents, SNMP, proxy buffering, pushed measurements, hourly trends, dependencies, permissions, seasonal baselines, decomposition and group aggregation. See the [original capability analysis and source links](README.md). These capabilities matter when positioning a research contribution. The single availability rule cannot represent every Zabbix detection method. We have no measurements of enterprise scalability, deployment cost, usability or attack detection accuracy.

## 4. Implications for the proposed capstone

The [scope proposal](../../scope.md) focuses on one administrator managing a small or medium network. The following priorities remain subject to review.

| Priority | Candidate capability | Observable acceptance check |
| --- | --- | --- |
| Start with data | Replay timestamped connection summaries with stable device IDs, direction, endpoints and byte units | Known totals reconcile. Bad rows are counted. A missing interval stays unknown. |
| Make identity explicit | Device inventory with role provenance and observation times | Changing a display label retains history. A new device shows insufficient history. |
| Support investigation | Network overview, top destinations and device timeline under one time filter | A change can be traced to contributing records and their time windows. |
| Explain decisions | Observed value, expected range, source, confidence limits where justified and evidence coverage | An operator can reproduce a rule decision from stored inputs. |
| Preserve review | Technical recovery, operator outcome, notes and filtered export | Recovery does not erase pending review. Export respects the same access restrictions as the UI. |
| Keep deployment feasible | Authenticated web application with a local replay demonstration | A fresh setup reproduces one complete case. Signed-out requests cannot read protected records. |

For a three-to-five-month project including the manuscript, defer distributed proxies, a general expression language, broad device integration and automated remediation unless a demonstrated need changes priorities. No new framework, detection model or deployment dependency is approved by this review.

## 5. Research position

**Primary candidate.** Does role-matched peer context reduce false alerts during routine group activity at comparable incident recall? A synchronized update can raise every workstation's traffic. Subtracting the peer median may suppress routine alerts, but a group-wide incident can disappear for the same reason. Keep the historical deviation visible even when the peer residual is small.

**Secondary candidate.** Does retaining a short-window peak beside a longer average increase detection of brief labeled events at an acceptable false-alert and resource cost? Lab 11 motivates the comparison. It does not show detection improvement. Do not combine both questions in the first experiment because the source of any improvement would become ambiguous.

1. Audit available data for authorized use, stable identities, role provenance, direction, overlapping observations and independent incident labels. An interface counter alone cannot supply destinations or peer labels.
2. Compare a fixed threshold, a history-only rule and the same rule with contemporaneous peer context. Exclude the target from its peers. Document fallback when peer count or history is insufficient.
3. Hold time resolution, eligibility, alert grouping and incident matching constant. Split chronologically with complete incidents together. Fit on early data, tune on validation and report later test results without changing thresholds.
4. Report incident recall separately for isolated and shared incidents, false alerts per 100 verified benign device-hours, time to first alert, data coverage, CPU, memory and storage. Keep missing or ambiguous periods separate.
5. Reject the proposed benefit if fewer false alerts come at the cost of materially worse group-incident recall. If role data are unavailable, limit simulation claims and revisit the question before choosing a model.

An independently implemented threshold is a method baseline. A claim of superiority over Zabbix would require running a documented Zabbix configuration on equivalent inputs and time windows. Scientific novelty requires a separate literature review.

## 6. Handoff

Close this product review with the existing evidence. Defer shifted-window analysis to the research phase. For the next product, examine one authorized connection summary and ask whether it preserves source, destination, direction, time and volume. A suggested candidate is Zeek. Compare only the additional evidence it can provide before considering another hands-on lab.

**Archive checks.** From the repository root, run the following offline. The window analysis and image rendering commands overwrite their generated outputs. Use a temporary copy for a read-only review. Historical SQL in the lab folders depends on the original database and retention. The summary graphic can be rendered with PyMuPDF.

```powershell
python labs/zabbix/triggers/verify.py
python labs/zabbix/outage/verify.py
python labs/zabbix/rate/compare.py
python labs/zabbix/windows/analyze.py
python -c "import pymupdf as p; d=p.open('docs/reviews/zabbix/summary.svg'); d[0].get_pixmap().save('docs/reviews/zabbix/summary.png')"
```
