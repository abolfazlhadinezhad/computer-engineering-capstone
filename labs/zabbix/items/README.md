# Lab 04 | What does Up (1) actually tell us?

25 December 2026 · Zabbix 8.0.1 · Docker Desktop · PostgreSQL 17 · Starting revision afdcaf8

**Question.** How does the server turn an agent response into a timestamped observation, and what can an operator infer when the history has gaps?

The UI reported Up (1) for all 11 samples in the selected window. The previous stored observation was 17 hours and 3 minutes before the first of those samples. Both endpoints recorded 1. Availability during the gap remains unknown.

![Response, storage, display and coverage](evidence.png)

[Editable diagram](evidence.svg) · [Raw observations](samples.csv) · [Original four-point illustration](ping.svg) · [Lab setup](../agent/README.md)

## 1. Find the item on the host

Under Data collection > Hosts, choose Items for Zabbix server. Filter Key by agent.ping. The prefix Linux by Zabbix agent identifies the parent template. Select the item name to inspect its fields and use Cancel to exit.

![Filtered item list](list.png)

An item defines a measurement stream on one host. The host identifies the monitored entity. The key selects the measurement. The numeric item ID links configuration to time-stamped rows. Looking up the host and key together avoids assuming that an ID stays the same across installations.

![Actual item configuration in the local lab](definition.png)

| Field | Observed value | How to read it |
| --- | --- | --- |
| Name and key | Zabbix agent ping / agent.ping | The name is for operators. The server requests the key. |
| Host item and parent item | 42237 and 42197 | The host has its own history. The linked parent supplies the template definition. |
| Type and interface | Zabbix agent, 127.0.0.1 port 10050 | The server requests a response over the shared loopback established in Lab 02. |
| Type of information | Numeric (unsigned) | The database stores this observation in history_uint. |
| Update interval | 1m | The saved delay is one minute. The empty custom interval row shows example text. |
| Global timeout | 3s | A request has a response deadline. Polling cadence determines when checks are scheduled. |
| History and trends | 31d and 365d | Separate retention settings govern individual observations and hourly summaries. |
| Value mapping | Zabbix agent ping status | The display adds the word Up to the recorded value 1. |

## 2. Trace one response

1. The server requests agent.ping. A responding Zabbix agent returns the constant 1. This checks agent responsiveness. ICMP echo and round-trip latency require different measurements.
2. The database showed zero configured preprocessing steps. The first sample in our window had itemid 42237, clock 1798184157 and value 1. The clock field is epoch time in seconds.
3. The mapping row pairs 1 with Up. The history view shows Up (1). Analysis can still use the raw number and timestamp.
4. A missed response can leave the series empty for that check. The operational question becomes how long it has been since the last observation. A missing row alone cannot identify the cause.

[Agent item reference](https://www.zabbix.com/documentation/8.0/en/manual/config/items/itemtypes/zabbix_agent) · [Passive checks](https://www.zabbix.com/documentation/8.0/en/manual/concepts/agent/active_passive_protocol)

## 3. Compare UI timestamps with SQL

Open Monitoring > Latest data, filter by Zabbix agent ping, select Graph and choose Values. Set the dashboard time zone to Asia/Tehran for the same display. The capture covers 11:05:00 through 11:16:00 local time. Each recorded sample falls at second 57.

![Eleven recorded values in the Tehran dashboard](values.png)

| Observation | UTC | Tehran | Value |
| --- | --- | --- | --- |
| Preceding sample, 24 Dec | 14:32:57 | 18:02:57 | 1 |
| First in window, 25 Dec | 07:35:57 | 11:05:57 | 1 |
| Last in window, 25 Dec | 07:45:57 | 11:15:57 | 1 |

The export includes the preceding sample for context. Subtract successive epoch times **within** the 11-point window to get ten intervals of 60 seconds. The elapsed time between the first and last points is 600 seconds. The earlier four-point illustration covers a subset of this window.

Across the boundary, 1798184157 minus 1798122777 equals 61,380 seconds. The query included all rows between these endpoints. The server and agent containers had recently restarted when inspected. The available records cannot establish when or why sampling stopped. Reporting 100% uptime from the stored ones would ignore this missing coverage.

## 4. Compare three item definitions on the same host

| Key | Information | Interval | History | Trends |
| --- | --- | --- | --- | --- |
| agent.ping | Unsigned response | 1 minute | 31 days | 365 days |
| system.uptime | Unsigned uptime in seconds | 30 seconds | 31 days | Disabled |
| agent.version | Character string | 1 hour | 31 days | Disabled |

The two numeric items have different trend settings. Zabbix summarizes numeric observations by hour using count, minimum, average and maximum. With only ones, the average stays at 1 even when sample counts drop. Inspect counts and raw timestamps when coverage matters. An hourly summary alone cannot locate a gap within the hour.

Both global retention overrides were off. The observed item settings describe configured retention. The trends_uint query returned zero rows for this item at inspection time. This run verified raw history and configuration only. Trend persistence and eventual expiration remain unverified. [History and trends](https://www.zabbix.com/documentation/8.0/en/manual/config/items/history_and_trends)

## 5. Reproduce the checks

From labs/zabbix/items, run the archived check using Python 3.10 or later. It checks row count, order, epoch conversion and values. The CSV contains local lab telemetry only. The interval was selected retrospectively to examine cadence after a gap. This is a deterministic configuration check.

```powershell
python verify.py
```

With the Lab 02 stack running, compare the current definition and the fixed historical window. The live agent check verifies a fresh response separately.

```powershell
../verify-agent.ps1
Get-Content inspect.sql | docker compose -f ../compose.yaml exec -T db psql -X -v ON_ERROR_STOP=1 -U zabbix
Get-Content window.sql | docker compose -f ../compose.yaml exec -T db psql -X --csv -v ON_ERROR_STOP=1 -U zabbix
```

[Configuration SQL](inspect.sql) · [Fixed window SQL](window.sql) · [Offline verification](verify.py)

A fresh database or expired history can return an empty historical window. Keep the archived CSV for reproducibility. Render the diagram with PyMuPDF using the following command.

```powershell
python -c "import pymupdf as p; d=p.open('evidence.svg'); d[0].get_pixmap().save('evidence.png')"
```

## 6. Capstone proposal

Display the last measured state alongside its timestamp, expected sampling interval and source freshness. Mark intervals with inadequate coverage as unknown. Record their duration separately when comparing alert rates. A device last seen as Up could have stopped reporting hours ago.
