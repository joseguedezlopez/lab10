-- ============================================================================
-- CAPACITY PLANNING - Análisis de Tablas Grandes y Propuesta de Purge
-- ============================================================================
-- Descripción: Identifica tablas grandes candidatas a purga/archivado
-- Compatible con: Oracle 12c+
-- ============================================================================

-- 1. Top 50 tablas más grandes por segmento
SELECT
    owner,
    segment_name AS table_name,
    tablespace_name,
    ROUND(bytes / 1024 / 1024 / 1024, 2) AS size_gb,
    ROUND(bytes / (SELECT SUM(bytes) FROM dba_segments) * 100, 2) AS pct_total
FROM dba_segments
WHERE segment_type = 'TABLE'
ORDER BY bytes DESC
FETCH FIRST 50 ROWS ONLY;

-- 2. Tablas con alto espacio desperdiciado (candidatas a reorganización)
SELECT
    owner,
    table_name,
    tablespace_name,
    ROUND(blocks * 8 / 1024, 2) AS allocated_mb,
    ROUND(num_rows * avg_row_len / 1024 / 1024, 2) AS actual_data_mb,
    ROUND((blocks * 8 / 1024) - (num_rows * avg_row_len / 1024 / 1024), 2) AS wasted_mb,
    ROUND(((blocks * 8 / 1024) - (num_rows * avg_row_len / 1024 / 1024)) / NULLIF(blocks * 8 / 1024, 0) * 100, 2) AS pct_wasted
FROM dba_tables
WHERE blocks > 1000
  AND num_rows IS NOT NULL
  AND (blocks * 8 / 1024) - (num_rows * avg_row_len / 1024 / 1024) > 100
ORDER BY wasted_mb DESC
FETCH FIRST 30 ROWS ONLY;

-- 3. Tablas con datos antiguos candidatas a purge (basado en estadísticas y particiones)
SELECT
    t.owner,
    t.table_name,
    t.tablespace_name,
    ROUND(s.bytes / 1024 / 1024 / 1024, 2) AS size_gb,
    t.num_rows,
    t.last_analyzed,
    CASE
        WHEN t.partitioned = 'YES' THEN 'PARTITION DROP'
        WHEN t.num_rows > 10000000 THEN 'CTAS + TRUNCATE'
        ELSE 'DELETE + SHRINK'
    END AS purge_strategy,
    CASE
        WHEN t.partitioned = 'YES' THEN
            'ALTER TABLE ' || t.owner || '.' || t.table_name || ' DROP PARTITION <partition_name>;'
        WHEN t.num_rows > 10000000 THEN
            'CREATE TABLE ' || t.owner || '.' || t.table_name || '_KEEP AS SELECT * FROM ' || t.owner || '.' || t.table_name || ' WHERE <fecha> >= ADD_MONTHS(SYSDATE, -6);'
        ELSE
            'DELETE FROM ' || t.owner || '.' || t.table_name || ' WHERE <fecha> < ADD_MONTHS(SYSDATE, -12);'
    END AS purge_ddl
FROM dba_tables t
JOIN dba_segments s ON t.owner = s.owner AND t.table_name = s.segment_name
WHERE s.bytes > 1073741824  -- > 1GB
  AND t.owner NOT IN ('SYS', 'SYSTEM', 'DBSNMP', 'SYSMAN')
ORDER BY s.bytes DESC;

-- 4. Particiones antiguas candidatas a drop
SELECT
    table_owner,
    table_name,
    partition_name,
    tablespace_name,
    ROUND(blocks * 8 / 1024 / 1024, 2) AS size_gb,
    num_rows,
    high_value,
    last_analyzed
FROM dba_tab_partitions
WHERE blocks * 8 / 1024 > 1024  -- > 1GB
ORDER BY table_owner, table_name, partition_position;

-- 5. Índices grandes asociados a tablas candidatas
SELECT
    i.owner,
    i.index_name,
    i.table_name,
    i.tablespace_name,
    ROUND(s.bytes / 1024 / 1024 / 1024, 2) AS size_gb,
    i.status,
    i.last_analyzed
FROM dba_indexes i
JOIN dba_segments s ON i.owner = s.owner AND i.index_name = s.segment_name
WHERE s.bytes > 536870912  -- > 512MB
ORDER BY s.bytes DESC
FETCH FIRST 30 ROWS ONLY;
