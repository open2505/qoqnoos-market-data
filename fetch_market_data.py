
import csv
import json
import urllib.request
from datetime import datetime
from pathlib import Path

# منبع اطلاعات دیده‌بان بازار بورس
URL = (
    "https://old.tsetmc.com/tsev2/data/"
    "MarketWatchInit.aspx?h=0&r=0"
)

HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Accept": "*/*",
    "Referer": "https://www.tsetmc.com/"
}

COLUMNS = [
    "ins_code", "isin", "symbol", "name", "last_time",
    "first_price", "closing_price", "last_price",
    "trade_count", "volume", "value", "min_price",
    "max_price", "yesterday_price", "eps", "buy_volume",
    "visit_count", "market_flow", "industry_code",
    "max_allowed", "min_allowed", "share_count",
    "yesterday_value", "pre_transaction", "buy_option",
    "group_value"
]


def fetch_market_data():
    request = urllib.request.Request(URL, headers=HEADERS)

    with urllib.request.urlopen(request, timeout=30) as response:
        raw = response.read().decode("utf-8-sig")

    parts = raw.split("@")

    if len(parts) != 5:
        raise ValueError("ساختار پاسخ TSETMC معتبر نیست")

    market_state = parts[1]
    price_rows = parts[2]
    rows = []

    for line in price_rows.strip(";").split(";"):
        if not line:
            continue

        fields = line.split(",")

        if len(fields) != 26:
            continue

        rows.append(dict(zip(COLUMNS, fields)))

    if not rows:
        raise ValueError("هیچ نمادی از بازار دریافت نشد")

    output = Path("data")
    output.mkdir(exist_ok=True)

    with open(
        output / "market_watch.csv",
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:
        writer = csv.DictWriter(file, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    report = {
        "source": "TSETMC",
        "updated_at": datetime.now().isoformat(),
        "symbols_received": len(rows),
        "market_state": market_state,
        "status": "success"
    }

    with open(
        output / "status.json",
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(report, file, ensure_ascii=False, indent=2)

    print("دریافت اطلاعات با موفقیت انجام شد")
    print("تعداد نمادها:", len(rows))


if __name__ == "__main__":
    try:
        fetch_market_data()
    except Exception as error:
        print("خطا در دریافت اطلاعات:", error)
        raise
