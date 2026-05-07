-- ============================================================================
-- CAPACITY PLANNING - Propuesta de Ampliación de Tablespaces Críticos
-- ============================================================================
-- Descripción: Genera recomendaciones de ampliación para tablespaces críticos
-- Compatible con: Oracle 12c+
-- ============================================================================

-- Tablespaces críticos que necesitan ampliación (>80% uso o <3 meses para agotamiento)
WITH current_usage AS (
    SELECT
        df.tablespace_name,
        ROUND(df.total_mb, 2) AS total_mb,
        ROUND(df.total_mb - NVL(fs.free_mb, 0), 2) AS used_mb,
        ROUND(NVL(fs.free_mb, 0), 2) AS free_mb,
        ROUND((df.total_mb - NVL(fs.free_mb, 0)) / df.total_mb * 100, 2) AS pct_used,
        df.max_mb
    FROM
        (SELECT tablespace_name,
                SUM(bytes)/1024/1024 AS total_mb,
                SUM(DECODE(autoextensible, 'YES', maxbytes, bytes))/1024/1024 AS max_mb
         FROM dba_data_files GROUP BY tablespace_name) df
        LEFT JOIN
        (SELECT tablespace_name, SUM(bytes)/1024/1024 AS free_mb
         FROM dba_free_space GROUP BY tablespace_name) fs
        ON df.tablespace_name = fs.tablespace_name
),
growth_rate AS (
    SELECT
        ts.tablespace_name,
        REGR_SLOPE(
            sp.tablespace_usedsize * ts.block_size / 1024 / 1024,
            MONTHS_BETWEEN(sn.begin_interval_time, ADD_MONTHS(SYSDATE, -6))
        ) AS monthly_growth_mb
    FROM
        DBA_HIST_TBSPC_SPACE_USAGE sp
        JOIN DBA_TABLESPACES ts ON sp.tablespace_id = ts.tablespace_id
        JOIN DBA_HIST_SNAPSHOT sn ON sp.snap_id = sn.snap_id
    WHERE sn.begin_interval_time >= ADD_MONTHS(SYSDATE, -6)
    GROUP BY ts.tablespace_name
)
SELECT
    cu.tablespace_name,
    cu.total_mb AS "Tamaño Actual (MB)",
    cu.used_mb AS "Usado (MB)",
    cu.free_mb AS "Libre (MB)",
    cu.pct_used AS "% Uso",
    ROUND(NVL(gr.monthly_growth_mb, 0), 2) AS "Crecimiento/Mes (MB)",
    CASE
        WHEN cu.pct_used >= 90 THEN 'CRÍTICO'
        WHEN cu.pct_used >= 80 THEN 'ALTO'
        WHEN cu.pct_used >= 70 THEN 'MEDIO'
        ELSE 'NORMAL'
    END AS "Nivel Riesgo",
    ROUND(NVL(gr.monthly_growth_mb, 0) * 6 * 1.3, 0) AS "Ampliación Recomendada (MB)",
    'ALTER DATABASE DATAFILE ''' || df.file_name || ''' RESIZE ' ||
        CEIL((cu.used_mb + NVL(gr.monthly_growth_mb, 0) * 6 * 1.3) / 1024) || 'G;' AS "DDL Recomendado"
FROM current_usage cu
LEFT JOIN growth_rate gr ON cu.tablespace_name = gr.tablespace_name
LEFT JOIN (
    SELECT tablespace_name, file_name,
           ROW_NUMBER() OVER (PARTITION BY tablespace_name ORDER BY bytes DESC) AS rn
    FROM dba_data_files
) df ON cu.tablespace_name = df.tablespace_name AND df.rn = 1
WHERE cu.pct_used >= 70 OR (gr.monthly_growth_mb > 0 AND cu.free_mb / gr.monthly_growth_mb < 6)
ORDER BY cu.pct_used DESC;

-- Generar script de ampliación automática
SELECT
    '-- Tablespace: ' || tablespace_name || ' (Uso: ' || pct_used || '%)' AS comentario,
    CASE
        WHEN pct_used >= 80 THEN
            'ALTER TABLESPACE ' || tablespace_name || ' ADD DATAFILE ''+DATA'' SIZE 10G AUTOEXTEND ON NEXT 1G MAXSIZE 32G;'
        ELSE
            'ALTER TABLESPACE ' || tablespace_name || ' ADD DATAFILE ''+DATA'' SIZE 5G AUTOEXTEND ON NEXT 512M MAXSIZE 20G;'
    END AS ddl_script
FROM (
    SELECT
        df.tablespace_name,
        ROUND((df.total_mb - NVL(fs.free_mb, 0)) / df.total_mb * 100, 2) AS pct_used
    FROM
        (SELECT tablespace_name, SUM(bytes)/1024/1024 AS total_mb FROM dba_data_files GROUP BY tablespace_name) df
        LEFT JOIN (SELECT tablespace_name, SUM(bytes)/1024/1024 AS free_mb FROM dba_free_space GROUP BY tablespace_name) fs
        ON df.tablespace_name = fs.tablespace_name
    WHERE (df.total_mb - NVL(fs.free_mb, 0)) / df.total_mb * 100 >= 70
)
ORDER BY pct_used DESC;
