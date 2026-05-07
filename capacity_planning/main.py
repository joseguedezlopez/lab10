"""
Capacity Planning - Aplicación Principal
=========================================
Genera análisis completo de capacity planning para base de datos Oracle.
Incluye: histórico de crecimiento, proyecciones, recomendaciones de ampliación,
propuestas de purge y dashboard de beneficios.

Uso:
    python -m capacity_planning.main [--output-dir OUTPUT_DIR]
"""

import argparse
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import pandas as pd
from jinja2 import Environment, FileSystemLoader

from capacity_planning.analyzer import CapacityAnalyzer
from capacity_planning.data.sample_data import (
    generate_tablespace_history,
    generate_large_tables,
    generate_current_tablespace_status,
)


def create_historical_growth_chart(history_df, output_path):
    """Genera gráfico de crecimiento histórico."""
    fig, axes = plt.subplots(2, 1, figsize=(14, 10))

    critical_ts = ['TRANSACTIONS', 'AUDIT_LOG', 'ARCHIVE_DATA', 'USERS_DATA']
    colors = ['#dc2626', '#ea580c', '#7c3aed', '#2563eb']

    ax = axes[0]
    for ts_name, color in zip(critical_ts, colors):
        ts_data = history_df[history_df['tablespace_name'] == ts_name].sort_values('date')
        ax.plot(ts_data['date'], ts_data['used_gb'], marker='o', linewidth=2,
                label=ts_name, color=color, markersize=4)
        ax.fill_between(ts_data['date'], ts_data['used_gb'], alpha=0.1, color=color)

    ax.set_title('Crecimiento Histórico - Tablespaces Críticos (12 meses)', fontsize=13, fontweight='bold')
    ax.set_xlabel('Mes')
    ax.set_ylabel('Espacio Utilizado (GB)')
    ax.legend(loc='upper left', framealpha=0.9)
    ax.grid(True, alpha=0.3)
    ax.tick_params(axis='x', rotation=45)

    ax2 = axes[1]
    other_ts = [t for t in history_df['tablespace_name'].unique() if t not in critical_ts]
    other_colors = ['#059669', '#0891b2', '#4f46e5', '#be185d']

    for ts_name, color in zip(other_ts, other_colors):
        ts_data = history_df[history_df['tablespace_name'] == ts_name].sort_values('date')
        ax2.plot(ts_data['date'], ts_data['used_gb'], marker='s', linewidth=2,
                 label=ts_name, color=color, markersize=4)

    ax2.set_title('Crecimiento Histórico - Otros Tablespaces', fontsize=13, fontweight='bold')
    ax2.set_xlabel('Mes')
    ax2.set_ylabel('Espacio Utilizado (GB)')
    ax2.legend(loc='upper left', framealpha=0.9)
    ax2.grid(True, alpha=0.3)
    ax2.tick_params(axis='x', rotation=45)

    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()


def create_projection_chart(history_df, projections_df, output_path):
    """Genera gráfico de proyecciones de crecimiento."""
    fig, ax = plt.subplots(figsize=(14, 7))

    critical_ts = ['TRANSACTIONS', 'AUDIT_LOG', 'ARCHIVE_DATA', 'USERS_DATA']
    colors = ['#dc2626', '#ea580c', '#7c3aed', '#2563eb']

    for ts_name, color in zip(critical_ts, colors):
        ts_history = history_df[history_df['tablespace_name'] == ts_name].sort_values('date')
        ts_proj = projections_df[projections_df['tablespace_name'] == ts_name]

        dates = list(ts_history['date'].values)
        values = list(ts_history['used_gb'].values)

        ax.plot(dates, values, marker='o', linewidth=2, color=color,
                label=f'{ts_name} (histórico)', markersize=4)

        if len(ts_proj) > 0:
            proj_3m = ts_proj[ts_proj['projection_months'] == 3]
            proj_6m = ts_proj[ts_proj['projection_months'] == 6]

            proj_dates = []
            proj_values = [values[-1]]
            proj_dates_labels = [dates[-1]]

            now = datetime.now()
            for m, proj_row in [(3, proj_3m), (6, proj_6m)]:
                if len(proj_row) > 0:
                    future_date = (now + timedelta(days=m * 30)).strftime('%Y-%m')
                    proj_dates_labels.append(future_date)
                    proj_values.append(proj_row.iloc[0]['projected_used_gb'])

            ax.plot(proj_dates_labels, proj_values, linestyle='--', linewidth=2,
                    color=color, alpha=0.6, marker='^', markersize=8)

            total_gb = ts_history['total_gb'].iloc[-1]
            ax.axhline(y=total_gb, color=color, linestyle=':', alpha=0.3)

    ax.set_title('Proyección de Crecimiento a 3 y 6 Meses', fontsize=14, fontweight='bold')
    ax.set_xlabel('Período')
    ax.set_ylabel('Espacio Utilizado (GB)')

    historical_patch = mpatches.Patch(color='gray', label='─── Histórico')
    projection_patch = mpatches.Patch(color='gray', alpha=0.6, label='- - - Proyección')
    ax.legend(loc='upper left', framealpha=0.9)

    ax.grid(True, alpha=0.3)
    ax.tick_params(axis='x', rotation=45)
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()


def create_purge_analysis_chart(purge_df, output_path):
    """Genera gráfico de análisis de purga."""
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))

    ax1 = axes[0]
    table_labels = [f"{r['owner']}.{r['table_name']}" for _, r in purge_df.iterrows()]
    short_labels = [f"{r['table_name'][:15]}" for _, r in purge_df.iterrows()]
    sizes = purge_df['size_gb'].values
    reclaimable = purge_df['reclaimable_gb'].values

    x = np.arange(len(short_labels))
    width = 0.35

    bars1 = ax1.bar(x - width/2, sizes, width, label='Tamaño Total', color='#3b82f6', alpha=0.8)
    bars2 = ax1.bar(x + width/2, reclaimable, width, label='Recuperable', color='#10b981', alpha=0.8)

    ax1.set_xlabel('Tabla')
    ax1.set_ylabel('Tamaño (GB)')
    ax1.set_title('Tablas Grandes: Tamaño vs Espacio Recuperable', fontsize=12, fontweight='bold')
    ax1.set_xticks(x)
    ax1.set_xticklabels(short_labels, rotation=45, ha='right', fontsize=8)
    ax1.legend()
    ax1.grid(True, alpha=0.3, axis='y')

    ax2 = axes[1]
    total_size = purge_df['size_gb'].sum()
    total_reclaimable = purge_df['reclaimable_gb'].sum()
    remaining = total_size - total_reclaimable

    wedges, texts, autotexts = ax2.pie(
        [remaining, total_reclaimable],
        labels=['Datos a Retener', 'Datos Purgables'],
        autopct='%1.1f%%',
        colors=['#3b82f6', '#10b981'],
        startangle=90,
        explode=(0, 0.05)
    )
    ax2.set_title(f'Distribución de Datos\n(Total: {total_size:.1f} GB)', fontsize=12, fontweight='bold')

    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()


def create_benefits_chart(benefits, output_path):
    """Genera gráfico de beneficios."""
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))

    ax1 = axes[0]
    categories = ['Ahorro\nStorage', 'Prevención\nDowntime', 'Ahorro vs.\nEmergencia']
    values = [
        benefits['storage_savings']['annual_savings_usd'],
        benefits['avoided_downtime']['annual_savings_usd'],
        benefits['proactive_expansion']['savings_vs_emergency_usd']
    ]
    colors_bar = ['#10b981', '#3b82f6', '#8b5cf6']

    bars = ax1.bar(categories, values, color=colors_bar, alpha=0.85, width=0.6)
    for bar, val in zip(bars, values):
        ax1.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 1000,
                 f'${val:,.0f}', ha='center', va='bottom', fontweight='bold', fontsize=10)

    ax1.set_title('Beneficio Anual por Categoría (USD)', fontsize=13, fontweight='bold')
    ax1.set_ylabel('USD')
    ax1.grid(True, alpha=0.3, axis='y')
    ax1.spines['top'].set_visible(False)
    ax1.spines['right'].set_visible(False)

    ax2 = axes[1]
    perf_data = benefits['performance_improvement']
    metrics = ['Backup\nTime', 'Query\nPerformance', 'Maintenance\nWindow']
    improvements = [
        perf_data['backup_time_reduction_pct'],
        perf_data['query_improvement_pct'],
        perf_data['maintenance_window_reduction_min']
    ]
    units = ['% reducción', '% mejora', 'min reducción']

    colors_perf = ['#f59e0b', '#06b6d4', '#ec4899']
    bars2 = ax2.bar(metrics, improvements, color=colors_perf, alpha=0.85, width=0.6)
    for bar, val, unit in zip(bars2, improvements, units):
        ax2.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.5,
                 f'{val} {unit}', ha='center', va='bottom', fontsize=9, fontweight='bold')

    ax2.set_title('Mejoras de Performance', fontsize=13, fontweight='bold')
    ax2.set_ylabel('Valor')
    ax2.grid(True, alpha=0.3, axis='y')
    ax2.spines['top'].set_visible(False)
    ax2.spines['right'].set_visible(False)

    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()


def generate_dashboard(output_dir='output'):
    """Genera el dashboard completo de capacity planning."""
    print("=" * 70)
    print("  CAPACITY PLANNING - Generación de Dashboard")
    print("  Iniciativa de Gestión Proactiva de Capacidad")
    print("=" * 70)
    print()

    output_path = Path(output_dir)
    charts_path = output_path / 'charts'
    charts_path.mkdir(parents=True, exist_ok=True)

    print("[1/6] Generando datos históricos de crecimiento...")
    history_df = generate_tablespace_history(months=12)
    tablespace_df = generate_current_tablespace_status()
    tables_df = generate_large_tables()

    print("[2/6] Ejecutando análisis de capacity planning...")
    analyzer = CapacityAnalyzer(history_df, tablespace_df, tables_df)
    growth_rates = analyzer.calculate_growth_rates()
    projections = analyzer.project_growth(months_ahead=6)
    expansion_recs = analyzer.generate_expansion_recommendations()
    purge_candidates = analyzer.analyze_purge_candidates()
    benefits = analyzer.calculate_benefits()

    print("[3/6] Generando gráfico de histórico de crecimiento...")
    create_historical_growth_chart(history_df, charts_path / 'historical_growth.png')

    print("[4/6] Generando gráfico de proyecciones...")
    create_projection_chart(history_df, projections, charts_path / 'growth_projection.png')

    print("[5/6] Generando gráfico de análisis de purge...")
    create_purge_analysis_chart(purge_candidates, charts_path / 'purge_analysis.png')
    create_benefits_chart(benefits, charts_path / 'benefits_breakdown.png')

    print("[6/6] Generando dashboard HTML...")
    template_dir = Path(__file__).parent / 'templates'
    env = Environment(loader=FileSystemLoader(str(template_dir)))
    template = env.get_template('dashboard.html')

    critical_count = len(tablespace_df[tablespace_df['pct_used'] >= 90])
    total_space = tablespace_df['total_gb'].sum()
    total_used = tablespace_df['used_gb'].sum()

    class BenefitsProxy:
        def __init__(self, d):
            for k, v in d.items():
                if isinstance(v, dict):
                    setattr(self, k, type('obj', (object,), v)())
                else:
                    setattr(self, k, v)

    projection_rows = []
    for ts_name in projections['tablespace_name'].unique():
        ts_proj = projections[projections['tablespace_name'] == ts_name]
        proj_3m = ts_proj[ts_proj['projection_months'] == 3]
        proj_6m = ts_proj[ts_proj['projection_months'] == 6]
        if len(proj_6m) > 0:
            row_6m = proj_6m.iloc[0]
            projection_rows.append({
                'tablespace_name': ts_name,
                'current_used_gb': row_6m['current_used_gb'],
                'proj_3m_gb': proj_3m.iloc[0]['projected_used_gb'] if len(proj_3m) > 0 else 'N/A',
                'proj_6m_gb': row_6m['projected_used_gb'],
                'increment_6m_gb': row_6m['increment_gb'],
                'pct_6m': row_6m['projected_pct_used'],
                'risk_level': row_6m['risk_level'],
            })

    html_content = template.render(
        generation_date=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        next_update=(datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d'),
        critical_count=critical_count,
        total_space_gb=f"{total_space:,.0f}",
        total_used_gb=f"{total_used:,.0f}",
        total_pct_used=f"{(total_used/total_space*100):.1f}",
        total_reclaimable_gb=f"{purge_candidates['reclaimable_gb'].sum():.1f}",
        total_annual_benefit=f"{benefits['total_annual_benefit_usd']:,.0f}",
        growth_rates=growth_rates,
        projection_rows=projection_rows,
        expansion_recs=expansion_recs,
        purge_candidates=purge_candidates,
        benefits=BenefitsProxy(benefits),
    )

    dashboard_path = output_path / 'dashboard.html'
    with open(dashboard_path, 'w', encoding='utf-8') as f:
        f.write(html_content)

    print()
    print("=" * 70)
    print("  RESULTADOS DEL ANÁLISIS")
    print("=" * 70)
    print()
    print(f"  Tablespaces Críticos (>90% uso): {critical_count}")
    print(f"  Espacio Total Monitorizado: {total_space:,.0f} GB")
    print(f"  Espacio Utilizado: {total_used:,.0f} GB ({total_used/total_space*100:.1f}%)")
    print(f"  Espacio Recuperable (purge): {purge_candidates['reclaimable_gb'].sum():.1f} GB")
    print(f"  Beneficio Anual Estimado: ${benefits['total_annual_benefit_usd']:,.0f} USD")
    print()
    print("  ARCHIVOS GENERADOS:")
    print(f"    Dashboard: {dashboard_path.absolute()}")
    print(f"    Gráficos:  {charts_path.absolute()}/")
    print()
    print("  Abra dashboard.html en un navegador para ver el reporte completo.")
    print("=" * 70)

    return {
        'dashboard_path': str(dashboard_path.absolute()),
        'growth_rates': growth_rates,
        'projections': projections,
        'expansion_recs': expansion_recs,
        'purge_candidates': purge_candidates,
        'benefits': benefits
    }


def main():
    parser = argparse.ArgumentParser(description='Capacity Planning - Dashboard Generator')
    parser.add_argument('--output-dir', default='output',
                        help='Directorio de salida para el dashboard (default: output)')
    args = parser.parse_args()

    generate_dashboard(args.output_dir)


if __name__ == '__main__':
    main()
