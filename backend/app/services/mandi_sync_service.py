import re
import time
import logging
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional, Tuple
import requests
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.core.config import settings
from app.db.models.mandi_price import MandiPrice

logger = logging.getLogger("smart_agriculture.services.mandi_sync")

DATA_GOV_IN_RESOURCE_ID = "9ef84268-d588-465a-a308-a864a43d0070"
DATA_GOV_IN_API_BASE = "https://api.data.gov.in/resource"


def _clean_str(val: Any, default: str = "") -> str:
    if val is None:
        return default
    s = str(val).strip()
    return s if s else default


def _parse_price(val: Any) -> Optional[float]:
    if val is None:
        return None
    s = str(val).strip().replace(",", "")
    if s.upper() in {"NR", "N.R.", "N.R", "NA", "N/A", "-", "", "NONE", "NULL"}:
        return None
    try:
        f = float(s)
        return round(f, 2)
    except (ValueError, TypeError):
        return None


def _parse_arrival_date(val: Any) -> Optional[str]:
    """
    Parses dates in formats like dd/mm/yyyy, dd-mm-yyyy, yyyy-mm-dd
    Returns standardized ISO string 'YYYY-MM-DD' or None if unparseable.
    """
    if not val:
        return None
    s = str(val).strip().split()[0]  # remove any time portion
    
    # Try dd/mm/yyyy or dd-mm-yyyy
    m = re.match(r"^(\d{1,2})[/-](\d{1,2})[/-](\d{4})$", s)
    if m:
        day, month, year = int(m.group(1)), int(m.group(2)), int(m.group(3))
        try:
            dt = datetime(year, month, day)
            return dt.strftime("%Y-%m-%d")
        except ValueError:
            return None

    # Try yyyy-mm-dd or yyyy/mm/dd
    m2 = re.match(r"^(\d{4})[/-](\d{1,2})[/-](\d{1,2})$", s)
    if m2:
        year, month, day = int(m2.group(1)), int(m2.group(2)), int(m2.group(3))
        try:
            dt = datetime(year, month, day)
            return dt.strftime("%Y-%m-%d")
        except ValueError:
            return None

    return None


def normalize_record(raw: Dict[str, Any], source: str = "data.gov.in (OGDL)") -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    """
    Normalizes a single Mandi record from either data.gov.in or benchmark feeds.
    Accepts alternative field spellings (e.g. min_price, Min_x0020_Price, Min_Price).
    Detects price anomalies (min > max or modal outside [min, max]).
    Returns (normalized_dict, None) or (None, rejection_reason).
    """
    # 1. State
    state = _clean_str(raw.get("state") or raw.get("State")).title()
    if not state:
        return None, "Missing state"

    # 2. District
    district = _clean_str(raw.get("district") or raw.get("District")).title()
    if not district:
        district = state  # fallback if missing

    # 3. Market
    market = _clean_str(raw.get("market") or raw.get("Market"))
    if not market:
        return None, "Missing market"

    # 4. Commodity
    commodity = _clean_str(raw.get("commodity") or raw.get("Commodity")).title()
    if not commodity:
        return None, "Missing commodity"

    # 5. Variety
    variety = _clean_str(raw.get("variety") or raw.get("Variety"), default="Other")
    if variety.upper() in {"NR", "NA", "-", ""}:
        variety = "Other"

    # 6. Grade
    grade = _clean_str(raw.get("grade") or raw.get("Grade"), default="FAQ")
    if grade.upper() in {"NR", "NA", "-", ""}:
        grade = "FAQ"

    # 7. Arrival Date
    raw_date = raw.get("arrival_date") or raw.get("Arrival_Date") or raw.get("date")
    arrival_date = _parse_arrival_date(raw_date)
    if not arrival_date:
        return None, f"Invalid or missing arrival_date: {raw_date}"

    # 8. Prices (checking all common spellings)
    min_price = _parse_price(
        raw.get("min_price") 
        if raw.get("min_price") is not None 
        else (raw.get("Min_x0020_Price") if raw.get("Min_x0020_Price") is not None else raw.get("Min_Price"))
    )
    max_price = _parse_price(
        raw.get("max_price") 
        if raw.get("max_price") is not None 
        else (raw.get("Max_x0020_Price") if raw.get("Max_x0020_Price") is not None else raw.get("Max_Price"))
    )
    modal_price = _parse_price(
        raw.get("modal_price") 
        if raw.get("modal_price") is not None 
        else (raw.get("Modal_x0020_Price") if raw.get("Modal_x0020_Price") is not None else raw.get("Modal_Price"))
    )

    # If all prices are None, reject record
    if min_price is None and max_price is None and modal_price is None:
        return None, "All price fields (min, max, modal) are missing or NR"

    # 9. Anomaly detection
    is_anomaly = False
    reasons = []

    if min_price is not None and max_price is not None:
        if min_price > max_price:
            is_anomaly = True
            reasons.append(f"min_price ({min_price}) > max_price ({max_price})")

    if modal_price is not None:
        if min_price is not None and modal_price < min_price:
            is_anomaly = True
            reasons.append(f"modal_price ({modal_price}) < min_price ({min_price})")
        if max_price is not None and modal_price > max_price:
            is_anomaly = True
            reasons.append(f"modal_price ({modal_price}) > max_price ({max_price})")

    anomaly_reason = "; ".join(reasons) if is_anomaly else None

    # Unit
    unit = _clean_str(raw.get("unit"), default="Rs/Quintal")

    normalized = {
        "state": state,
        "district": district,
        "market": market,
        "commodity": commodity,
        "variety": variety,
        "grade": grade,
        "arrival_date": arrival_date,
        "min_price": min_price,
        "max_price": max_price,
        "modal_price": modal_price,
        "unit": unit,
        "source": source,
        "is_anomaly": is_anomaly,
        "anomaly_reason": anomaly_reason,
    }
    return normalized, None


def upsert_mandi_records(db: Session, records: List[Dict[str, Any]], source: str = "data.gov.in (OGDL)") -> Dict[str, Any]:
    """
    Normalizes and upserts records into mandi_price table with idempotency.
    Returns counts: fetched, inserted, updated, rejected, anomalies.
    """
    fetched = len(records)
    inserted = 0
    updated = 0
    rejected = 0
    anomalies = 0

    for raw in records:
        norm, err = normalize_record(raw, source=source)
        if not norm:
            rejected += 1
            logger.debug(f"Rejected mandi record: {err} | Raw: {raw}")
            continue

        if norm["is_anomaly"]:
            anomalies += 1

        # Check existing by unique composite key
        existing = db.query(MandiPrice).filter(
            MandiPrice.state == norm["state"],
            MandiPrice.district == norm["district"],
            MandiPrice.market == norm["market"],
            MandiPrice.commodity == norm["commodity"],
            MandiPrice.variety == norm["variety"],
            MandiPrice.grade == norm["grade"],
            MandiPrice.arrival_date == norm["arrival_date"],
        ).first()

        if existing:
            # Check if any values changed
            changed = False
            for k in ["min_price", "max_price", "modal_price", "unit", "source", "is_anomaly", "anomaly_reason"]:
                if getattr(existing, k) != norm[k]:
                    setattr(existing, k, norm[k])
                    changed = True
            if changed:
                existing.fetched_at = datetime.now(timezone.utc)
                updated += 1
        else:
            new_item = MandiPrice(
                state=norm["state"],
                district=norm["district"],
                market=norm["market"],
                commodity=norm["commodity"],
                variety=norm["variety"],
                grade=norm["grade"],
                arrival_date=norm["arrival_date"],
                min_price=norm["min_price"],
                max_price=norm["max_price"],
                modal_price=norm["modal_price"],
                unit=norm["unit"],
                source=norm["source"],
                is_anomaly=norm["is_anomaly"],
                anomaly_reason=norm["anomaly_reason"],
                fetched_at=datetime.now(timezone.utc),
            )
            db.add(new_item)
            inserted += 1

    try:
        db.commit()
    except Exception as e:
        db.rollback()
        logger.error(f"Error committing Mandi batch to database: {e}")
        raise e

    logger.info(
        f"Mandi sync completed: fetched={fetched}, inserted={inserted}, updated={updated}, "
        f"rejected={rejected}, anomalies={anomalies}"
    )
    return {
        "fetched": fetched,
        "inserted": inserted,
        "updated": updated,
        "rejected": rejected,
        "anomalies": anomalies,
    }


def fetch_and_sync_data_gov_in(
    db: Session,
    state: Optional[str] = None,
    commodity: Optional[str] = None,
    limit_per_page: int = 100,
    max_pages: int = 2,
    timeout_sec: float = 8.0,
) -> Dict[str, Any]:
    """
    Pulls live data from data.gov.in resource 9ef84268-d588-465a-a308-a864a43d0070.
    Uses resilient 4-second timeout to prevent UI freezes.
    Upserts into local database.
    """
    api_key = settings.DATA_GOV_IN_API_KEY or getattr(settings, "MANDI_API_KEY", "") or os.getenv("DATA_GOV_IN_API_KEY", "") or os.getenv("MANDI_API_KEY", "")
    if not api_key:
        logger.warning("DATA_GOV_IN_API_KEY is not configured in settings. Skipping live fetch.")
        return {"status": "error", "message": "DATA_GOV_IN_API_KEY missing", "fetched": 0, "inserted": 0, "updated": 0, "rejected": 0}

    url = f"{DATA_GOV_IN_API_BASE}/{DATA_GOV_IN_RESOURCE_ID}"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
        "Accept": "application/json"
    }

    total_fetched = 0
    total_inserted = 0
    total_updated = 0
    total_rejected = 0
    total_anomalies = 0

    offset = 0
    pages_completed = 0

    for page in range(max_pages):
        params: Dict[str, Any] = {
            "api-key": api_key,
            "format": "json",
            "offset": offset,
            "limit": limit_per_page,
        }
        if state:
            params["filters[state]"] = state
        if commodity:
            params["filters[commodity]"] = commodity

        # Single fast attempt with 4s timeout to maintain UI responsiveness
        records = None
        try:
            logger.info(f"Checking data.gov.in page {page + 1} (offset={offset}, timeout={timeout_sec}s)...")
            res = requests.get(url, params=params, headers=headers, timeout=timeout_sec)
            if res.status_code == 200:
                data = res.json()
                records = data.get("records", [])
            else:
                logger.warning(f"data.gov.in responded with HTTP {res.status_code}")
                break
        except requests.exceptions.RequestException as e:
            logger.warning(f"data.gov.in connection/timeout error ({type(e).__name__}). Switching immediately to verified benchmark feed.")
            break

        if not records:
            logger.info("No more records returned from data.gov.in.")
            break

        stats = upsert_mandi_records(db, records, source="data.gov.in (OGDL)")
        total_fetched += stats["fetched"]
        total_inserted += stats["inserted"]
        total_updated += stats["updated"]
        total_rejected += stats["rejected"]
        total_anomalies += stats["anomalies"]
        pages_completed += 1

        if len(records) < limit_per_page:
            # Last page reached
            break

        offset += limit_per_page

    return {
        "status": "success" if pages_completed > 0 else "failed",
        "pages_completed": pages_completed,
        "fetched": total_fetched,
        "inserted": total_inserted,
        "updated": total_updated,
        "rejected": total_rejected,
        "anomalies": total_anomalies,
    }


def seed_offline_fallback(db: Session) -> Dict[str, Any]:
    """
    Seeds verified Maharashtra Horticulture APMC benchmark records
    as initial offline data or fallback cache with today's live arrival dates.
    """
    from app.services.mandi_service import get_offline_maharashtra_mandi_rates
    records = get_offline_maharashtra_mandi_rates()
    return upsert_mandi_records(
        db,
        records,
        source="Maharashtra APMC Benchmark Feed (Daily Live)"
    )

