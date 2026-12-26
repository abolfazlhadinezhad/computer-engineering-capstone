# Zabbix 8.0 LTS | Product review 01

[Final synthesis and lab evidence](summary.md) · [Summary diagram](summary.png) · [Editable source](summary.svg)

24 December 2026 · [Capstone scope](../../scope.md) · [Boards and reproduction](boards.md)

**Decision this review supports.** Use Zabbix as a reference for operating a monitoring system and as a candidate for a configurable comparator. Keep the capstone independent of its infrastructure. Test whether showing the behavior of comparable devices alongside a device's own history helps an administrator decide what deserves attention.

**Evidence boundary.** This is a documentation and selected source review. No Zabbix instance was deployed, no administrator was observed and no throughput, usability or detection results were measured. The manual describes the 8.0 series. Source links target 8.0.1, tag object returned by Git as `cf7b4190e55c0f22cc528a7367be0677eaba6a3c`. Consult the [support calendar](https://www.zabbix.com/life_cycle_and_release_policy), [release archive](https://www.zabbix.com/download_sources) and [upstream source](https://github.com/zabbix/zabbix/tree/8.0.1). Zabbix publishes this release under AGPLv3. No upstream implementation is included here.

## 1. Start with one measurement

An administrator wants to understand why an office workstation sent more data than usual. Four different questions arise.

| Question | Data needed | What the answer cannot establish |
| --- | --- | --- |
| Is the source still reporting? | Last sample, collection interval and source heartbeat | Whether a silent device is disconnected |
| How much did A send? | Outgoing counter differences or windowed byte totals | Who received the bytes |
| Which destination accounts for the change? | Timestamped source and destination pairs with directed byte totals | Intent or business justification |
| Is the change expected? | History, role, peers and operational context such as a scheduled update | Whether a human has investigated it |

A host is the monitored entity. An item is one measurement stream on that host. Its key identifies the measurement. Templates reuse definitions across similar hosts. A trigger evaluates a condition. A problem event records an occurrence. An action can notify an operator under configured conditions. Acknowledgment records attention. Recovery describes a state change. These distinctions keep the evidence and the human decision separate. [Terminology](https://www.zabbix.com/documentation/8.0/en/manual/introduction/overview) · [Templates](https://www.zabbix.com/documentation/8.0/en/manual/config/templates) · [Triggers](https://www.zabbix.com/documentation/8.0/en/manual/config/triggers) · [Actions](https://www.zabbix.com/documentation/8.0/en/manual/config/notifications/action)

![Data collection, optional proxy, server, storage and operator](01-data.png)

## 2. Follow the data

| Stage | Documented mechanism | Consequence for our design |
| --- | --- | --- |
| Collect | A passive agent answers requests. An active agent obtains a check list and submits values. SNMP reads exposed device objects. [Agent protocols](https://www.zabbix.com/documentation/8.0/en/manual/concepts/agent/active_passive_protocol) · [SNMP](https://www.zabbix.com/documentation/8.0/en/manual/config/items/itemtypes/snmp) | Record what the source can observe. Do not infer visibility into unrelated hosts. |
| Accept external measurements | A trapper item can receive values via sender or the server API. [Trapper](https://www.zabbix.com/documentation/8.0/en/manual/config/items/itemtypes/trapper) · [JSON-RPC API](https://www.zabbix.com/documentation/8.0/en/manual/api) | A replay adapter could send derived counters. Keep original flow evidence for destination analysis. |
| Buffer | A proxy collects on behalf of the server and can buffer observations. Trigger evaluation, event processing and notifications remain central. [Proxy responsibilities](https://www.zabbix.com/documentation/8.0/en/manual/concepts/proxy/distributed_monitoring) | Store event time separately from arrival time. A delayed batch can look like a spike if grouped by arrival. A proxy is unnecessary for the proposed local demonstration. |
| Transform | Item preprocessing can transform values before storage. [Preprocessing](https://www.zabbix.com/documentation/8.0/en/manual/config/items/preprocessing) | Define units and counter-reset handling before comparing devices. Preserve rejected-record counts. |
| Store | History retains individual samples. Numeric trends summarize an hour with count, minimum, average and maximum. [Retention](https://www.zabbix.com/documentation/8.0/en/manual/config/items/history_and_trends) | Retain five-minute observations for the proposed experiment. Hourly summaries cannot reconstruct their order. |
| Evaluate | The server processes measurements and conditions. Dependency rules can avoid redundant downstream problems when a prerequisite fails. [Server](https://www.zabbix.com/documentation/8.0/en/manual/concepts/server) · [Dependencies](https://www.zabbix.com/documentation/8.0/en/manual/config/triggers/best_practices/dependencies) | Mark feed failure explicitly. A dozen silent hosts can have one collection failure. |
| Present | The frontend provides views and an HTTP API. Permissions involve user roles and access to groups. [Permissions](https://www.zabbix.com/documentation/8.0/en/manual/config/users_and_usergroups/permissions) · [API](https://www.zabbix.com/documentation/8.0/en/manual/api) | Test access to records and exports directly, including signed-out requests. |

### Counter example

Suppose a cumulative outbound counter rises from 120,000,000 to 180,000,000 bytes in 300 seconds. The delta is 60 MB using decimal units. The mean rate is 200,000 bytes/s or 1.6 Mbit/s. A stream already expressed in bytes/s must not be differenced again. A negative delta after restart needs reset handling. If two observations span a gap, their mean cannot locate the burst inside the gap.

### Three source checks

| Source in the 8.0.1 tag | What to inspect | Limit |
| --- | --- | --- |
| [Linux template, lines 180–187](https://github.com/zabbix/zabbix/blob/8.0.1/templates/os/linux/template_os_linux.yaml#L180-L187) | The interrupt counter uses CHANGE_PER_SECOND preprocessing. | Illustrates counter conversion. This particular item measures CPU interrupts. |
| [CHistory.php, lines 530–538](https://github.com/zabbix/zabbix/blob/8.0.1/ui/include/classes/api/services/CHistory.php#L530-L538) | The API service forwards history with authentication context and handles server errors. | Forwarding alone does not verify acceptance of every submitted row. |
| [CEvent.php, lines 1003–1019](https://github.com/zabbix/zabbix/blob/8.0.1/ui/include/classes/api/services/CEvent.php#L1003-L1019) | The update handler validates the request and separates closure, suppression and rank changes. | A single read/unread flag cannot represent these actions. |

## 3. Discovering assets and organizing work

**Network discovery** can check configured address ranges and services. Its result does not establish a physical topology. **Low-level discovery** finds entities such as interfaces inside a monitored host and applies prototypes. **Inventory** tracks host attributes through manual or automatic population. **Maps** provide a visual representation. An observed communication edge in our product should say who exchanged data in a period, without implying a physical cable. [Network discovery](https://www.zabbix.com/documentation/8.0/en/manual/discovery/network_discovery) · [Low-level discovery](https://www.zabbix.com/documentation/8.0/en/manual/discovery/low_level_discovery) · [Inventory](https://www.zabbix.com/documentation/8.0/en/manual/config/hosts/inventory) · [Maps](https://www.zabbix.com/documentation/8.0/en/manual/config/visualization/maps)

A role such as workstation or backup server is a comparison decision. An IP address can change. A stable device identifier and the role valid at observation time are prerequisites for historical comparisons. Keep a role change from silently rewriting past groups.

![Proposed operator walkthrough](02-review.png)

## 4. Operator experience

This walkthrough follows documented controls. It is a design analysis, not a usability test.

1. Begin with [Top hosts](https://www.zabbix.com/documentation/8.0/en/manual/web_interface/frontend_sections/dashboards/widgets/top_hosts). Rank hosts by a selected metric. A list of communicating destinations would require destination-level data.
2. Open [Latest data](https://www.zabbix.com/documentation/8.0/en/manual/web_interface/frontend_sections/monitoring/latest_data) for the item and inspect its recent value and history. Check sample time before interpreting the graph.
3. Filter [Problems](https://www.zabbix.com/documentation/8.0/en/manual/web_interface/frontend_sections/monitoring/problems) by time and host. Check acknowledgment state and related problems. CSV export makes the filtered list portable.
4. [Acknowledge or comment](https://www.zabbix.com/documentation/8.0/en/manual/events/acknowledgment) to record investigation. Suppression can affect notifications. Acknowledgment itself leaves the measured condition unchanged.
5. Check recovery. [Manual closing](https://www.zabbix.com/documentation/8.0/en/manual/events/manual_close) requires the appropriate trigger configuration and rights. A persistent condition can produce another problem.

**Design proposal.** Keep the selected device and time window when moving from overview to evidence. Place expected range, observed value, group size, missing observations and the most recent review together. Preserve three independent fields: data freshness, signal state and human verdict. For example, an event may recover while the verdict remains unresolved. Test the design by asking an operator to find the affected device, explain the alert and export the review without reselecting a time range.

## 5. What can Zabbix already do with behavior?

| Method | Question answered | Important constraint |
| --- | --- | --- |
| Recent history, such as avg or percentile | What happened in the selected window? | A recent average alone contains no role or seasonal context. [History functions](https://www.zabbix.com/documentation/8.0/en/manual/config/triggers/expression/history) |
| baselinewma | What value is typical for comparable periods across earlier seasons? | Choose a meaningful season and retain sufficient hourly trends. |
| baselinedev | How far is a period from corresponding historical periods in population standard deviations? | This score does not supply an incident label. |
| trendstl | What fraction of the detection period is anomalous after seasonal and trend decomposition? | Hourly trend resolution, evaluation length and season affect interpretation. [Trend functions](https://www.zabbix.com/documentation/8.0/en/manual/config/triggers/expression/trends) |
| Calculated items and foreach | How do selected items across hosts compare or aggregate? | Group or tag selection, item coverage and sampling windows determine which peers contribute. [Calculation](https://www.zabbix.com/documentation/8.0/en/manual/config/items/itemtypes/calculated) · [Aggregation](https://www.zabbix.com/documentation/8.0/en/manual/config/triggers/expression/aggregate) |

A possible calculated item for a **hypothetical** key with one MB total per five-minute window is shown below. This adaptation of the documented expression pattern has not been run.

```text
avg(avg_foreach(/*/office.out.mb?[group="Office"],5m))
```

The inner calculation averages each selected stream over five minutes. The outer calculation gives each returned stream one vote. If the target belongs to Office, its value may influence the reference. If samples are irregular, a mean of samples need not equal total volume. This expression does not automatically implement a target-excluded median, simultaneous windows or a minimum peer count. Zabbix's building blocks make a configured comparison plausible. Claiming that group comparison is absent would be unjustified.

![Fictional data for two groups of four devices](03-peers.png)

## 6. A falsifiable comparison

A usually sends 10 MB per window. Today it sends 80 MB. Its own change is +70 MB in both examples. When the other workstations send 78, 82 and 80 MB, their median is 80. When they send 9, 10 and 11 MB, their median is 10. The residual changes from 0 to +70 MB. These numbers illustrate a feature, not an alert threshold. An incident affecting every workstation could also have residual zero.

**Proposed question.** At comparable incident recall, does adding contemporaneous, role-matched behavior reduce false alerts during routine group activity? Test whether any benefit disappears for group incidents or small peer groups. This review establishes neither novelty nor superiority.

![Three comparators and a chronological split](04-test.png)

### Single-computer evaluation proposal

1. Confirm stable IDs, role provenance, direction, timestamp convention, exposure time and incident intervals. Without role labels use a documented controlled cohort for feasibility only. Revisit the question if independent evaluation is impossible.
2. Replay the same ordered device windows to a fixed role limit, a history-only rule and the same history rule with peer context. Use past observations only for each baseline. Exclude the target from its peers. Log peer count and fall back to history alone when peers are insufficient.
3. Include a routine update, an isolated labeled incident, a simultaneous group incident, a new device and a feed outage. A missing feed produces a data-quality state. Never substitute zero traffic for missing observations.
4. Split by time and keep entire incidents together. Fit on early data. Choose thresholds on validation data at a shared recall target. Lock settings before evaluating later periods. Report actual test recall even if the target is missed.
5. Use identical grouping and matching rules. Count one detected incident when a matching alert overlaps its labeled interval. Count each incident once. For example, 9 matched incidents out of 10 gives 90% recall. Three false alerts in 150 verified benign device-hours give 2 per 100. Report uncertain periods and unmatched alerts separately.
6. Report recall separately for isolated and shared incidents, delay to first alert, coverage and machine cost. Fewer false alerts at the expense of missing group incidents challenges the hypothesis. Keep the negative result.

**Fair comparison.** A custom implementation of a rule is a method baseline. A product comparison requires running Zabbix with the same authorized inputs, documented item definitions, equal time resolution and reproducible configuration. Do not compare hourly trend functions directly against a five-minute detector without disclosing the resolution change.

## 7. Fit against the capstone

| Scope | Zabbix evidence | Proposed decision |
| --- | --- | --- |
| Live and replay input | Native metrics and pushed data | Define one summary schema. Verify timestamp preservation and rejection reporting before adding sources. |
| Inventory | Host metadata, templates and groups | Keep stable identity, role and last observation. Leave scanning out. |
| Overview | Ranked hosts, maps and item history | Preserve a single time filter and distinguish device from destination rankings. |
| Behavior | Seasonal baselines, decomposition and aggregate expressions | Separate historical change from peer evidence and show uncertainty. |
| Review | Problem updates, recovery, filtering and CSV | Retain evidence and an explicit human outcome after recovery. |
| Deployment | Central server, database, frontend and optional collectors | Start with one deployable application and authenticated access. Defer distributed collection. |
| Research | Configurable time series and groups | First test data suitability. Treat Zabbix as prior product capability, not a scientific literature review. |

**Open limitations.** No hands-on claims about latency, resource requirements, usability or accuracy. No claim that every Zabbix integration was examined. A successful synthetic replay demonstrates workflow mechanics only. The next evidence needed is a dataset audit of role identity and concurrent observations.
