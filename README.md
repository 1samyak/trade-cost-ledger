# trade-cost-ledger

Recalculate execution costs using explicit synthetic per-fill fee schedules.

## Quick start

Python 3.10+; no third-party dependencies.

```bash
python tool.py example.json
python -m unittest discover -v
```

This repository includes a complete synthetic input fixture, so neither a broker
account nor market data access is needed. Decimal results are JSON strings to
retain their precision; counts and flags are ordinary JSON numbers/booleans.
The command exits 2 on malformed input. Import `analyze(payload)` to use it in
your own scripts.

## Input and interpretation

Define named schedules with unique charge labels. Each charge mode is `fixed` (once per fill), `per_unit` (quantity × rate), or `bps` (positive gross notional × rate/10000). Optional minimum/cap bound the charge; optional side is BUY, SELL or BOTH. Fills require id, currency, schedule, side, quantity > 0, price > 0 and optional multiplier > 0.

Gross = quantity × price × multiplier. Net cash = −gross−charges for BUY; +gross−charges for SELL. Totals stay separate by currency. Output has no jurisdiction-specific tax defaults, tiered thresholds, per-order allocation or FX conversion. No rounding is imposed; apply your broker's rounding and compute order-level charges separately where needed. Rates are synthetic and should not be described as official tariffs.

## Example output highlights

BUY: gross 1000; costs 0.70. SELL: gross 1040; costs 0.928.

All data is synthetic. This is an engineering/diagnostic utility rather than
a trading recommendation, execution system, or a promise of results. Check
your source data, timestamps, units, and fee assumptions before relying on it.

## License

MIT.
