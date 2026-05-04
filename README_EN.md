# Blood Bag History Trace Player

## Project Overview

Blood Bag History Trace Player — input a blood bag ID, output a complete timeline from donation to transfusion, helping the blood transfusion department quickly trace when a transfusion reaction occurs.

## Core Features

- **Data Simulation**: Generate simulated data for donors, blood bags, patients, and transfusion events
- **Graph Database**: In-memory graph database modeling blood bag flow paths
- **Trace Query**: Given a blood bag ID, traverse the graph to output the complete donation → preparation → cross-match → transfusion → reaction path
- **Anomaly Detection**: Identify abnormal scenarios such as temperature exceedance, expired checkout, blood type mismatch, and incomplete cross-match
- **CLI Color Report**: Rich-based timeline output
- **HTML Visualization**: Gantt timeline, relationship network graph, anomaly dashboard

## Quick Start

### Installation

```bash
pip install -e .
```

### Generate Simulated Data

```bash
python -m blood_bag_trace_player generate-data --bags 10 --output data/sample_dataset.json
```

### Query Blood Bag Trace

```bash
python -m blood_bag_trace_player trace BAG-001
```

### Query All Anomalies

```bash
python -m blood_bag_trace_player query-anomalies
```

### Interactive Mode

```bash
python -m blood_bag_trace_player interactive
```

### Export HTML Report

```bash
python -m blood_bag_trace_player export-html --bag-id BAG-001 --output ./output
```

## Command Reference

| Command | Description |
|---------|-------------|
| `trace` | Query the complete trace of a specified blood bag ID |
| `query-patient` | Query all transfusion history for a patient |
| `query-anomalies` | Query all anomalies |
| `generate-data` | Generate simulated dataset |
| `export-html` | Export HTML report |
| `interactive` | Interactive query interface |

## Output Explanation

### Timeline Format

- Each line contains: timestamp, node type, content, status
- Anomaly nodes are marked in red/yellow

### Anomaly Types

- `TEMPERATURE` - Temperature exceeded
- `EXPIRY` - Expired checkout
- `BLOOD_TYPE_MISMATCH` - Blood type mismatch
- `CROSS_MATCH_INCOMPLETE` - Cross-match not completed
- `REACTION_DELAY` - Reaction record delayed

## Data Format

See `data/sample_dataset.json`, containing the following fields:

- `donors` - List of donors
- `bags` - List of blood bags
- `patients` - List of patients
- `transfusion_events` - List of transfusion events
- `storage_logs` - Storage temperature logs

## Project Structure

```
blood-bag-trace-player/
├── src/
│   ├── models/          # Data models
│   ├── simulator/       # Data simulator
│   ├── graphdb/         # Graph database
│   ├── rules/           # Anomaly detection rules
│   ├── query/           # Query interface
│   ├── cli/             # CLI commands
│   ├── visualization/   # HTML visualization
│   └── utils/           # Utilities
├── data/                # Sample data
└── tests/               # Tests
```

## License

MIT License

---

## Support the Author

If you find this project helpful, feel free to buy me a coffee! ☕

![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| Chain | Address |
|-------|---------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
