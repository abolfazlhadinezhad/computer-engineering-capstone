-- Zabbix 8.0.1, original lab database. All timestamps below are UTC.
BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY;
SELECT i.key_, i.itemid, i.delay, f.functionid, f.name, f.parameter, t.triggerid,
       t.templateid AS parent_trigger, t.expression, r.value AS trigger_value, r.state
FROM hosts h JOIN items i USING (hostid)
LEFT JOIN functions f USING (itemid)
LEFT JOIN triggers t USING (triggerid)
LEFT JOIN trigger_rtdata r USING (triggerid)
WHERE h.host = 'Zabbix server'
  AND i.key_ IN ('agent.ping', 'zabbix[host,agent,available]')
ORDER BY i.itemid;

SELECT value, newvalue FROM valuemap_mapping
WHERE valuemapid = (SELECT valuemapid FROM items WHERE itemid = 42266) ORDER BY value;

SELECT h.host, m.value FROM hostmacro m JOIN hosts h USING (hostid)
WHERE m.macro = '{$AGENT.TIMEOUT}' AND h.hostid IN
    (SELECT templateid FROM hosts_templates WHERE hostid = 10084 UNION SELECT 10084);

-- Reconstruct only the two observed event windows. Compare nanoseconds at the edges.
WITH pair AS (
    SELECT e.* FROM event_recovery er JOIN events e ON e.eventid IN (er.eventid, er.r_eventid)
    WHERE er.eventid = 2 AND e.source = 0 AND e.object = 0 AND e.objectid = 22391
)
SELECT e.eventid, to_timestamp(e.clock) AT TIME ZONE 'UTC' AS event_utc,
       e.value AS recorded, array_agg(s.value ORDER BY s.clock,s.ns) AS samples,
       max(s.value) AS peak, (max(s.value) = 0)::int AS replay,
       (max(s.value) = 0)::int = e.value AS agrees
FROM pair e LEFT JOIN history_uint s ON s.itemid = 42266
    AND (s.clock,s.ns) > (e.clock - 180,e.ns)
    AND (s.clock,s.ns) <= (e.clock,e.ns)
GROUP BY e.eventid, e.clock, e.value ORDER BY e.clock;

-- Export the observed series and event markers without filling missing minutes.
COPY (
    SELECT to_char(to_timestamp(s.clock) AT TIME ZONE 'UTC','YYYY-MM-DD HH24:MI:SS') AS utc,
           s.ns, s.itemid, s.value, e.eventid, e.value AS trigger_value
    FROM history_uint s LEFT JOIN events e ON e.objectid = 22391 AND e.source = 0
      AND e.object = 0 AND (e.clock,e.ns) = (s.clock,s.ns)
    WHERE s.itemid IN (42266,42237) AND s.clock BETWEEN 1798119206 AND 1798121126
    ORDER BY s.clock, s.ns
) TO STDOUT WITH CSV HEADER;
COMMIT;
