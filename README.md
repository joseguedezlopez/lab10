# Capacity Planning - Base de Datos Oracle

Iniciativa de gestión proactiva de capacidad para bases de datos Oracle. Genera análisis completo con proyecciones de crecimiento, recomendaciones de ampliación y dashboard de beneficios empresariales.

## Funcionalidades

1. **Histórico de Crecimiento** - Analiza el crecimiento de tablespaces en los últimos 12 meses
2. **Proyecciones (3 y 6 meses)** - Proyección basada en regresión lineal del histórico
3. **Ampliación de Tablespaces** - Propuestas de expansión para tablespaces críticos con DDL
4. **Análisis de Purge** - Identifica tablas grandes y propone estrategias de purga
5. **Dashboard de Beneficios** - Muestra el ROI de la gestión proactiva de capacidad

## Requisitos

- Python 3.10+
- Dependencias: `pandas`, `matplotlib`, `numpy`, `jinja2`

## Instalación

```bash
pip install -r capacity_planning/requirements.txt
```

## Uso

### Generar Dashboard (con datos de ejemplo)

```bash
python3 -m capacity_planning --output-dir output
```

Esto genera:
- `output/dashboard.html` - Dashboard interactivo completo
- `output/charts/` - Gráficos PNG de análisis

### Scripts SQL (para ejecución contra Oracle)

Los scripts SQL en `capacity_planning/sql/` están diseñados para ejecutarse directamente contra una base de datos Oracle 12c+:

| Script | Descripción |
|--------|-------------|
| `01_historical_growth.sql` | Histórico de crecimiento por tablespace |
| `02_growth_projection.sql` | Proyecciones usando regresión lineal |
| `03_tablespace_expansion.sql` | Recomendaciones de ampliación con DDL |
| `04_large_tables_purge.sql` | Análisis de tablas grandes y purge |

## Estructura del Proyecto

```
capacity_planning/
├── __init__.py
├── __main__.py
├── main.py              # Punto de entrada principal
├── analyzer.py          # Motor de análisis y proyecciones
├── requirements.txt     # Dependencias Python
├── data/
│   ├── __init__.py
│   └── sample_data.py   # Generador de datos de ejemplo
├── sql/
│   ├── 01_historical_growth.sql
│   ├── 02_growth_projection.sql
│   ├── 03_tablespace_expansion.sql
│   └── 04_large_tables_purge.sql
├── templates/
│   └── dashboard.html   # Template HTML del dashboard
└── static/              # Assets estáticos
```

## Conexión a Base de Datos Real

Para conectar a una base de datos Oracle real, configure las variables de entorno:

```bash
export ORACLE_DSN="host:port/service_name"
export ORACLE_USER="capacity_user"
export ORACLE_PASSWORD="your_password"
```

Y ejecute los scripts SQL desde `capacity_planning/sql/` usando SQL*Plus o similar.
