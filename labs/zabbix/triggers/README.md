# Lab 06 | Which signal opens the agent availability problem?

25 December 2026 · Zabbix 8.0.1 · Docker Desktop · PostgreSQL 17 · Starting revision b4cdc4e

**Question.** Does the inherited availability trigger evaluate the [agent.ping item from Lab 05](../templates/README.md)? Check the dependency, then try to reproduce a real problem and recovery from stored observations. We used the previous day's local lab history without stopping a service or editing configuration.

![Two three-minute windows at the recorded transitions](windows.png)

[Editable diagram](windows.svg) · [Trigger list](list.png) · [Rule form](rule.png) · [Resolved event](event.png) · [SQL](inspect.sql) · [Archived observations](samples.csv) · [Offline check](verify.py)

## 1. Find the input before interpreting the rule

In the [running lab](../agent/README.md), open **Data collection > Hosts > Zabbix server > Triggers**. Filter the name by **Zabbix agent is not available**. The rule was enabled, its severity was Average and its current value was OK. Severity describes the assigned importance. The current value describes whether the condition holds.

![Filtered trigger on the host](list.png)

Open the rule. **Parent triggers** identifies Linux by Zabbix agent. The host trigger 22391 inherits from 22377. The expression is also used to generate the OK event when the condition clears.

![Parent, expression, severity and recovery settings](rule.png)

```text
max(/Zabbix server/zabbix[host,agent,available],{$AGENT.TIMEOUT})=0
```

| Part | Meaning in this installation |
| --- | --- |
| Zabbix server | Host whose agent interface is being monitored |
| zabbix[host,agent,available] | Internal availability item 42266, configured interval 1m |
| {$AGENT.TIMEOUT} | Template macro set to 3m, also expanded in the event details |
| max | Largest recorded availability value in the window |
| =0 | True when the maximum equals zero |

The first SQL query keeps items even when no function refers to them. Item 42237 (agent.ping) has no direct trigger function here. Item 42266 supplies the max function. The stored expression `{30619}=0` references the function ID. The function row connects that ID to the item and window parameter.

## 2. Read the values in context

| Availability samples in a nonempty window | Maximum | Condition |
| --- | ---: | --- |
| 0, 0 | 0 | True |
| 0, 0, 1 | 1 | False |
| 2, 0 | 2 | False |

Availability uses 0 for unavailable, 1 for available and 2 for unknown. A single 1 or 2 prevents a zero maximum while it remains in the window. An unknown observation is a stored value. A missing sample contributes no value. The replay makes no prediction for a completely empty window.

Keep the two numeric conventions separate. A zero **availability** sample means unavailable. A zero **trigger** value means OK. The rule can therefore move to trigger value 1 when availability remains 0.

## 3. Reconstruct the recorded incident

Open [event 2 on the original local stack](http://127.0.0.1:18081/tr_events.php?triggerid=22391&eventid=2). The UI uses Tehran time (UTC+03:30). The export uses UTC. The database links problem event 2 to recovery event 3 through event_recovery.

![Resolved event and duration in local time](event.png)

| UTC on 24 December 2026 | Evidence | Interpretation |
| --- | --- | --- |
| 13:33:26 | Availability 2 | Initial unknown state |
| 13:34:26 | Availability 0 | The window still contains 2 |
| 13:35 | No availability row | No value inserted during replay |
| 13:36:26 | Availability 0, event 2 | The initial 2 has aged out. Both retained readings are 0 |
| 14:04:41 and 14:04:57 | Two agent.ping responses of 1 | The separate ping check succeeded while the problem was still open |
| 14:05:26 | Availability 1, event 3 | The maximum becomes 1 and the problem resolves |

The UI shows 17:06:26 to 17:35:26. The problem stayed open for 29 minutes. That duration measures the interval between events. The physical start of unavailability is unknown. The first stored ping success preceded resolution by about 45 seconds. This single difference cannot establish a typical recovery delay.

The three-minute parameter is a lookback period. It does not require three records or prove three continuous minutes of failure. Here the first 0 preceded the problem by about two minutes. The prior 2 was just over 180 seconds old at evaluation. Nanoseconds are preserved in the export.

## 4. Reproduce the checks

From the repository root, use Python 3 with assertions enabled. No running stack or extra package is required for the archived case.

```powershell
python labs/zabbix/triggers/verify.py
```

The check starts in OK, evaluates the trailing 180 seconds at each stored availability observation and compares every predicted change with the archived markers. It excludes both ping rows. Expected output includes PROBLEM with [0, 0] and OK with [0, 0, 1]. Both transitions matched across 32 availability samples. This is a replay of one predicate at sample times, not a simulator of the Zabbix scheduler.

For independent verification on the original database, run the read-only queries below.

```powershell
Get-Content labs/zabbix/triggers/inspect.sql |
    docker compose -f labs/zabbix/compose.yaml exec -T db psql -X -q -U zabbix -v ON_ERROR_STOP=1
```

Check the input keys and macro first. Both event rows should show true under **agrees**. The final CSV block is the source of samples.csv, including the two event markers matched by second and nanosecond. IDs and dates are specific to this installation. A rebuilt database or expired history can leave the event query empty. Missing evidence cannot confirm a match.

## 5. Design implication

For the capstone, consider showing the exact metric, observed samples, missing intervals and decision window alongside each alert. An operator could then distinguish an unavailable service from insufficient evidence. This deterministic rule provides a candidate comparison point for availability monitoring. It provides no evidence of intrusion or learned anomalous behaviour. No fresh outage or notification delivery was tested.
