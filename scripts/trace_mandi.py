import os
import sys
import json
import sqlite3
import requests
from pathlib import Path

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))
from app.core.config import settings
DB_PATH = "smart_agriculture_dev.db"

def run_mandi_trace():
    print("=" * 80)
    print("PHASE 0 TRACE: MANDI 'NO DATA' REPRODUCTIONS & COVERAGE")
    print("=" * 80)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # 1. Database Real Coverage Stats
    cursor.execute("SELECT count(*) FROM mandi_price")
    total_records = cursor.fetchone()[0]

    cursor.execute("SELECT count(DISTINCT state) FROM mandi_price")
    states_count = cursor.fetchone()[0]

    cursor.execute("SELECT count(DISTINCT district) FROM mandi_price")
    districts_count = cursor.fetchone()[0]

    cursor.execute("SELECT count(DISTINCT market) FROM mandi_price")
    markets_count = cursor.fetchone()[0]

    cursor.execute("SELECT count(DISTINCT commodity) FROM mandi_price")
    commodities_count = cursor.fetchone()[0]

    cursor.execute("SELECT min(arrival_date), max(arrival_date) FROM mandi_price")
    min_date, max_date = cursor.fetchone()

    cursor.execute("SELECT count(DISTINCT market || ' | ' || commodity) FROM mandi_price WHERE arrival_date = ?", (max_date,))
    latest_pairs_count = cursor.fetchone()[0]

    print(f"Database Stats:")
    print(f"  Total records in DB: {total_records}")
    print(f"  States: {states_count}")
    print(f"  Districts: {districts_count}")
    print(f"  Markets: {markets_count}")
    print(f"  Commodities: {commodities_count}")
    print(f"  Date range stored: {min_date} to {max_date}")
    print(f"  Unique (market, commodity) pairs on latest date ({max_date}): {latest_pairs_count}\n")

    # 2. Reproduce 5 "No Data" Cases
    test_cases = [
        {
            "id": 1,
            "title": "Spelling Variant Mismatch ('Soybean' vs DB 'Soyabean')",
            "commodity": "Soybean",
            "market": "Latur",
            "date": None,
            "sql": "SELECT * FROM mandi_price WHERE commodity = 'Soybean' AND market LIKE '%Latur%'",
            "cause": "Exact string equality without canonical spelling normalization. Agmarknet indexes 'Soyabean', but user inputs/selects 'Soybean'."
        },
        {
            "id": 2,
            "title": "Common Name vs Agmarknet Taxonomy ('Corn' vs DB 'Maize')",
            "commodity": "Corn",
            "market": "Jamner(Neri)",
            "date": None,
            "sql": "SELECT * FROM mandi_price WHERE commodity = 'Corn' AND market LIKE '%Jamner%'",
            "cause": "Crop taxonomy alias missing in raw SQL queries. Agmarknet stores 'Maize', frontend/farmer searches 'Corn'."
        },
        {
            "id": 3,
            "title": "Non-Cascading Filter (Selecting Market that does not trade Commodity)",
            "commodity": "Bengal Gram(Gram)(Whole)",
            "market": "Mumbai- Fruit Market",
            "date": None,
            "sql": "SELECT * FROM mandi_price WHERE commodity = 'Bengal Gram(Gram)(Whole)' AND market = 'Mumbai- Fruit Market'",
            "cause": "Filter dropdowns populate all commodities in Maharashtra instead of cascading to only those sold at the chosen APMC."
        },
        {
            "id": 4,
            "title": "Rigid Date Filter Forcing 'Today' on Markets with Alternate Reporting Cycles",
            "commodity": "Onion",
            "market": "Lasalgaon",
            "date": "2026-11-18",
            "sql": "SELECT * FROM mandi_price WHERE commodity = 'Onion' AND market LIKE '%Lasalgaon%' AND arrival_date = '2026-11-18'",
            "cause": "Filtering strictly on arrival_date = :today returns 0 rows whenever APMC publishes weekly/tri-weekly or hasn't filed today's bulletin yet."
        },
        {
            "id": 5,
            "title": "Trailing Whitespace & Exact Case Filtering",
            "commodity": "Tomato ",
            "market": "Pune(Pimpri)",
            "date": None,
            "sql": "SELECT * FROM mandi_price WHERE commodity = 'Tomato ' AND market = 'Pune(Pimpri)'",
            "cause": "Whitespace in query parameter ('Tomato ') fails equality against trimmed DB column without strip() / trim() normalization."
        }
    ]

    reproduced_cases = []
    for tc in test_cases:
        cursor.execute(tc["sql"])
        rows = cursor.fetchall()
        print(f"Case {tc['id']}: {tc['title']}")
        print(f"  SQL: {tc['sql']}")
        print(f"  Rows returned: {len(rows)}")
        print(f"  Root Cause: {tc['cause']}\n")

        # Check alternative query that would succeed
        alt_sql = tc["sql"]
        if tc["id"] == 1:
            alt_sql = "SELECT * FROM mandi_price WHERE (lower(commodity) LIKE '%soya%' OR lower(commodity) LIKE '%soybean%') AND market LIKE '%Latur%'"
        elif tc["id"] == 2:
            alt_sql = "SELECT * FROM mandi_price WHERE (lower(commodity) LIKE '%corn%' OR lower(commodity) LIKE '%maize%') AND market LIKE '%Jamner%'"
        elif tc["id"] == 4:
            alt_sql = "SELECT * FROM mandi_price WHERE lower(commodity) LIKE '%onion%' AND market LIKE '%Lasalgaon%' ORDER BY arrival_date DESC LIMIT 1"
        elif tc["id"] == 5:
            alt_sql = "SELECT * FROM mandi_price WHERE trim(lower(commodity)) = 'tomato' AND market = 'Pune(Pimpri)'"

        cursor.execute(alt_sql)
        alt_rows = cursor.fetchall()
        print(f"  [Verified Fix] {alt_sql} -> returns {len(alt_rows)} row(s)\n")

        reproduced_cases.append({
            "id": tc["id"],
            "title": tc["title"],
            "commodity": tc["commodity"],
            "market": tc["market"],
            "date": tc["date"],
            "sql": tc["sql"],
            "rows_count": len(rows),
            "cause": tc["cause"],
            "fix_sql": alt_sql,
            "fix_rows_count": len(alt_rows),
        })

    # 3. Check data.gov.in API full dataset coverage
    api_key = os.getenv("DATA_GOV_IN_API_KEY", "")
    if not api_key:
        from app.core.config import settings
        api_key = settings.DATA_GOV_IN_API_KEY or settings.MANDI_API_KEY

    print("Querying data.gov.in API for dataset comparison...")
    api_stats = {}
    if api_key:
        try:
            url = f"https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070"
            params = {
                "api-key": api_key,
                "format": "json",
                "limit": 1,
            }
            res = requests.get(url, params=params, headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
            if res.status_code == 200:
                data = res.json()
                api_total = data.get("total", 0)
                api_stats = {
                    "api_status": 200,
                    "total_records_published_nationally": api_total,
                    "records_stored_in_local_db": total_records,
                    "coverage_percentage": round((total_records / max(api_total, 1)) * 100, 2),
                }
                print(f"  data.gov.in Total Records Published: {api_total:,}")
                print(f"  Local DB Records: {total_records} ({api_stats['coverage_percentage']}% of national feed)")
            else:
                api_stats = {"api_status": res.status_code, "error": res.text[:200]}
                print(f"  data.gov.in API returned {res.status_code}")
        except Exception as e:
            api_stats = {"api_status": "error", "error": str(e)}
            print(f"  data.gov.in API query error: {e}")
    else:
        print("  data.gov.in API key not found in environment.")

    out = {
        "db_stats": {
            "total_records": total_records,
            "states_count": states_count,
            "districts_count": districts_count,
            "markets_count": markets_count,
            "commodities_count": commodities_count,
            "min_date": min_date,
            "max_date": max_date,
            "latest_pairs_count": latest_pairs_count,
        },
        "reproduced_cases": reproduced_cases,
        "api_comparison": api_stats,
    }

    with open("docs/fix/trace_mandi_data.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print("Saved Mandi trace to docs/fix/trace_mandi_data.json")

if __name__ == "__main__":
    run_mandi_trace()
