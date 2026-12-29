"""Fetch the October 2025 BTC option prints from Deribit's public history API."""
import csv
import gzip
import hashlib
import json
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode

HERE = Path(__file__).resolve().parent
TAPE = HERE / "data" / "trades.csv.gz"
URL = "https://history.deribit.com/api/v2/public/get_last_trades_by_currency_and_time"
START = int(datetime(2025, 10, 10, 12, tzinfo=timezone.utc).timestamp() * 1000)
MINUTE = 60_000
END = START + 18 * 60 * MINUTE
EXPECTED = "1d2eb0b1cf0ba74b7c9d833a2dbdf847ada0d0c89c6c5c0c6c99c10ec2c83c4c"
FIELDS = ("timestamp", "trade_id", "instrument_name", "index_price", "iv",
          "block_trade_id", "combo_id")


def page(start, end):
    query = urlencode(dict(currency="BTC", kind="option", count=1000, sorting="asc",
                           start_timestamp=start, end_timestamp=end - 1))
    body = subprocess.check_output([
        "curl", "--fail", "--silent", "--show-error", "--retry", "3",
        "--max-time", "30", "--compressed", f"{URL}?{query}"
    ])
    response = json.loads(body)
    if "error" in response:
        raise RuntimeError(response["error"])
    time.sleep(0.25)
    return response["result"]


def trades(start, end, request=page):
    """Yield each print once, including when a page splits a millisecond."""
    seen = set()
    while start < end:
        result = request(start, end)
        batch = result["trades"]
        times = [r["timestamp"] for r in batch]
        if times and (times != sorted(times) or times[0] < start or times[-1] >= end):
            raise ValueError("Out-of-order or out-of-window response")
        # The final millisecond might be partial. Request it again in full.
        if result["has_more"]:
            if not times or times[-1] == start:
                raise ValueError("Cannot advance safely through this page")
            start = times[-1]
            batch = [r for r in batch if r["timestamp"] < start]
        for row in sorted(batch, key=lambda r: (r["timestamp"], r["trade_id"])):
            if row["trade_id"] in seen:
                raise ValueError("Repeated trade ID")
            seen.add(row["trade_id"])
            yield row
        if not result["has_more"]:
            return


def digest(path):
    with gzip.open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def download():
    TAPE.parent.mkdir(exist_ok=True)
    tmp = TAPE.with_suffix(".part")
    count = 0
    with gzip.open(tmp, "wt", newline="") as f:
        writer = csv.DictWriter(f, FIELDS, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        for row in trades(START, END):
            writer.writerow(row)
            count += 1
            if count % 10000 == 0:
                print(f"{count:,} trades", flush=True)
    if not count:
        raise ValueError("Empty archive response")
    print(f"{count:,} trades, uncompressed SHA-256 {digest(tmp)}")
    if digest(tmp) != EXPECTED:
        raise ValueError(f"Archive changed. Inspect {tmp} before replacing the sample.")
    tmp.replace(TAPE)


if __name__ == "__main__":
    download()
