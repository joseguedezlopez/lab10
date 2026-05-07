-- ============================================================================
-- CAPACITY PLANNING - Proyección de Crecimiento a 3 y 6 Meses
-- ============================================================================
-- Descripción: Proyecciones basadas en regresión lineal del histórico
-- Compatible con: Oracle 12c+
-- ============================================================================

-- Proyección de crecimiento por tablespace usando tendencia lineal
WITH monthly_data AS (
    SELECT
        ts.tablespace_name,
        TO_CHAR(sn.begin_interval_time, 'YYYY-MM') AS mes,
        MONTHS_BETWEEN(TRUNC(sn.begin_interval_time, 'MM'), ADD_MONTHS(TRUNC(SYSDATE, 'MM'), -12)) AS month_num,
        ROUND(MAX(sp.tablespace_usedsize * ts.block_size) / 1024 / 1024 / 1024, 2) AS used_gb
    FROM
        DBA_HIST_TBSPC_SPACE_USAGE sp
        JOIN DBA_TABLESPACES ts ON sp.tablespace_id = ts.tablespace_id
        JOIN DBA_HIST_SNAPSHOT sn ON sp.snap_id = sn.snap_id
    WHERE
        sn.begin_interval_time >= ADD_MONTHS(SYSDATE, -12)
    GROUP BY ts.tablespace_name, TO_CHAR(sn.begin_interval_time, 'YYYY-MM'),
             MONTHS_BETWEEN(TRUNC(sn.begin_interval_time, 'MM'), ADD_MONTHS(TRUNC(SYSDATE, 'MM'), -12))
),
regression AS (
    SELECT
        tablespace_name,
        REGR_SLOPE(used_gb, month_num) AS slope,
        REGR_INTERCEPT(used_gb, month_num) AS intercept,
        MAX(month_num) AS current_month,
        MAX(used_gb) AS current_used_gb
    FROM monthly_data
    GROUP BY tablespace_name
    HAVING COUNT(*) >= 3
)
SELECT
    tablespace_name,
    current_used_gb AS "Uso Actual (GB)",
    ROUND(slope, 4) AS "Crecimiento Mensual (GB)",
    ROUND(intercept + slope * (current_month + 3), 2) AS "Proyección 3 Meses (GB)",
    ROUND(intercept + slope * (current_month + 6), 2) AS "Proyección 6 Meses (GB)",
    ROUND(slope * 3, 2) AS "Incremento Estimado 3M (GB)",
    ROUND(slope * 6, 2) AS "Incremento Estimado 6M (GB)"
FROM regression
ORDER BY slope DESC;

-- Estimación de fecha de agotamiento de espacio
WITH space_data AS (
    SELECT
        df.tablespace_name,
        df.total_mb / 1024 AS total_gb,
        (df.total_mb - fs.free_mb) / 1024 AS used_gb,
        fs.free_mb / 1024 AS free_gb
    FROM
        (SELECT tablespace_name, SUM(bytes)/1024/1024 AS total_mb FROM dba_data_files GROUP BY tablespace_name) df
        JOIN (SELECT tablespace_name, SUM(bytes)/1024/1024 AS free_mb FROM dba_free_space GROUP BY tablespace_name) fs
        ON df.tablespace_name = fs.tablespace_name
),
growth_rate AS (
    SELECT
        ts.tablespace_name,
        REGR_SLOPE(
            sp.tablespace_usedsize * ts.block_size / 1024 / 1024 / 1024,
            MONTHS_BETWEEN(sn.begin_interval_time, ADD_MONTHS(SYSDATE, -12))
        ) AS monthly_growth_gb
    FROM
        DBA_HIST_TBSPC_SPACE_USAGE sp
        JOIN DBA_TABLESPACES ts ON sp.tablespace_id = ts.tablespace_id
        JOIN DBA_HIST_SNAPSHOT sn ON sp.snap_id = sn.snap_id
    WHERE sn.begin_interval_time >= ADD_MONTHS(SYSDATE, -12)
    GROUP BY ts.tablespace_name
)
SELECT
    sd.tablespace_name,
    ROUND(sd.total_gb, 2) AS "Total (GB)",
    ROUND(sd.used_gb, 2) AS "Usado (GB)",
    ROUND(sd.free_gb, 2) AS "Libre (GB)",
    ROUND(gr.monthly_growth_gb, 4) AS "Crecimiento/Mes (GB)",
    CASE
        WHEN gr.monthly_growth_gb > 0 THEN
            ROUND(sd.free_gb / gr.monthly_growth_gb, 1)
        ELSE NULL
    END AS "Meses Hasta Agotamiento",
    CASE
        WHEN gr.monthly_growth_gb > 0 THEN
            TO_CHAR(ADD_MONTHS(SYSDATE, FLOOR(sd.free_gb / gr.monthly_growth_gb)), 'YYYY-MM-DD')
        ELSE 'N/A'
    END AS "Fecha Estimada Agotamiento"
FROM space_data sd
JOIN growth_rate gr ON sd.tablespace_name = gr.tablespace_name
WHERE gr.monthly_growth_gb > 0
ORDER BY "Meses Hasta Agotamiento";
