"""
Generador de datos de muestra para Capacity Planning.
Simula datos históricos de una base de datos Oracle de producción.
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta


def generate_tablespace_history(months=12):
    """Genera histórico de crecimiento de tablespaces."""
    np.random.seed(42)

    tablespaces = {
        'USERS_DATA': {'initial_gb': 120, 'growth_rate': 3.5, 'total_gb': 200},
        'TRANSACTIONS': {'initial_gb': 85, 'growth_rate': 5.2, 'total_gb': 150},
        'AUDIT_LOG': {'initial_gb': 45, 'growth_rate': 8.1, 'total_gb': 80},
        'INDEXES': {'initial_gb': 60, 'growth_rate': 2.8, 'total_gb': 100},
        'TEMP': {'initial_gb': 30, 'growth_rate': 1.2, 'total_gb': 64},
        'SYSTEM': {'initial_gb': 15, 'growth_rate': 0.3, 'total_gb': 30},
        'UNDO': {'initial_gb': 25, 'growth_rate': 0.5, 'total_gb': 50},
        'ARCHIVE_DATA': {'initial_gb': 200, 'growth_rate': 6.5, 'total_gb': 300},
    }

    records = []
    base_date = datetime.now() - timedelta(days=months * 30)

    for ts_name, config in tablespaces.items():
        for month in range(months):
            date = base_date + timedelta(days=month * 30)
            noise = np.random.normal(0, config['growth_rate'] * 0.1)
            used_gb = config['initial_gb'] + (config['growth_rate'] + noise) * month
            used_gb = min(used_gb, config['total_gb'] * 0.98)

            records.append({
                'tablespace_name': ts_name,
                'date': date.strftime('%Y-%m'),
                'total_gb': config['total_gb'],
                'used_gb': round(used_gb, 2),
                'free_gb': round(config['total_gb'] - used_gb, 2),
                'pct_used': round(used_gb / config['total_gb'] * 100, 2)
            })

    return pd.DataFrame(records)


def generate_large_tables():
    """Genera datos de tablas grandes candidatas a purge."""
    tables = [
        {'owner': 'APP_PROD', 'table_name': 'TRX_HISTORY', 'tablespace': 'TRANSACTIONS',
         'size_gb': 42.5, 'num_rows': 850000000, 'avg_row_len': 52,
         'last_analyzed': '2026-05-01', 'partitioned': True,
         'retention_months': 24, 'purgeable_pct': 45},
        {'owner': 'APP_PROD', 'table_name': 'AUDIT_TRAIL', 'tablespace': 'AUDIT_LOG',
         'size_gb': 38.2, 'num_rows': 1200000000, 'avg_row_len': 34,
         'last_analyzed': '2026-05-01', 'partitioned': True,
         'retention_months': 12, 'purgeable_pct': 60},
        {'owner': 'APP_PROD', 'table_name': 'SESSION_LOG', 'tablespace': 'USERS_DATA',
         'size_gb': 28.7, 'num_rows': 450000000, 'avg_row_len': 67,
         'last_analyzed': '2026-04-28', 'partitioned': False,
         'retention_months': 6, 'purgeable_pct': 70},
        {'owner': 'APP_PROD', 'table_name': 'NOTIFICATION_QUEUE', 'tablespace': 'USERS_DATA',
         'size_gb': 22.1, 'num_rows': 380000000, 'avg_row_len': 61,
         'last_analyzed': '2026-05-01', 'partitioned': True,
         'retention_months': 3, 'purgeable_pct': 80},
        {'owner': 'APP_PROD', 'table_name': 'API_REQUEST_LOG', 'tablespace': 'AUDIT_LOG',
         'size_gb': 19.8, 'num_rows': 920000000, 'avg_row_len': 23,
         'last_analyzed': '2026-04-30', 'partitioned': True,
         'retention_months': 6, 'purgeable_pct': 55},
        {'owner': 'REPORTING', 'table_name': 'RPT_DAILY_SUMMARY', 'tablespace': 'ARCHIVE_DATA',
         'size_gb': 15.3, 'num_rows': 200000000, 'avg_row_len': 80,
         'last_analyzed': '2026-04-25', 'partitioned': True,
         'retention_months': 18, 'purgeable_pct': 35},
        {'owner': 'APP_PROD', 'table_name': 'USER_ACTIVITY', 'tablespace': 'USERS_DATA',
         'size_gb': 12.8, 'num_rows': 150000000, 'avg_row_len': 89,
         'last_analyzed': '2026-05-01', 'partitioned': False,
         'retention_months': 12, 'purgeable_pct': 50},
        {'owner': 'ETL_STAGE', 'table_name': 'STG_LOAD_TEMP', 'tablespace': 'TEMP',
         'size_gb': 8.5, 'num_rows': 50000000, 'avg_row_len': 178,
         'last_analyzed': '2026-04-20', 'partitioned': False,
         'retention_months': 1, 'purgeable_pct': 90},
    ]
    return pd.DataFrame(tables)


def generate_current_tablespace_status():
    """Genera estado actual detallado de tablespaces."""
    data = [
        {'tablespace_name': 'USERS_DATA', 'total_gb': 200, 'used_gb': 162.4,
         'free_gb': 37.6, 'pct_used': 81.2, 'autoextend': True, 'max_gb': 250,
         'datafiles': 4, 'monthly_growth_gb': 3.5},
        {'tablespace_name': 'TRANSACTIONS', 'total_gb': 150, 'used_gb': 138.7,
         'free_gb': 11.3, 'pct_used': 92.5, 'autoextend': True, 'max_gb': 200,
         'datafiles': 3, 'monthly_growth_gb': 5.2},
        {'tablespace_name': 'AUDIT_LOG', 'total_gb': 80, 'used_gb': 72.8,
         'free_gb': 7.2, 'pct_used': 91.0, 'autoextend': False, 'max_gb': 80,
         'datafiles': 2, 'monthly_growth_gb': 8.1},
        {'tablespace_name': 'INDEXES', 'total_gb': 100, 'used_gb': 82.5,
         'free_gb': 17.5, 'pct_used': 82.5, 'autoextend': True, 'max_gb': 150,
         'datafiles': 2, 'monthly_growth_gb': 2.8},
        {'tablespace_name': 'ARCHIVE_DATA', 'total_gb': 300, 'used_gb': 268.3,
         'free_gb': 31.7, 'pct_used': 89.4, 'autoextend': True, 'max_gb': 400,
         'datafiles': 6, 'monthly_growth_gb': 6.5},
        {'tablespace_name': 'TEMP', 'total_gb': 64, 'used_gb': 42.1,
         'free_gb': 21.9, 'pct_used': 65.8, 'autoextend': True, 'max_gb': 100,
         'datafiles': 2, 'monthly_growth_gb': 1.2},
        {'tablespace_name': 'SYSTEM', 'total_gb': 30, 'used_gb': 18.5,
         'free_gb': 11.5, 'pct_used': 61.7, 'autoextend': True, 'max_gb': 50,
         'datafiles': 1, 'monthly_growth_gb': 0.3},
        {'tablespace_name': 'UNDO', 'total_gb': 50, 'used_gb': 31.2,
         'free_gb': 18.8, 'pct_used': 62.4, 'autoextend': True, 'max_gb': 80,
         'datafiles': 1, 'monthly_growth_gb': 0.5},
    ]
    return pd.DataFrame(data)
