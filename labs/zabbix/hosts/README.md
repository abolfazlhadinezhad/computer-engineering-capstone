# Lab 03 | Host identity and group membership

24 December 2026 · Zabbix 8.0.1 · [Previous experiment](../agent/README.md) · [Editable diagram](membership.svg) · [Verification script](../verify-hosts.ps1)

**Question.** Does the Linux monitoring template imply that the default host belongs to the Linux servers group? In this installation the host has the template while the group is empty. We inspected existing configuration without changing memberships, templates or monitoring settings.

![Default host, group and templates](membership.png)

## 1. Identify the monitored entity

Open [Data collection > Hosts](http://127.0.0.1:18081/zabbix.php?action=host.list) in the running lab. Four Docker services support a single configured host. The host is the entity tracked by Zabbix. The agent interface identifies where the server asks for measurements. Loopback works here because the server and agent share a network namespace.

![Host overview](hosts.png)

Select Zabbix server. Compare the host name, group, interface and linked templates. Close with Cancel.

![Host configuration](details.png)

## 2. Check the reverse relationship

Open [Data collection > Host groups](http://127.0.0.1:18081/zabbix.php?action=hostgroup.list). The group list contains seven entries. Zabbix servers contains one host. Applications, Databases, Discovered hosts, Hypervisors, Linux servers and Virtual machines have no ordinary enabled or disabled hosts in this snapshot.

![Group membership list](groups.png)

## 3. Compare API and database

From the repository root with Docker Desktop, PowerShell 7 and the local lab running:

```powershell
./labs/zabbix/verify-hosts.ps1
```

The script uses the local Admin credential from the ignored .env file or a masked prompt. It opens a temporary API session, requests [host.get](https://www.zabbix.com/documentation/8.0/en/manual/api/reference/host/get) with selectHostGroups and selectParentTemplates, and signs out in a finally block. The independent SQL query joins hosts to hosts_groups by hostid and then hstgrp by groupid. A missing default membership or unequal sets fail the check. The template list is reported for comparison with the UI.

| Field | Observation | Where checked |
| --- | --- | --- |
| Host | Zabbix server, ID 10084 | UI name, API and SQL |
| Group | Zabbix servers, ID 4 | UI name, API and SQL |
| Interface | Agent on 127.0.0.1 port 10050 | Host dialog |
| Templates | Linux by Zabbix agent and Zabbix server health | UI and API |

IDs belong to this database. The script looks up the technical host name so it can compare installations with different numeric IDs. If the host is renamed, update both lookups. The script assumes the Lab 01 schema and unrestricted local administrator visibility.

## 4. Implication for the capstone

A template defines monitoring configuration. A host group organizes entities. Neither alone establishes that devices should behave alike. For the proposed peer experiment, record an explicit device role and the number of eligible peers. With one observed host there are zero other devices to compare. Show insufficient peer data and retain the individual history. This experiment provides no evidence about detection accuracy.

Screenshots are 1500 by 940 Chrome captures. To reproduce the visual from this directory run `python -c "import pymupdf as p; d=p.open('membership.svg'); d[0].get_pixmap().save('membership.png')"`. Publication in the private design file is pending a working connection.
