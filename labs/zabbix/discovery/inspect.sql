BEGIN READ ONLY;
SELECT r.itemid AS rule, m.lld_macro, m.path, p.itemid AS prototype,
       p.key_ AS pattern, p.templateid AS template_prototype, h.host AS origin,
       c.itemid AS instance, c.key_, c.units
FROM items c
JOIN item_discovery d ON d.itemid=c.itemid
JOIN items p ON p.itemid=d.parent_itemid AND p.flags=2
JOIN items t ON t.itemid=p.templateid JOIN hosts h ON h.hostid=t.hostid
JOIN item_discovery link ON link.itemid=p.itemid
JOIN items r ON r.itemid=link.lldruleid AND r.flags=1
JOIN lld_macro_path m ON m.itemid=r.itemid
WHERE c.itemid=72262 AND c.flags=4;

SELECT macro,value FROM hostmacro WHERE hostid IN (10001,10084)
AND macro LIKE '%NET.IF.IFNAME%';
SELECT key_,master_itemid,delay,step,item_preproc.type,item_preproc.params FROM items
LEFT JOIN item_preproc USING(itemid)
WHERE itemid IN (71820,66354,72258,72262) ORDER BY itemid,step;

SELECT to_timestamp(clock) AT TIME ZONE 'UTC' AS utc,value AS bps
FROM history_uint WHERE itemid=72262 AND clock BETWEEN 1798195320 AND 1798195500
ORDER BY clock;
COMMIT;
