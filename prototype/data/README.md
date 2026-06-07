# Data Architecture

## Medallion Layers

```
data/
├── bronze/     # Raw data - exactly as pasted/received
├── silver/     # Parsed & cleaned - structured records
└── gold/       # Aggregated - athletes, anchors, standings
```

### Bronze (Raw)
- Tab-separated text files as screen-grabbed
- One file per race per category
- Naming: `{event}_{year}_{discipline}_{distance}.tsv`
- No processing, preserves original exactly

### Silver (Processed)
- JSON files with parsed records
- Athlete matching applied
- Split times parsed
- Naming: `{event}_{year}_{discipline}_{distance}.json`

### Gold (Aggregated)
- `athletes.json` - Deduplicated athlete records with aliases
- `anchors.json` - Anchor ratings by discipline
- `races.json` - Race metadata
- `standings_{season}_{discipline}.json` - League tables

## File Naming Convention

```
{venue}_{year}_{discipline}_{distance}.tsv

Examples:
- northumberland_2025_duathlon_sprint.tsv
- northumberland_2025_duathlon_standard.tsv
- ellerton_2025_triathlon_sprint.tsv
- ellerton_2025_triathlon_standard.tsv
- woodhorn_2025_triathlon_sprint.tsv
```

## Adding New Data

1. Paste raw results into `bronze/{filename}.tsv`
2. Run `python process_bronze.py` to parse into silver
3. Run `python build_gold.py` to aggregate and score
