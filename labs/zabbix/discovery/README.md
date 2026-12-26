# Lab 09 | How did eth0 acquire a receive-rate item?

26 December 2026 · Zabbix 8.0.1 · PostgreSQL 17 · Starting revision 3e53b77

Trace one of the [32 discovered items in Lab 05](../templates/README.md) on the existing Docker lab. Discovery determines which item exists. A separate data path supplies its readings. Both paths begin with the same agent response.

![Configuration and value paths for eth0](paths.png)

[Editable diagram](paths.svg) · [Rule](rule.png) · [Prototypes](prototype.png) · [Generated item](item.png) · [Processing](steps.png) · [SQL](inspect.sql)

## 1. Identify the resource

In **Data collection > Hosts**, open **Discovery** on the Zabbix server row. Select **Network interface discovery**. This rule examines interfaces inside the network namespace shared by the server and agent. It does not enumerate other computers.

![Host discovery rules](rule.png)

Master item 71820 requests net.if.get every three minutes. The rule reads $.config and maps $.name in each entry to {#IFNAME}. A direct agent request returned lo and eth0. The include pattern accepts both. The exclusion pattern contains `^[Ll]o[0-9.]*$`, which matches lo. The host inventory contained 11 discovered interface items for eth0 and none for lo. The remaining 21 were filesystem items.

## 2. Follow the definition

Open **Item prototypes** on that rule. Find **Interface {#IFNAME}: Bits received** among the 11 prototypes.

![Network interface prototypes](prototype.png)

| Record | Evidence |
| --- | --- |
| Template prototype 66359 | Linux by Zabbix agent owns the reusable definition |
| Host prototype 66371 | Its templateid points to 66359 and its item_discovery.lldruleid points to rule 66354 |
| Generated item 72262 | Its item_discovery.parent_itemid points to 66371 |

Substituting eth0 in `net.if.get.in["{#IFNAME}"]` produces `net.if.get.in["eth0"]`. Open the host **Items** and filter by `net.if.get.in[`. The resulting row names the discovery rule and the master supplying interface values.

![Discovered dependent item](item.png)

## 3. Follow the measurement

Open **Interface eth0: Bits received > Preprocessing**. Item 72258 selects the eth0 object from $.values. Its dependent item 72262 extracts $.in.bytes, computes change per second and multiplies by eight.

![Rate processing steps](steps.png)

For an increasing counter, the calculation is `8 × (new bytes − old bytes) / elapsed seconds`. For example, a 900-byte increase over three seconds gives 2,400 bps. This example is illustrative. The two measured rows below are already rates and should never be differenced as byte counters.

| Archived UTC on 25 December | Bits per second |
| --- | ---: |
| 10:42:00 | 444,568 |
| 10:45:00 | 470,536 |

The direct request on 26 December returned a cumulative counter of 16,437,061 bytes. It cannot reconstruct the previous day's rates. The lab verifies the stored definition and readings. It did not force rediscovery or recreate an interface.

## 4. Repeat on the original stack

Use the [Lab 02 setup](../agent/README.md). From the repository root in PowerShell, run the following. Only interface names are printed from the live response.

```powershell
$stack = @('compose','-f','labs/zabbix/compose.yaml','-f','labs/zabbix/agent.yaml')
docker @stack start
$data = docker @stack exec -T server zabbix_get -s 127.0.0.1 -k net.if.get | ConvertFrom-Json
$data.config.name
Get-Content labs/zabbix/discovery/inspect.sql | docker @stack exec -T db psql -X -U zabbix -v ON_ERROR_STOP=1
```

Check for one lineage row, the name filters, the two master links and the two archived readings. IDs can change after rebuilding. If history has expired, the lineage can still be checked. If interface names differ, inspect the current filter and namespace before assuming collection failed. Stop the stack with `docker @stack stop` if it was initially stopped.

**Capstone proposal.** Preserve both the discovery source and the measurement formula for each interface metric. A dashboard could then explain why a resource appears and what units its chart uses.
