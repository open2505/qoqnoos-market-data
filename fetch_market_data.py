
import csv
import json
import time
import urllib.request
from datetime import datetime
from pathlib import Path

URL = (
    "https://cdn.tsetmc.com/api/ClosingPrice/GetMarketWatch"
    "?market=0&industrialGroup="
    "&paperTypes%5B0%5D=1&paperTypes%5B1%5D=2"
    "&paperTypes%5B2%5D=3&paperTypes%5B3%5D=4"
    "&paperTypes%5B4%5D=5&paperTypes%5B5%5D=6"
    "&paperTypes%5B6%5D=7&paperTypes%5B7%5D=8"
    "&paperTypes%5B8%5D=9"
    "&showTraded=false&withBestLimits=false"
    "&hEven=0&RefID=0"
)

HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Accept": "application/json",
    "Referer": "https://www.tsetmc.com/"
}


def fetch():
    last_error = None

    for attempt in range(3):
        try:
            request = urllib.request.Request(
                URL, headers=HEADERS
            )

            with urllib.request.urlopen(
                request, timeout=60
            ) as response:
                data = json.loads(
                    response.read().decode("utf-8-sig")
                )

            rows = data.get("marketwatch")

            if not isinstance(rows, list) or not rows:
                raise ValueError("فهرست نمادها خالی است")

            folder = Path("data")
            folder.mkdir(exist_ok=True)

            with open(
                folder / "market_raw.json",
                "w", encoding="utf-8"
            ) as f:
                json.dump(data, f, ensure_ascii=False)

            columns = list(dict.fromkeys(
                key for row in rows if isinstance(row, dict)
                for key in row.keys()
            ))

            if not columns:
                raise ValueError("ساختار اطلاعات معتبر نیست")

            with open(
                folder / "market_watch.csv",
                "w", newline="", encoding="utf-8-sig"
            ) as f:
                writer = csv.DictWriter(
                    f, fieldnames=columns
                )
                writer.writeheader()
                writer.writerows(rows)

            report = {
                "source": "TSETMC",
                "updated_at": datetime.now().isoformat(),
                "symbols_received": len(rows),
                "status": "success"
            }

            with open(
                folder / "status.json",
                "w", encoding="utf-8"
            ) as f:
                json.dump(
                    report, f, ensure_ascii=False, indent=2
                )

            print("SUCCESS: TSETMC data received")
            print("Symbols:", len(rows))
            print("Columns:", len(columns))
            return

        except Exception as error:
            last_error = error
            print("Attempt", attempt + 1, "failed:", error)
            if attempt < 2:
                time.sleep(5)

    raise RuntimeError(
        "TSETMC connection failed: " + str(last_error)
    )


if __name__ == "__main__":
    fetch()
