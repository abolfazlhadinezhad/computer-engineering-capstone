# Lab 08 | Did problem 9 generate a notification?

26 December 2026 · Zabbix 8.0.1 · PostgreSQL 17 · Starting revision 862c6c4

**Finding.** The [Lab 07 interruption](../outage/README.md) opened and resolved a problem. The retained database and action log show no recorded notification attempt for either transition. We used the original local Docker database without changing rules, repeating the interruption or sending a test message.

![Recorded problem, recovery and alert lookup](trace.png)

[Editable diagram](trace.svg) · [Event details from Lab 07](../outage/event.png) · [Trigger actions](rules.png) · [Action log](log.png) · [Read-only queries](inspect.sql)

## 1. Follow the event IDs

Open [event 9](http://127.0.0.1:18081/tr_events.php?triggerid=22391&eventid=9) in the original lab. The two times in the event details describe changes to the state of trigger 22391. Timestamps alone cannot establish that a message was attempted.

| Record | Evidence on 25 December | Interpretation |
| --- | --- | --- |
| events | 9, value 1 at 10:32:26 UTC | Trigger entered PROBLEM |
| problem | eventid 9, r_eventid 10 | Problem 9 has a recovery |
| event_recovery | 9 linked to 10 | Independent lookup of the same pair |
| events | 10, value 0 at 10:33:26 UTC | Same trigger returned to OK |

## 2. Compare configuration with execution

In **Alerts > Actions > Trigger actions**, include both enabled and disabled rules. The only rule, ID 3, was **Report problems to Zabbix administrators**. Its two configured operations belong to a disabled action. The database status 1 matches Disabled in the UI. Here 1 means something different from the problem event value 1.

![Current rule and disabled status](rules.png)

An action defines when to respond. An operation describes what to do, such as sending a message. Counting configured operations would give two even if neither ran. To look for execution evidence, open **Reports > Action log**. Select 25 December 2026 from 14:01 to 14:05 Tehran time, covering both events. Leave recipient, action and media filters unrestricted.

![Empty action log for the incident interval](log.png)

The UI returned no rows. The SQL check also searched both IDs in both eventid and p_eventid across retained alerts without a time filter. That covers references to the original problem and avoids missing a delayed record outside the UI window. It found zero matching rows, including zero messages. A failed delivery would require evidence of an attempted send. Delivery success and delivery latency cannot be inferred here.

## 3. Reproduce the check

Start the existing [Lab 02 stack](../agent/README.md) if stopped. Run in PowerShell from the repository root.

```powershell
Get-Content labs/zabbix/actions/inspect.sql |
    docker compose -f labs/zabbix/compose.yaml exec -T db psql -X -U zabbix -v ON_ERROR_STOP=1
```

Check the first result before relying on the counts. Expect trigger 22391, both recovery links equal to 10 and values 1 then 0. If those are missing or different, stop interpreting the zero count. A fresh database can reuse IDs. The second result should show two zero counts. The third reports the current configuration and may change independently.

**Limits.** The disabled rule is consistent with the empty log. Its state on 26 December cannot prove its state at the earlier incident. Retention and external channels also limit the conclusion. Queries exclude recipients and message content.

**Capstone proposal.** Keep incident state, notification attempts and delivery outcomes separately queryable. A resolved incident with no recorded attempt should remain distinguishable from a failed delivery.
