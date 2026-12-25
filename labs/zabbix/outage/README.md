# Lab 07 | How long does a controlled agent interruption take to detect?

25 December 2026 · Starting revision a3c1a19 · Windows, Docker Desktop, Zabbix 8.0.1 and PostgreSQL 17

**Experiment.** Stop only the passive agent once. Keep the server, web UI and database running. Measure the delay from container exit to the PROBLEM event and from container start to its linked OK event. Compare these with the interval shown in the UI.

![Agent lifecycle, availability and trigger events](timeline.png)

[Editable timeline](timeline.svg) · [Trigger during interruption](pending.png) · [Event details](event.png) · [Docker times](markers.csv) · [Server log excerpt](server.txt) · [Database rows](history.csv) · [Export](export.sql) · [Offline check](verify.py)

## Setup and controls

Docker Desktop was initially off. We started the existing [Lab 02 stack](../agent/README.md) and excluded startup downtime. The agent shares the server network namespace and listens on loopback. A direct ping and a new scheduled response both returned 1. Availability was 1 and the trigger was OK. Database UTC and workstation UTC agreed to within a second during the preflight check.

The [Lab 06 rule](../triggers/README.md) checks whether the maximum availability in the trailing 180 seconds equals zero. The two monitored items each have a configured interval of 60 seconds. Keep the trigger, polling intervals and template unchanged. A missing ping row contributes no observation.

This was one local, deterministic intervention. No external traffic dataset, personal device identifiers, model fitting, random seed or train/test split was involved. The data are observations from this isolated lab. Server lines are selected excerpts with container and process prefixes removed.

## Repeat safely in the isolated lab

1. Run `./labs/zabbix/verify-agent.ps1` from the repository root. Check the latest values of 42237 and 42266 are fresh ones and trigger 22391 is OK. Recheck IDs against Lab 06 on a different database. Abort if the namespace or baseline differs.
2. In labs/zabbix, run `$agent = docker compose -f compose.yaml -f agent.yaml ps -q agent`. Confirm a single lab agent. Use `docker stop -t 5 $agent` and immediately record `docker inspect --format '{{.State.FinishedAt}}' $agent` before restarting.
3. Poll for a **new** problem on trigger 22391 every four seconds. Restart at the first matching event or after 420 seconds, whichever comes first. Always run `docker start $agent` in a finally block, including on query failure. If interrupted externally, run the start command manually and verify the lab. Report a timeout as an incomplete measurement.
4. Record `docker inspect --format '{{.State.StartedAt}}' $agent`. Verify direct and scheduled ping again. Check the recovery ID in event_recovery and the new availability value. If either is missing, keep the agent running and investigate before reporting recovery.

## What the three clocks measured

All times below are UTC, rounded to milliseconds. The web UI displays Tehran time, UTC+03:30.

| UTC | Evidence | Meaning |
| --- | --- | --- |
| 10:28:57.512 | Scheduled ping 1 | Last stored response before the stop |
| 10:29:06.355 | Docker FinishedAt | Start of the measured interruption |
| 10:29:06.511 | Server log | First network error on a CPU check |
| 10:29:26.616 | Availability 1 | The recorded state still says available |
| 10:29:51.509 | Server log | Interface unavailable after retries |
| 10:30:26.688 | Availability 0 | First stored zero, 80.33 s after exit |
| 10:31:26.793 | Availability 0 | The prior 1 is still inside the window |
| 10:32:26.867 | Availability 0 and event 9 | Window [0, 0, 0] opens the problem |
| 10:32:29.710 | Docker StartedAt | Agent container starts again |
| 10:32:51.501 | Server log | Server resumes agent checks |
| 10:32:54.519 | Stored ping 1 | First successful stored ping after restart |
| 10:33:26.937 | Availability 1 and event 10 | Window [0, 0, 1] clears the problem |

The initial network error led to retries about 15 seconds apart. The first stored zero came later. The previous 1 was about 180.25 seconds old when the third zero arrived, just outside the decision window. During the interruption the UI showed a red ZBX indicator alongside a green OK trigger.

![Unavailable interface with the trigger still OK](pending.png)

After restart a direct request succeeded while [the problem was still open](open.png). No scheduled ping rows appeared during the stopped interval. The first stored ping after start arrived 24.81 seconds later. The trigger awaited the availability observation.

![Event 9 resolved in one minute, with the older Lab 06 event below](event.png)

| Metric | End minus start | Observed |
| --- | --- | ---: |
| Detection latency | PROBLEM minus FinishedAt | 200.51 s |
| Recovery detection latency | OK minus StartedAt | 57.23 s |
| Container stopped | StartedAt minus FinishedAt | 203.35 s |
| Problem open | OK minus PROBLEM | 60.07 s |

The UI counts time between trigger events. Only about 2.84 seconds of the open problem preceded restart. The other 57.23 seconds elapsed after restart. Container timestamps approximate service interruption boundaries. They do not measure exact socket readiness. The displayed precision reflects arithmetic on stored timestamps. Clock alignment was not independently calibrated at millisecond resolution.

**Limits.** Restart was deliberately tied to detecting the problem. The stopped duration therefore depends on the rule and polling loop. One run cannot estimate average latency, notification delivery time or performance on another network. A future comparison should control the outage duration independently and vary the starting offset relative to polling.

## Verify the evidence

Run from the repository root with Python 3.9 or later and assertions enabled. The offline check uses only the standard library. It verifies baseline observations, event pairing, time order, the ping gap and both decision windows. Missing evidence should fail verification.

```powershell
python labs/zabbix/outage/verify.py
```

To compare with the original database while the history is retained, run the following read-only export. It should return 11 rows plus the header. Source IDs 42237 and 42266 identify ping and availability. Source 22391 identifies trigger events. The clock field holds Unix seconds and ns holds the fractional nanoseconds. The inclusive bounds cover the first baseline availability sample through recovery.

```powershell
Get-Content labs/zabbix/outage/export.sql |
    docker compose -f labs/zabbix/compose.yaml exec -T db psql -X -q -U zabbix -v ON_ERROR_STOP=1 -v lo=1798194506 -v hi=1798194806
```

The direct response, scheduled ping, recovered trigger and all four running services were verified after the trial. For the capstone, keep the evidence time, decision time and recovery time separate in incident reports.
