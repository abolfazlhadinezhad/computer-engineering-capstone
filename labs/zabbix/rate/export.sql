-- Original Lab 10 database. Supply inclusive Unix seconds with psql -v.
COPY (
    SELECT clock,ns,value AS bps FROM history_uint
    WHERE itemid=72262 AND clock BETWEEN :lo AND :hi
    ORDER BY clock,ns
) TO STDOUT WITH CSV HEADER;
