SELECT u.clock, to_timestamp(u.clock) AT TIME ZONE 'UTC' AS utc, u.value
FROM history_uint u JOIN items i USING(itemid) JOIN hosts h USING(hostid)
WHERE h.host='Zabbix server' AND i.key_='agent.ping'
AND u.clock BETWEEN 1798122777 AND 1798184757
ORDER BY u.clock, u.ns;
