-- Original Lab 07 database only. Supply inclusive epoch-second bounds.
COPY (
    SELECT clock, ns, itemid AS source_id, value, NULL::bigint AS event_id,
           NULL::bigint AS recovery_id
    FROM history_uint
    WHERE itemid IN (42237,42266) AND clock BETWEEN :lo AND :hi
    UNION ALL
    SELECT e.clock, e.ns, e.objectid, e.value, e.eventid, r.r_eventid
    FROM events e LEFT JOIN event_recovery r ON r.eventid = e.eventid
    WHERE e.source = 0 AND e.object = 0 AND e.objectid = 22391
      AND e.clock BETWEEN :lo AND :hi
    ORDER BY clock, ns, source_id DESC
) TO STDOUT WITH CSV HEADER;
