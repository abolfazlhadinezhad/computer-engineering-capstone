-- Read-only inspection of the Lab 04 fixture.
SELECT i.itemid, i.key_, i.delay, i.history, i.trends, i.type, i.value_type,
       t.host AS source_template, parent.itemid AS parent_item, v.name,
       m.value, m.newvalue,
       (SELECT count(*) FROM item_preproc WHERE itemid=i.itemid) AS steps
FROM items i JOIN hosts h ON h.hostid=i.hostid
LEFT JOIN items parent ON parent.itemid=i.templateid
LEFT JOIN hosts t ON t.hostid=parent.hostid
LEFT JOIN valuemap v ON v.valuemapid=i.valuemapid
LEFT JOIN valuemap_mapping m ON m.valuemapid=v.valuemapid
WHERE h.host='Zabbix server' AND i.key_='agent.ping';

SELECT name,value_int FROM settings WHERE name IN ('hk_history_global','hk_trends_global');

SELECT i.key_,i.delay,i.history,i.trends,i.value_type
FROM items i JOIN hosts h USING(hostid)
WHERE h.host='Zabbix server' AND i.key_ IN ('agent.ping','system.uptime','agent.version');
