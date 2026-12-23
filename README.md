# Trade Cost Ledger

When a broker's fee estimate doesn't match the actual cash movement, it helps to break the charges down by fill instead of comparing a single net number. This ledger applies caller-supplied fee rules and keeps totals separate by currency.

Run the synthetic fee schedule with Python 3.10+:

```sh
python tool.py example.json
```

The example is a buy for 1,000 and a sell for 1,040 USD. The buy incurs 0.70 in charges; the sell incurs 0.928. Together they produce 38.372 in net cash, before any adjustment not included in that schedule. The JSON result lists the charge labels and amounts for each fill and the totals by currency.

## Set the fee schedule

Each schedule has a name and uniquely named charges. Choose the charge mode:

| Mode | Base |
| --- | --- |
| `fixed` | One fee per fill |
| `per_unit` | Quantity × rate |
| `bps` | Gross notional × rate / 10,000 |

Each rule may have a minimum, cap and side (`BUY`, `SELL` or `BOTH`). Fills need a unique ID, currency, schedule, side, positive quantity and price, with an optional positive multiplier. Gross notional is quantity × price × multiplier. Buy net cash is negative gross minus fees; sell net cash is positive gross minus fees.

The example values are made up. There are no country-specific tax tariffs, tiered fees, order-level allocations, rounding or FX conversion. Apply your broker's rules before comparing the output with statements. This is a calculation aid, not a broker connection.

Use `analyze(payload)` from Python or parse the command's JSON; decimal amounts are strings. Invalid input exits 2; a completed calculation exits 0.

## Test the calculator

```sh
python -m unittest discover -v
```

No dependencies. [MIT license](LICENSE).
