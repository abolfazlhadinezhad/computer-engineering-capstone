# Lab 05 | Who defines agent.ping and who owns its history?

25 December 2026 · Zabbix 8.0.1 · Docker Desktop · PostgreSQL 17 · Starting revision 7105eb7

[Lab 04](../items/README.md) followed one response into history. Here we start with that same observation and work backwards. Can we identify its source template, tell which settings the host form permits us to edit and explain the host item count without changing monitoring?

![Template definition, host item, observation and item counts](inheritance.png)

[Editable diagram](inheritance.svg) · [Read-only SQL](inspect.sql) · [Host inventory](count.png) · [Template form](template.png) · [Host form](host.png)

## 1. Find the two possible sources

Use the [local stack](../README.md) with the [agent overlay](../agent/README.md). Sign in locally with the lab administrator account. Open [Data collection > Hosts](http://127.0.0.1:18081/zabbix.php?action=host.list). Read across the Zabbix server row. It has one agent interface, two linked templates, 158 items and six discovery rules.

![The host inventory showing both linked templates](count.png)

A template groups reusable monitoring definitions. A host represents the target being monitored. Linking tells us which collections apply to this host. It still leaves two possible sources for any particular check. To distinguish them, open **Items** in this row, filter by the key `agent.ping` and open **Zabbix agent ping**. The **Parent items** line identifies **Linux by Zabbix agent**.

## 2. Compare the same check in both contexts

Open **Data collection > Templates**, find **Linux by Zabbix agent**, open its **Items** and filter by the same key. The template describes what to ask for and how often. The host supplies the endpoint. Here the address works because the server and agent share a network namespace.

![Template item with editable name and key](template.png)

![Inherited host item with a parent link and an agent interface](host.png)

| Field | Template form | Host form |
| --- | --- | --- |
| Name and key | Editable | Read-only |
| Type and units | Editable | Read-only |
| Host interface | Absent | 127.0.0.1:10050 |
| Update interval | 1m, editable | 1m, editable |
| History and trends | 31d and 365d, editable | 31d and 365d, editable |
| Description and Enabled | Editable | Editable |

The comparison uses the controls' read-only and disabled states in this administrator session. To repeat the reversible test, change **Update interval** on the host to `2m`, choose **Cancel**, reload the list and reopen the item. We observed `1m` again. The database also showed `1m` on both rows. No Update, unlink or history clearing action was performed. This tests form behaviour only. Persistence of a saved override and its fate after a template change remain untested.

## 3. Prove the relationship independently

From the repository root in PowerShell, run the following against the existing lab database.

```powershell
Get-Content labs/zabbix/templates/inspect.sql |
    docker compose -f labs/zabbix/compose.yaml exec -T db psql -X -U zabbix -v ON_ERROR_STOP=1
```

The three queries share a read-only snapshot. They resolve names and keys so that IDs can change after a fresh install. Two columns named `templateid` refer to different kinds of records.

| Evidence | Observed value | Interpretation |
| --- | --- | --- |
| hosts_templates.templateid for host 10084 | 10001 and 10047 | Linux and server health template identities |
| items.templateid for item 42237 | 42197 | The parent **item** of the host check |
| items.hostid for item 42197 | 10001 | The Linux template owns the definition |
| Parent of 42197 | NULL | This chain ends here |
| history_uint for 42237 | 1 at 08:05:57 UTC on 25 December | Latest host response at query time |
| history_uint for 42197 | No rows | No samples under the template item in this snapshot |

The shared value map displays 1 as Up. A matching key or matching interval alone would be weak evidence of inheritance. The parent reference and the verified link to its owner establish the relationship. Searching history with the parent ID would incorrectly suggest that the agent had supplied no data.

## 4. Reconcile the 158 items

A discovery rule finds instances of a resource. An item prototype describes a check to create for each matching instance. For example, a filesystem size prototype could produce separate checks for two mount points. This example illustrates the mechanism. The counts below come from the database.

| Source | Ordinary | Discovered | Items in UI | Rules | Prototypes |
| --- | ---: | ---: | ---: | ---: | ---: |
| Linux by Zabbix agent | 46 | 32 | 78 | 3 | 30 |
| Zabbix server health | 80 | 0 | 80 | 3 | 24 |
| Total | 126 | 32 | 158 | 6 | 54 |

For ordinary items the query follows the parent item directly. For discovered items it first follows `item_discovery.parent_itemid` to the host prototype and then follows that prototype to its template. All 32 resolved to Linux. Counting every row would give 218 because the table also includes the six rules and 54 prototypes. The 158 figure describes configured items. It does not measure successful checks per minute.

**Checks on replay.** Compare the current UI with the query totals. Both joined and distinct row counts were 218 here. If they differ, inspect duplicate joins before trusting the totals. If an origin is unresolved, check for local definitions or missing links. If the timestamp is empty, check [agent collection](../agent/README.md) separately. Discovery can change the totals and new measurements move the timestamp.

## 5. Implication for the capstone

A possible design is to keep a reusable metric definition, a per-device configuration and a timestamped observation separately identifiable. Two devices could share a check while retaining independent histories for learning normal behaviour. The operator could then trace an unexpected reading to its device and inspect the source of the collection settings. This is a design candidate pending comparison with other systems.
