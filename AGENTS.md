# AGENTS.md

## Cursor Cloud specific instructions

This repository contains a **Capacity Planning** initiative for Oracle database management. It's a Python application that generates analysis dashboards.

### Running the Application

```bash
pip install -r capacity_planning/requirements.txt
python3 -m capacity_planning --output-dir output
```

This generates an HTML dashboard at `output/dashboard.html` with charts in `output/charts/`.

### Key Notes
- Python 3.10+ required (environment has Python 3.12)
- Use `python3` (not `python`) as the command
- The application uses sample data by default for demonstration
- SQL scripts in `capacity_planning/sql/` are designed for Oracle 12c+ (reference only, no DB connection required)
- Output directory (`output/`) is gitignored
- No linter or test framework is currently configured
