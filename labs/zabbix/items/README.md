# Lab 04 | How a ping becomes Up (1)

[Editable source](ping.svg) · [Earlier UI capture](../agent/history.png) · [Lab 02 setup](../agent/README.md)

![Four consecutive samples](ping.png)

On 25 December 2026 we inspected the existing Zabbix server host on revision f6a371b. The passive agent item 42237 inherits its definition from Linux by Zabbix agent (parent item 42197). Its key is agent.ping. It stores an unsigned integer in history_uint. It had zero preprocessing steps. The Zabbix agent ping status mapping labels 1 as Up. An absent response leaves a gap. Treat missing data separately from a measured zero.

The configured interval was one minute. Four consecutive values were 1 at epochs 1798184337, 1798184397, 1798184457 and 1798184517. All three gaps were 60 seconds. History was configured for 31 days and hourly trends for 365 days. Both global overrides were off. These are configuration observations. Actual expiry remains untested.

## Reproduce

From labs/zabbix with Lab 02 running, run ./verify-agent.ps1 and then the following PowerShell query. Expect a direct 1, a recent stored 1 and the latest four samples. IDs and times vary across installations. An empty series requires checking agent availability and allowing time for polling.

```powershell
@'
SELECT i.itemid, i.type, i.value_type, i.delay, i.history, i.trends,
       t.host AS source_template, v.name, m.value, m.newvalue,
       (SELECT count(*) FROM item_preproc WHERE itemid=i.itemid) AS steps
FROM items i JOIN hosts h ON h.hostid=i.hostid
JOIN items parent ON parent.itemid=i.templateid
JOIN hosts t ON t.hostid=parent.hostid
JOIN valuemap v ON v.valuemapid=i.valuemapid
JOIN valuemap_mapping m ON m.valuemapid=v.valuemapid
WHERE h.host='Zabbix server' AND i.key_='agent.ping';

SELECT u.clock, u.value, u.clock-lead(u.clock) OVER (ORDER BY u.clock DESC) AS gap
FROM history_uint u JOIN items i USING(itemid) JOIN hosts h USING(hostid)
WHERE h.host='Zabbix server' AND i.key_='agent.ping'
ORDER BY u.clock DESC LIMIT 4;

SELECT name,value_int FROM settings WHERE name IN ('hk_history_global','hk_trends_global');
'@ | docker compose exec -T db psql -v ON_ERROR_STOP=1 -U zabbix
```

Open Monitoring > Latest data and filter by Zabbix agent ping. Compare the raw number with the displayed label. Use UTC for the diagram and add 03:30 for the Tehran dashboard. Render the SVG with PyMuPDF as in Lab 02 using ping.svg and ping.png. Figma publication pending.
