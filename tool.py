"""Recalculate execution costs using explicit synthetic per-fill fee schedules."""
import argparse
import json
from decimal import Decimal, InvalidOperation
from datetime import datetime, timezone


def dec(value, field, *, minimum=None, strict=False):
    if isinstance(value, bool) or not isinstance(value, (int, float, str, Decimal)):
        raise ValueError(f"{field}: expected decimal")
    try:
        n = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError(f"{field}: expected finite decimal") from None
    if not n.is_finite():
        raise ValueError(f"{field}: expected finite decimal")
    if minimum is not None and (n <= minimum if strict else n < minimum):
        raise ValueError(f"{field}: out of range")
    return n


def ts(value):
    try:
        d = datetime.fromisoformat(value[:-1] + "+00:00" if isinstance(value, str) and value.endswith("Z") else value)
        if d.tzinfo is None or d.utcoffset() is None:
            raise ValueError
        return d.astimezone(timezone.utc)
    except (TypeError, ValueError):
        raise ValueError("timestamp must be ISO-8601 with explicit timezone") from None


def side(value):
    if value not in ("BUY", "SELL"):
        raise ValueError("side must be BUY or SELL")
    return 1 if value == "BUY" else -1


def nonempty(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field}: expected nonempty string")
    return value

def analyze(payload):
    schedules = {}
    for s in payload["schedules"]:
        name = nonempty(s["name"], "schedule")
        if name in schedules:
            raise ValueError("duplicate schedule")
        rules = []
        seen = set()
        for r in s["charges"]:
            label = nonempty(r["label"], "label")
            if label in seen:
                raise ValueError("duplicate charge")
            seen.add(label)
            applies = r.get("side", "BOTH")
            if applies not in ("BUY", "SELL", "BOTH"):
                raise ValueError("invalid charge side")
            mode = r["mode"]
            if mode not in ("fixed", "per_unit", "bps"):
                raise ValueError("invalid charge mode")
            rate = dec(r["rate"], "rate", minimum=0)
            minimum = dec(r.get("minimum",0), "minimum", minimum=0)
            cap = dec(r["cap"],"cap",minimum=minimum) if "cap" in r else None
            rules.append((label,applies,mode,rate,minimum,cap))
        schedules[name] = rules
    totals = {}
    rows = []
    seen = set()
    for f in payload["fills"]:
        fid = nonempty(f["id"], "id")
        if fid in seen:
            raise ValueError("duplicate fill")
        seen.add(fid)
        direction = side(f["side"])
        q = dec(f["quantity"],"quantity",minimum=0,strict=True)
        p = dec(f["price"],"price",minimum=0,strict=True)
        multiplier = dec(f.get("multiplier",1),"multiplier",minimum=0,strict=True)
        gross = q*p*multiplier
        ccy = nonempty(f["currency"], "currency")
        breakdown = {}
        for label,applies,mode,rate,minimum,cap in schedules[f["schedule"]]:
            if applies not in ("BOTH",f["side"]):
                continue
            value = rate if mode=="fixed" else q*rate if mode=="per_unit" else gross*rate/10000
            value=max(value,minimum)
            if cap is not None: value=min(cap,value)
            breakdown[label]=value
        charge=sum(breakdown.values(), Decimal(0))
        net=-direction*gross-charge
        rows.append({"id":fid,"currency":ccy,"gross":gross,"charges":breakdown,
                     "cost":charge,"net_cash":net})
        agg=totals.setdefault(ccy,{"cost":Decimal(0),"gross_turnover":Decimal(0),"net_cash":Decimal(0)})
        agg["cost"]+=charge;agg["gross_turnover"]+=gross;agg["net_cash"]+=net
    return {"fills":rows,"totals_by_currency":totals}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="Path to a JSON input file")
    args = parser.parse_args()
    try:
        with open(args.input, encoding="utf-8") as f:
            payload = json.load(f, parse_float=Decimal)
        print(json.dumps(analyze(payload), indent=2, default=str, allow_nan=False))
    except (ValueError, TypeError, KeyError, OSError, ArithmeticError) as exc:
        parser.exit(2, f"error: {exc}\n")


if __name__ == "__main__":
    main()
