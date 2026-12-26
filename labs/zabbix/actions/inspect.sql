-- Lab 08, original local database. No recipient or message fields.
BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY;
SELECT e.eventid, e.objectid AS trigger_id, e.value AS problem_value,
       to_timestamp(e.clock) AT TIME ZONE 'UTC' AS opened_utc,
       p.r_eventid AS problem_link, er.r_eventid AS recovery_link,
       r.value AS recovery_value, to_timestamp(r.clock) AT TIME ZONE 'UTC' AS closed_utc
FROM events e
LEFT JOIN problem p USING (eventid)
LEFT JOIN event_recovery er USING (eventid)
LEFT JOIN events r ON r.eventid = er.r_eventid AND r.objectid = e.objectid
    AND r.source = e.source AND r.object = e.object
WHERE e.source = 0 AND e.object = 0 AND e.eventid = 9;

SELECT count(*) AS alert_rows,
       count(*) FILTER (WHERE alerttype = 0) AS message_rows
FROM alerts WHERE eventid IN (9,10) OR p_eventid IN (9,10);

SELECT a.actionid, a.name, a.status, count(o.operationid) AS operations
FROM actions a LEFT JOIN operations o USING (actionid)
WHERE a.eventsource = 0 GROUP BY a.actionid ORDER BY a.actionid;
COMMIT;
