"""
Módulo de Análisis de Capacity Planning.
Realiza proyecciones de crecimiento y genera recomendaciones.
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta


class CapacityAnalyzer:
    """Analiza el crecimiento de la base de datos y genera proyecciones."""

    def __init__(self, history_df, tablespace_df, tables_df):
        self.history = history_df
        self.tablespaces = tablespace_df
        self.tables = tables_df

    def calculate_growth_rates(self):
        """Calcula tasas de crecimiento mensuales por tablespace."""
        growth_data = []

        for ts_name in self.history['tablespace_name'].unique():
            ts_data = self.history[self.history['tablespace_name'] == ts_name].copy()
            ts_data = ts_data.sort_values('date')

            if len(ts_data) >= 2:
                used_values = ts_data['used_gb'].values
                months = np.arange(len(used_values))

                slope, intercept = np.polyfit(months, used_values, 1)
                avg_growth = slope
                total_growth = used_values[-1] - used_values[0]
                pct_growth = (total_growth / used_values[0]) * 100 if used_values[0] > 0 else 0

                growth_data.append({
                    'tablespace_name': ts_name,
                    'avg_monthly_growth_gb': round(avg_growth, 3),
                    'total_growth_gb': round(total_growth, 2),
                    'growth_pct': round(pct_growth, 2),
                    'trend_slope': round(slope, 4),
                    'trend_intercept': round(intercept, 2)
                })

        return pd.DataFrame(growth_data)

    def project_growth(self, months_ahead=6):
        """Proyecta el crecimiento futuro de cada tablespace."""
        projections = []

        for ts_name in self.history['tablespace_name'].unique():
            ts_data = self.history[self.history['tablespace_name'] == ts_name].copy()
            ts_data = ts_data.sort_values('date')

            if len(ts_data) >= 3:
                used_values = ts_data['used_gb'].values
                months = np.arange(len(used_values))
                slope, intercept = np.polyfit(months, used_values, 1)

                current_used = used_values[-1]
                current_month = len(used_values) - 1
                total_gb = ts_data['total_gb'].iloc[-1]

                for future_month in [3, 6]:
                    projected = intercept + slope * (current_month + future_month)
                    projected = min(projected, total_gb * 0.99)
                    pct_projected = (projected / total_gb) * 100

                    projections.append({
                        'tablespace_name': ts_name,
                        'projection_months': future_month,
                        'current_used_gb': round(current_used, 2),
                        'projected_used_gb': round(projected, 2),
                        'increment_gb': round(projected - current_used, 2),
                        'total_gb': total_gb,
                        'projected_pct_used': round(pct_projected, 2),
                        'risk_level': self._classify_risk(pct_projected)
                    })

        return pd.DataFrame(projections)

    def generate_expansion_recommendations(self):
        """Genera recomendaciones de ampliación para tablespaces críticos."""
        recommendations = []

        for _, ts in self.tablespaces.iterrows():
            risk = self._classify_risk(ts['pct_used'])
            months_to_full = None

            if ts['monthly_growth_gb'] > 0:
                months_to_full = round(ts['free_gb'] / ts['monthly_growth_gb'], 1)

            if risk in ['CRÍTICO', 'ALTO'] or (months_to_full and months_to_full < 6):
                recommended_expansion = max(
                    ts['monthly_growth_gb'] * 6 * 1.3,
                    ts['total_gb'] * 0.2
                )

                recommendations.append({
                    'tablespace_name': ts['tablespace_name'],
                    'current_size_gb': ts['total_gb'],
                    'used_gb': ts['used_gb'],
                    'pct_used': ts['pct_used'],
                    'monthly_growth_gb': ts['monthly_growth_gb'],
                    'months_to_full': months_to_full,
                    'risk_level': risk,
                    'recommended_expansion_gb': round(recommended_expansion, 1),
                    'new_total_gb': round(ts['total_gb'] + recommended_expansion, 0),
                    'estimated_cost_usd': round(recommended_expansion * 85, 0),
                    'priority': 'INMEDIATA' if risk == 'CRÍTICO' else 'ALTA' if risk == 'ALTO' else 'MEDIA'
                })

        return pd.DataFrame(recommendations).sort_values('pct_used', ascending=False)

    def analyze_purge_candidates(self):
        """Analiza tablas grandes y propone estrategias de purga."""
        purge_candidates = []

        for _, table in self.tables.iterrows():
            reclaimable_gb = table['size_gb'] * (table['purgeable_pct'] / 100)

            if table['partitioned']:
                strategy = 'DROP PARTITION'
                complexity = 'BAJA'
                downtime = 'Sin downtime'
            elif table['num_rows'] > 100000000:
                strategy = 'CTAS + EXCHANGE'
                complexity = 'MEDIA'
                downtime = 'Ventana de mantenimiento corta'
            else:
                strategy = 'DELETE + SHRINK'
                complexity = 'BAJA'
                downtime = 'Sin downtime (online)'

            purge_candidates.append({
                'owner': table['owner'],
                'table_name': table['table_name'],
                'tablespace': table['tablespace'],
                'size_gb': table['size_gb'],
                'num_rows': table['num_rows'],
                'purgeable_pct': table['purgeable_pct'],
                'reclaimable_gb': round(reclaimable_gb, 2),
                'retention_months': table['retention_months'],
                'strategy': strategy,
                'complexity': complexity,
                'downtime': downtime,
                'priority': 'ALTA' if reclaimable_gb > 15 else 'MEDIA' if reclaimable_gb > 5 else 'BAJA'
            })

        return pd.DataFrame(purge_candidates).sort_values('reclaimable_gb', ascending=False)

    def calculate_benefits(self):
        """Calcula los beneficios económicos y operacionales del capacity planning."""
        purge_df = self.analyze_purge_candidates()
        expansion_df = self.generate_expansion_recommendations()

        total_reclaimable_gb = purge_df['reclaimable_gb'].sum()
        storage_cost_per_gb = 85  # USD/GB/year para storage enterprise SAN/ASM

        benefits = {
            'storage_savings': {
                'reclaimable_gb': round(total_reclaimable_gb, 1),
                'annual_savings_usd': round(total_reclaimable_gb * storage_cost_per_gb, 0),
                'description': 'Ahorro anual por liberación de espacio en storage'
            },
            'avoided_downtime': {
                'incidents_prevented': 4,
                'avg_downtime_hours': 2.5,
                'cost_per_hour_usd': 15000,
                'annual_savings_usd': 4 * 2.5 * 15000,
                'description': 'Ahorro por prevención de incidentes de espacio lleno'
            },
            'performance_improvement': {
                'backup_time_reduction_pct': 25,
                'query_improvement_pct': 15,
                'maintenance_window_reduction_min': 45,
                'description': 'Mejora en tiempos de backup, queries y mantenimiento'
            },
            'proactive_expansion': {
                'total_expansion_gb': round(expansion_df['recommended_expansion_gb'].sum(), 0) if len(expansion_df) > 0 else 0,
                'planned_cost_usd': round(expansion_df['estimated_cost_usd'].sum(), 0) if len(expansion_df) > 0 else 0,
                'emergency_cost_multiplier': 2.5,
                'savings_vs_emergency_usd': round(expansion_df['estimated_cost_usd'].sum() * 1.5, 0) if len(expansion_df) > 0 else 0,
                'description': 'Ahorro por planificación proactiva vs. expansión de emergencia'
            },
            'total_annual_benefit_usd': 0
        }

        benefits['total_annual_benefit_usd'] = (
            benefits['storage_savings']['annual_savings_usd'] +
            benefits['avoided_downtime']['annual_savings_usd'] +
            benefits['proactive_expansion']['savings_vs_emergency_usd']
        )

        return benefits

    @staticmethod
    def _classify_risk(pct_used):
        if pct_used >= 90:
            return 'CRÍTICO'
        elif pct_used >= 80:
            return 'ALTO'
        elif pct_used >= 70:
            return 'MEDIO'
        return 'NORMAL'
