"""Reconstruct the 10 October sell-off from transaction IVs. All clocks are UTC."""
import csv
import gzip
import json
import math
from collections import defaultdict
from datetime import datetime, timezone
from statistics import median

from fetch import END, EXPECTED, HERE, MINUTE, START, TAPE, digest, download

RESULTS = HERE / "results"
BASE_END = START + 120 * MINUTE
EXPIRIES = {
    "11OCT25": (10, 11), "17OCT25": (10, 17),
    "31OCT25": (10, 31), "26DEC25": (12, 26),
}
BUCKETS = ("put", "atm", "call")


def utc(ms):
    return datetime.fromtimestamp(ms / 1000, timezone.utc).strftime("%Y-%m-%d %H:%M")


def bucket(strike, index, side, width):
    """Use spot-relative strike distance, measured at the time of each print."""
    distance = (strike - index) / index
    if abs(distance) <= width:
        return "atm"
    if -0.10 <= distance < -0.03 and side == "P":
        return "put"
    if 0.03 < distance <= 0.10 and side == "C":
        return "call"
    return None


def estimate(prints, minimum, equal_contracts):
    if len(prints) < minimum:
        return None
    if equal_contracts:
        groups = defaultdict(list)
        for name, iv in prints:
            groups[name].append(iv)
        return median(median(values) for values in groups.values())
    return median(iv for _, iv in prints)


def variance_change(expiry, close, iv, base):
    """Change in total variance at constant remaining time, in squared percent."""
    expiration = datetime(2025, *EXPIRIES[expiry], 8, tzinfo=timezone.utc)
    years = (expiration.timestamp() - close / 1000) / (365 * 86400)
    return years * (iv**2 - base**2)


def panel(rows, minutes=15, width=0.03, equal_contracts=False):
    step = minutes * MINUTE
    indexes = defaultdict(list)
    cells = defaultdict(list)
    reference = defaultdict(list)
    for row in rows:
        t = int(row["timestamp"])
        if not START <= t < END:
            raise ValueError("Trade outside study window")
        close = START + ((t - START) // step + 1) * step
        index = float(row["index_price"])
        if not math.isfinite(index) or index <= 0:
            raise ValueError("Bad index price")
        indexes[close].append(index)
        if row["block_trade_id"] or row["combo_id"]:
            continue
        name = row["instrument_name"]
        _, expiry, strike, side = name.split("-")
        iv = float(row["iv"] or 0)
        if expiry not in EXPIRIES or not math.isfinite(iv) or iv <= 0:
            continue
        group = bucket(float(strike), index, side, width)
        if group:
            cells[close, expiry, group].append((name, iv))
            if t < BASE_END:
                reference[expiry, group].append((name, iv))

    for close in range(START + step, END + 1, step):
        prices = indexes[close]
        for expiry in EXPIRIES:
            for group in BUCKETS:
                prints = cells[close, expiry, group]
                baseline = reference[expiry, group] if close >= BASE_END else []
                base = estimate(baseline, 10, equal_contracts)
                iv = estimate(prints, 5, equal_contracts)
                change = variance = None
                if close > BASE_END and base is not None and iv is not None:
                    change = iv - base
                    variance = variance_change(expiry, close, iv, base)
                yield dict(end_utc=utc(close), expiry=expiry, bucket=group,
                           index_median=median(prices) if prices else None,
                           index_low=min(prices, default=None), n=len(prints),
                           contracts=len({name for name, _ in prints}), iv=iv,
                           base_n=len(baseline), base_iv=base, change_pp=change,
                           variance_pct2=variance)


def summarize(frame, specification):
    trough = min((r for r in frame if r["index_low"] is not None),
                 key=lambda r: r["index_low"])["end_utc"]
    for expiry in EXPIRIES:
        for group in BUCKETS:
            series = [r for r in frame if r["expiry"] == expiry and r["bucket"] == group]
            event = next(r for r in series if r["end_utc"] == trough)
            valid = [r for r in series if r["change_pp"] is not None]
            peak = max(valid, key=lambda r: r["change_pp"], default={})
            first = next((r["end_utc"] for r in valid if r["change_pp"] >= 10), None)
            yield dict(specification=specification, expiry=expiry, bucket=group,
                       base_n=event["base_n"], base_iv=event["base_iv"],
                       trough_end_utc=trough, trough_n=event["n"], trough_iv=event["iv"],
                       trough_change_pp=event["change_pp"], trough_pct2=event["variance_pct2"],
                       first_10pp_utc=first, peak_end_utc=peak.get("end_utc"),
                       peak_change_pp=peak.get("change_pp"), final_change_pp=series[-1]["change_pp"],
                       usable_changes=len(valid), post_bins=sum(r["end_utc"] > utc(BASE_END) for r in series))


def spreads(frame):
    """Compare contemporaneous observations only. Keep unsupported pairs blank."""
    by_time = defaultdict(dict)
    for r in frame:
        by_time[r["end_utc"]][r["expiry"], r["bucket"]] = r["change_pp"]
    for clock, changes in by_time.items():
        def difference(a, b):
            left, right = changes[a], changes[b]
            return None if left is None or right is None else left - right

        yield dict(end_utc=clock,
                   front_minus_dec_pp=difference(("11OCT25", "atm"), ("26DEC25", "atm")),
                   **{e + "_put_minus_call_pp": difference((e, "put"), (e, "call"))
                      for e in EXPIRIES})


def write_csv(name, rows):
    with (RESULTS / name).open("w", newline="") as f:
        writer = csv.DictWriter(f, rows[0], lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: round(v, 6) if isinstance(v, float) else v for k, v in row.items()})


def render(frame):
    template = (HERE / "player.html").read_text()
    data = json.dumps(frame, allow_nan=False, separators=(",", ":"))
    (RESULTS / "replay.html").write_text(template.replace("/*DATA*/[]", data))


def main():
    if not TAPE.exists():
        download()
    if digest(TAPE) != EXPECTED:
        raise ValueError("Trade archive differs from the study sample. Inspect before proceeding.")
    with gzip.open(TAPE, "rt") as f:
        rows = list(csv.DictReader(f))
    RESULTS.mkdir(exist_ok=True)
    frame = list(panel(rows))
    write_csv("replay.csv", frame)
    write_csv("spreads.csv", list(spreads(frame)))
    summary = list(summarize(frame, "main"))
    for label, options in [("30min", dict(minutes=30)), ("narrow", dict(width=0.015)),
                           ("by_contract", dict(equal_contracts=True))]:
        summary.extend(summarize(list(panel(rows, **options)), label))
    write_csv("summary.csv", summary)
    render(frame)
    print(f"{len(rows):,} trades, {len(frame)} cells. See {RESULTS}")


if __name__ == "__main__":
    main()
