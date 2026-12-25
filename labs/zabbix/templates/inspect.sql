-- Lab 05. Resolve current IDs by name and key. Keep all reads on one snapshot.
BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY;
SELECT h.host, t.host AS linked_template, ht.templateid AS template_host_id
FROM hosts h JOIN hosts_templates ht USING (hostid)
JOIN hosts t ON t.hostid = ht.templateid
WHERE h.host = 'Zabbix server' ORDER BY t.host;

SELECT c.key_, c.itemid AS child, c.templateid AS parent_item, t.host AS source,
       ht.templateid AS linked_template_host, p.templateid AS grandparent_item,
       p.delay AS source_delay, c.delay AS host_delay, c.history, c.trends,
       c.valuemapid = p.valuemapid AS same_map,
       EXISTS (SELECT FROM history_uint WHERE itemid = p.itemid) AS parent_data,
       s.value, to_timestamp(s.clock) AT TIME ZONE 'UTC' AS latest_utc
FROM hosts h JOIN items c USING (hostid)
LEFT JOIN items p ON p.itemid = c.templateid
LEFT JOIN hosts t ON t.hostid = p.hostid
LEFT JOIN hosts_templates ht ON ht.hostid = h.hostid AND ht.templateid = t.hostid
LEFT JOIN LATERAL (
    SELECT value, clock FROM history_uint WHERE itemid = c.itemid
    ORDER BY clock DESC, ns DESC LIMIT 1
) s ON true
WHERE h.host = 'Zabbix server' AND c.key_ = 'agent.ping';

-- For discovered rows, follow the local prototype before looking up its source.
WITH origins AS (
    SELECT c.itemid, c.flags, t.host AS source
    FROM hosts h JOIN items c USING (hostid)
    LEFT JOIN item_discovery d ON c.flags = 4 AND d.itemid = c.itemid
    LEFT JOIN items proto ON proto.itemid = d.parent_itemid AND proto.flags = 2
    LEFT JOIN items p ON p.itemid = CASE WHEN c.flags = 4 THEN proto.templateid ELSE c.templateid END
    LEFT JOIN hosts t ON t.hostid = p.hostid
    WHERE h.host = 'Zabbix server'
)
SELECT CASE WHEN grouping(source) = 1 THEN 'TOTAL' ELSE coalesce(source,'Unresolved') END AS origin,
       count(*) FILTER (WHERE flags = 0) AS ordinary,
       count(*) FILTER (WHERE flags = 4) AS discovered,
       count(*) FILTER (WHERE flags IN (0,4)) AS ui_items,
       count(*) FILTER (WHERE flags = 1) AS rules,
       count(*) FILTER (WHERE flags = 2) AS prototypes,
       count(*) AS joined_rows, count(DISTINCT itemid) AS unique_rows
FROM origins GROUP BY ROLLUP(source) ORDER BY grouping(source), source;
COMMIT;
