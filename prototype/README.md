# Scoring Engine Prototype

Python implementation of the fantasy triathlon scoring system.

## Quick Start

```bash
cd prototype

# Process new race results (TSV → silver JSON)
python3 process_bronze.py

# Generate standings (silver → gold + standings)
python3 build_gold.py

# View standings in browser
python3 -m http.server 8000
# Open http://localhost:8000/standings.html
```

## Files

| File | Purpose |
|------|---------|
| `process_bronze.py` | Parse timing company exports into silver layer |
| `build_gold.py` | Score results, resolve identities, generate standings |
| `standings.html` | Interactive league table viewer |

## Data

```
data/
├── bronze/   # Raw TSV files from timing companies
├── silver/   # Parsed JSON per race
└── gold/     # Aggregated: athletes, races, results, standings
```

## Documentation

- **How to use:** [[themes/data-pipeline]]
- **Technical spec:** [[implementation/gold-layer-design]]
- **Scoring analysis:** [[concepts/field-strength-analysis]]
- **Project status:** [[_meta/research-backlog]]

## Requirements

- Python 3.10+
- No external dependencies (stdlib only)
