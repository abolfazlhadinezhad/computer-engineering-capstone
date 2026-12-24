# Lab 02 | Trace a passive agent check

24 December 2026 · [Lab 01](../README.md) · [Compose overlay](../agent.yaml) · [Verification](../verify-agent.ps1) · [Editable timeline](trace.svg)

**Goal.** Confirm a response from the agent, an independently scheduled sample in PostgreSQL and the same value and timestamp in the UI. No new host, trigger or physical endpoint is needed.

![Response path and timeline in Tehran time](trace.png)

## 1. Observe the existing failure

The default host had an unavailable agent interface and a connection refusal at 127.0.0.1:10050. Before starting the agent, the existing agent.ping item had zero rows in history_uint. See the [earlier dashboard](../dashboard.png).

The new service shares the server network namespace so that both processes see the same loopback address. The agent listens on loopback and accepts the server there. It has a separate process and filesystem view. It has no published port, Docker socket or Windows filesystem mount. Values describe what the Linux container can see. Do not interpret them as Windows or server-process measurements.

## 2. Run the experiment

From labs/zabbix, start with a working Lab 01. Use both Compose files for subsequent operations so that the agent follows the server. If recreating the server, recreate the agent with it.

```powershell
docker compose -f compose.yaml -f agent.yaml up -d
docker compose -f compose.yaml -f agent.yaml ps
docker compose -f compose.yaml -f agent.yaml exec -T agent netstat -lnt
docker compose -f compose.yaml -f agent.yaml exec -T server zabbix_get -s 127.0.0.1 -k agent.ping
./verify.ps1
./verify-agent.ps1
```

Recorded agent image: zabbix/zabbix-agent:alpine-8.0.1, digest sha256:ecb894076a32e172a2c1ae69393482a9a1f33b7a0dada032b6197b6fd3d36da5.

The server initiates a [passive check](https://www.zabbix.com/documentation/8.0/en/manual/concepts/agent/active_passive_protocol). [agent.ping](https://www.zabbix.com/documentation/8.0/en/manual/config/items/itemtypes/zabbix_agent) checks the agent protocol. A successful response is 1. Missing samples should not be converted into zeros. The direct zabbix_get request does not insert history on behalf of the server poller.

## 3. Match the database and interface

The script checks namespace sharing and a direct response, then waits up to three minutes for an available interface and a recent scheduled value. The freshness window is 130 seconds for this one-minute item. The script resolves the item by host and key. To inspect the newest samples in the running lab:

```powershell
docker compose -f compose.yaml -f agent.yaml exec -T db psql -U zabbix -c "SELECT i.itemid, u.clock, to_timestamp(u.clock) AT TIME ZONE 'Asia/Tehran' AS local_time, u.value FROM hosts h JOIN items i USING(hostid) JOIN history_uint u USING(itemid) WHERE h.host='Zabbix server' AND i.key_='agent.ping' ORDER BY u.clock DESC LIMIT 5"
```

In Monitoring > Latest data filter Name by Zabbix agent ping. Choose the Graph link and change View as to Values. Select a time range containing the observations. The first two records for item 42237 matched the displayed times.

| Epoch seconds | UTC | Tehran | Database | Display |
| --- | --- | --- | --- | --- |
| 1798121081 | 14:04:41 | 17:34:41 | 1 | Up (1) |
| 1798121097 | 14:04:57 | 17:34:57 | 1 | Up (1) |

A third sample at 14:05:57 UTC confirmed continued polling. The short initial interval occurred during recovery. Do not infer the configured interval from that first pair alone.

![Filtered Latest data](latest.png)

![Timestamped values from the same item](history.png)

## 4. Interpret the dashboard

![Interface available before the prior alert cleared](online.png)

The agent started at 17:33:50 Tehran time. Server logs show the interface became available at 17:34:38. The first stored ping followed three seconds later. The previous unavailability problem remained visible in the dashboard capture. Its database recovery time was 17:35:26. These observations describe one run. Recovery delay is not a fixed rule.

The dashboard still showed 12 unsupported items. For example, the server logged a package inventory failure for system.sw.packages.get. Agent reachability verifies one measurement path. It does not validate every Linux template item.

## 5. Pause and resume

Use the paired files with stop and start to preserve the database. After startup allow the server time to resume polling before verification.

```powershell
docker compose -f compose.yaml -f agent.yaml stop
docker compose -f compose.yaml -f agent.yaml start
./verify-agent.ps1
```

The screenshots are actual 1500 by 940 Chrome captures. To reproduce the diagram from this directory run `python -c "import pymupdf as p; d=p.open('trace.svg'); d[0].get_pixmap().save('trace.png')"`. Figma publication awaits quota.
