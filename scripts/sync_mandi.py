#!/usr/bin/env python3
"""
CLI script to sync Mandi commodity prices from data.gov.in (Agmarknet)
into the local database table `mandi_price`.

Usage:
    python scripts/sync_mandi.py --state Maharashtra --limit 100 --pages 3
    python scripts/sync_mandi.py --seed-fallback
    python scripts/sync_mandi.py --all
"""

import sys
import os
import argparse
import logging

# Ensure backend directory is in sys.path
backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend"))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from app.db.session import SessionLocal
from app.db.base import Base
from app.db.session import engine
import app.db.models  # ensure models are registered
from app.services.mandi_sync_service import fetch_and_sync_data_gov_in, seed_offline_fallback

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("sync_mandi")


def main():
    parser = argparse.ArgumentParser(description="Synchronize Mandi prices from data.gov.in into local DB")
    parser.add_argument("--state", type=str, default="Maharashtra", help="State filter (default: Maharashtra)")
    parser.add_argument("--commodity", type=str, default=None, help="Commodity filter")
    parser.add_argument("--limit", type=int, default=100, help="Records per API page (default: 100)")
    parser.add_argument("--pages", type=int, default=3, help="Max pages to fetch (default: 3)")
    parser.add_argument("--all", action="store_true", help="Fetch for all states (removes state filter)")
    parser.add_argument("--seed-fallback", action="store_true", help="Seed verified fallback benchmark data")

    args = parser.parse_args()

    # Ensure tables exist
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        if args.seed_fallback:
            logger.info("Seeding offline fallback benchmark records...")
            stats = seed_offline_fallback(db)
            logger.info(f"Fallback seeding result: {stats}")
            print(f"Fallback Sync Result: Fetched={stats['fetched']} Inserted={stats['inserted']} Updated={stats['updated']} Rejected={stats['rejected']}")
            return

        state_filter = None if args.all else args.state
        logger.info(f"Starting Mandi sync from data.gov.in (state={state_filter}, commodity={args.commodity}, limit={args.limit}, max_pages={args.pages})...")
        
        stats = fetch_and_sync_data_gov_in(
            db=db,
            state=state_filter,
            commodity=args.commodity,
            limit_per_page=args.limit,
            max_pages=args.pages,
            timeout_sec=55,
        )

        print(f"Sync Status: {stats.get('status')}")
        print(f"Pages Completed: {stats.get('pages_completed', 0)}")
        print(f"Fetched: {stats.get('fetched', 0)}")
        print(f"Inserted: {stats.get('inserted', 0)}")
        print(f"Updated: {stats.get('updated', 0)}")
        print(f"Rejected: {stats.get('rejected', 0)}")
        print(f"Anomalies Flagged: {stats.get('anomalies', 0)}")

        # If 0 records fetched (e.g. API was down or unreachable), offer fallback seeding
        if stats.get("fetched", 0) == 0:
            logger.warning("No records were fetched from API. Seeding fallback benchmark data to ensure availability...")
            fallback_stats = seed_offline_fallback(db)
            print(f"Seeded Fallback: Inserted={fallback_stats['inserted']}, Updated={fallback_stats['updated']}")

    finally:
        db.close()


if __name__ == "__main__":
    main()

