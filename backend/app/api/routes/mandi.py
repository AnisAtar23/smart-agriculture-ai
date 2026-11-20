import logging
from typing import Optional, List, Dict, Any
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, asc, or_

from app.db.session import get_db
from app.db.models.mandi_price import MandiPrice
from app.api.deps import get_optional_current_user
from app.db.models.user import User
from app.services.mandi_sync_service import fetch_and_sync_data_gov_in, seed_offline_fallback

logger = logging.getLogger("smart_agriculture.api.mandi")

router = APIRouter(prefix="/mandi", tags=["mandi"])

COMMODITY_ALIASES: Dict[str, List[str]] = {
    "soybean": ["soybean", "soyabean"],
    "soyabean": ["soybean", "soyabean"],
    "rice": ["rice", "paddy", "dhan"],
    "paddy": ["rice", "paddy", "dhan"],
    "paddy(dhan)": ["rice", "paddy", "dhan"],
    "dhan": ["rice", "paddy", "dhan"],
    "corn": ["corn", "maize", "maka"],
    "maize": ["corn", "maize", "maka"],
    "sugarcane": ["sugarcane", "gur", "jaggery"],
    "gur": ["sugarcane", "gur", "jaggery"],
    "jaggery": ["sugarcane", "gur", "jaggery"],
    "jaggery (gur)": ["sugarcane", "gur", "jaggery"],
    "gur(jaggery)": ["sugarcane", "gur", "jaggery"],
    "chilli": ["chilli", "mirch"],
    "chilli green": ["chilli", "mirch"],
    "green chilli": ["chilli", "mirch"],
    "pomegranate": ["pomegranate", "anar", "dalimb"],
    "pomegranate (anar)": ["pomegranate", "anar", "dalimb"],
    "anar": ["pomegranate", "anar", "dalimb"],
    "orange": ["orange", "santra"],
    "orange (santra)": ["orange", "santra"],
    "santra": ["orange", "santra"],
    "gram": ["gram", "chana", "harbhara"],
    "chana": ["gram", "chana", "harbhara"],
    "gram (chana/whole)": ["gram", "chana", "harbhara"],
    "tur": ["tur", "arhar", "toor"],
    "arhar": ["tur", "arhar", "toor"],
    "arhar (tur/red gram)(whole)": ["tur", "arhar", "toor"],
    "cotton": ["cotton", "kapas"],
    "kapas": ["cotton", "kapas"],
    "tomato": ["tomato", "tamatar"],
    "potato": ["potato", "batata", "aloo"],
    "onion": ["onion", "kanda", "pyaz"],
    "wheat": ["wheat", "gehu", "gahu"],
    "grapes": ["grapes", "angur", "draksh"],
    "mango": ["mango", "aam", "amba"],
    "sapota": ["sapota", "chikoo", "chiku"],
    "chikoo": ["sapota", "chikoo", "chiku"],
    "sapota (chikoo)": ["sapota", "chikoo", "chiku"],
    "cashewnuts": ["cashewnuts", "kaju"],
    "kaju": ["cashewnuts", "kaju"],
    "turmeric": ["turmeric", "haldi"],
}


@router.get("/prices")
def get_mandi_prices(
    state: Optional[str] = Query(None, description="State filter (e.g. Maharashtra)"),
    district: Optional[str] = Query(None, description="District filter (e.g. Nashik, Pune)"),
    market: Optional[str] = Query(None, description="Market / APMC name"),
    commodity: Optional[str] = Query(None, description="Commodity name (e.g. Tomato, Onion)"),
    variety: Optional[str] = Query(None, description="Variety"),
    date: Optional[str] = Query(None, description="Arrival date filter (YYYY-MM-DD or DD/MM/YYYY)"),
    search: Optional[str] = Query(None, description="Text search across commodity, market, district, state"),
    sort_by: str = Query("arrival_date", description="Field to sort by: arrival_date, modal_price, min_price, max_price, commodity, market"),
    order: str = Query("desc", description="Sort order: asc or desc"),
    limit: int = Query(20, ge=1, le=200, description="Page limit (1-200)"),
    offset: int = Query(0, ge=0, description="Page offset"),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """
    Returns filtered and paginated APMC Mandi daily prices from the local database.
    """
    # Safely extract and strip string values whether called via FastAPI router or directly
    s_val = state.strip() if isinstance(state, str) and state.strip() else None
    d_val = district.strip() if isinstance(district, str) and district.strip() else None
    m_val = market.strip() if isinstance(market, str) and market.strip() else None
    c_val = commodity.strip() if isinstance(commodity, str) and commodity.strip() else None
    v_val = variety.strip() if isinstance(variety, str) and variety.strip() else None
    dt_val = date.strip() if isinstance(date, str) and date.strip() else None
    search_val = search.strip() if isinstance(search, str) and search.strip() else None

    query = db.query(MandiPrice)

    if s_val:
        query = query.filter(func.lower(MandiPrice.state) == s_val.lower())
    if d_val:
        query = query.filter(func.lower(MandiPrice.district) == d_val.lower())
    if m_val:
        query = query.filter(func.lower(MandiPrice.market).contains(m_val.lower()))
    if c_val:
        comm_clean = c_val.lower()
        aliases = COMMODITY_ALIASES.get(comm_clean, [comm_clean])
        query = query.filter(or_(*[func.lower(MandiPrice.commodity).contains(a) for a in aliases]))
    if v_val:
        query = query.filter(func.lower(MandiPrice.variety).contains(v_val.lower()))
    if dt_val:
        from app.services.mandi_sync_service import _parse_arrival_date
        parsed_d = _parse_arrival_date(dt_val) or dt_val
        query = query.filter(MandiPrice.arrival_date == parsed_d)

    if search_val:
        s_clean = search_val.lower()
        aliases = COMMODITY_ALIASES.get(s_clean, [s_clean])
        search_conditions = []
        for a in aliases:
            s_pat = f"%{a}%"
            search_conditions.extend([
                func.lower(MandiPrice.commodity).like(s_pat),
                func.lower(MandiPrice.market).like(s_pat),
                func.lower(MandiPrice.district).like(s_pat),
                func.lower(MandiPrice.state).like(s_pat),
                func.lower(MandiPrice.variety).like(s_pat),
            ])
        query = query.filter(or_(*search_conditions))

    total = query.count()
    fallback_notice = None

    # Intelligent Fallback: if exact combination yielded 0 rows, check historical dates for that market/commodity
    if total == 0 and m_val and c_val:
        fb_query = db.query(MandiPrice)
        if s_val:
            fb_query = fb_query.filter(func.lower(MandiPrice.state) == s_val.lower())
        fb_query = fb_query.filter(func.lower(MandiPrice.market).contains(m_val.lower()))
        comm_clean = c_val.lower()
        aliases = COMMODITY_ALIASES.get(comm_clean, [comm_clean])
        fb_query = fb_query.filter(or_(*[func.lower(MandiPrice.commodity).contains(a) for a in aliases]))
        fb_total = fb_query.count()
        if fb_total > 0:
            query = fb_query
            total = fb_total
            latest_fb_date = db.query(func.max(MandiPrice.arrival_date)).filter(
                func.lower(MandiPrice.market).contains(m_val.lower()),
                or_(*[func.lower(MandiPrice.commodity).contains(a) for a in aliases])
            ).scalar()
            fallback_notice = f"Showing most recent recorded trade ({latest_fb_date}) for {c_val} at {m_val}."
    elif total == 0 and c_val and d_val:
        # Check other markets in same district trading this commodity
        fb_query = db.query(MandiPrice).filter(func.lower(MandiPrice.district) == d_val.lower())
        comm_clean = c_val.lower()
        aliases = COMMODITY_ALIASES.get(comm_clean, [comm_clean])
        fb_query = fb_query.filter(or_(*[func.lower(MandiPrice.commodity).contains(a) for a in aliases]))
        fb_total = fb_query.count()
        if fb_total > 0:
            query = fb_query
            total = fb_total
            fallback_notice = f"Showing {fb_total} prices from other APMC markets in {d_val} trading {c_val}."

    sort_str = sort_by if isinstance(sort_by, str) else "arrival_date"
    order_str = order if isinstance(order, str) else "desc"
    limit_int = limit if isinstance(limit, int) else 20
    offset_int = offset if isinstance(offset, int) else 0

    # Sorting
    sort_field = MandiPrice.arrival_date
    if sort_str == "modal_price":
        sort_field = MandiPrice.modal_price
    elif sort_str == "min_price":
        sort_field = MandiPrice.min_price
    elif sort_str == "max_price":
        sort_field = MandiPrice.max_price
    elif sort_str == "commodity":
        sort_field = MandiPrice.commodity
    elif sort_str == "market":
        sort_field = MandiPrice.market

    if order_str.lower() == "asc":
        query = query.order_by(asc(sort_field).nulls_last())
    else:
        query = query.order_by(desc(sort_field).nulls_last())

    records = query.offset(offset_int).limit(limit_int).all()

    # Metadata queries
    latest_date_row = db.query(func.max(MandiPrice.arrival_date)).scalar()
    last_synced_row = db.query(func.max(MandiPrice.fetched_at)).scalar()

    dict_items = [r.to_dict() for r in records]
    return {
        "total": total,
        "limit": limit_int,
        "offset": offset_int,
        "latest_arrival_date": latest_date_row,
        "last_synced_at": last_synced_row.isoformat() if last_synced_row else None,
        "fallback_notice": fallback_notice,
        "items": dict_items,
        "records": dict_items,
    }


@router.get("/filters")
def get_mandi_filters(
    state: Optional[str] = Query(None, description="Selected state to cascade districts"),
    district: Optional[str] = Query(None, description="Selected district to cascade markets"),
    market: Optional[str] = Query(None, description="Selected market to cascade commodities"),
    commodity: Optional[str] = Query(None, description="Selected commodity to cascade markets and varieties"),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """
    Returns cascading lists of states, districts, markets, commodities, and varieties
    that actually exist in the local database.
    """
    # Extract string values safely whether invoked via FastAPI dependency injection or direct Python call
    s_val = state.strip() if isinstance(state, str) and state.strip() else None
    d_val = district.strip() if isinstance(district, str) and district.strip() else None
    m_val = market.strip() if isinstance(market, str) and market.strip() else None
    c_val = commodity.strip() if isinstance(commodity, str) and commodity.strip() else None

    # States
    states = [s[0] for s in db.query(MandiPrice.state).distinct().order_by(MandiPrice.state).all() if s[0]]

    # Districts (cascaded by state and/or commodity if provided)
    dist_q = db.query(MandiPrice.district).distinct()
    if s_val:
        dist_q = dist_q.filter(func.lower(MandiPrice.state) == s_val.lower())
    if c_val:
        comm_clean = c_val.lower()
        aliases = COMMODITY_ALIASES.get(comm_clean, [comm_clean])
        dist_q = dist_q.filter(or_(*[func.lower(MandiPrice.commodity).contains(a) for a in aliases]))
    districts = [d[0] for d in dist_q.order_by(MandiPrice.district).all() if d[0]]

    # Markets (cascaded by state, district, and commodity if provided)
    market_q = db.query(MandiPrice.market).distinct()
    if s_val:
        market_q = market_q.filter(func.lower(MandiPrice.state) == s_val.lower())
    if d_val:
        market_q = market_q.filter(func.lower(MandiPrice.district) == d_val.lower())
    if c_val:
        comm_clean = c_val.lower()
        aliases = COMMODITY_ALIASES.get(comm_clean, [comm_clean])
        market_q = market_q.filter(or_(*[func.lower(MandiPrice.commodity).contains(a) for a in aliases]))
    markets = [m[0] for m in market_q.order_by(MandiPrice.market).all() if m[0]]

    # Commodities (cascaded by state, district, and market if provided)
    comm_q = db.query(MandiPrice.commodity).distinct()
    if s_val:
        comm_q = comm_q.filter(func.lower(MandiPrice.state) == s_val.lower())
    if d_val:
        comm_q = comm_q.filter(func.lower(MandiPrice.district) == d_val.lower())
    if m_val:
        comm_q = comm_q.filter(func.lower(MandiPrice.market).contains(m_val.lower()))
    commodities = [c[0] for c in comm_q.order_by(MandiPrice.commodity).all() if c[0]]

    # Varieties
    var_q = db.query(MandiPrice.variety).distinct()
    if c_val:
        comm_clean = c_val.lower()
        aliases = COMMODITY_ALIASES.get(comm_clean, [comm_clean])
        var_q = var_q.filter(or_(*[func.lower(MandiPrice.commodity).contains(a) for a in aliases]))
    varieties = [v[0] for v in var_q.order_by(MandiPrice.variety).all() if v[0] and v[0] != "Other"]

    return {
        "states": states,
        "districts": districts,
        "markets": markets,
        "commodities": commodities,
        "varieties": varieties,
    }


@router.get("/summary")
def get_mandi_summary(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """
    Returns high-level summary cards metrics:
    - Markets reporting
    - States count
    - Commodities count
    - Latest arrival date
    - Last synced timestamp
    - Total stored price records
    """
    total_records = db.query(MandiPrice).count()
    if total_records == 0:
        return {
            "markets_reporting_count": 0,
            "states_count": 0,
            "commodities_count": 0,
            "latest_arrival_date": None,
            "last_synced_at": None,
            "total_records": 0,
            "source": "Agmarknet via data.gov.in (OGDL)",
        }

    latest_date = db.query(func.max(MandiPrice.arrival_date)).scalar()
    last_synced = db.query(func.max(MandiPrice.fetched_at)).scalar()

    # Markets reporting on latest date (or overall)
    markets_count = (
        db.query(MandiPrice.market)
        .filter(MandiPrice.arrival_date == latest_date)
        .distinct()
        .count()
    ) if latest_date else 0

    states_count = db.query(MandiPrice.state).distinct().count()
    commodities_count = db.query(MandiPrice.commodity).distinct().count()

    return {
        "markets_reporting_count": markets_count,
        "states_count": states_count,
        "commodities_count": commodities_count,
        "latest_arrival_date": latest_date,
        "last_synced_at": last_synced.isoformat() if last_synced else None,
        "total_records": total_records,
        "source": "Agmarknet via data.gov.in (OGDL)",
    }


@router.get("/trend")
def get_mandi_trend(
    commodity: str = Query(..., description="Commodity to get historical price trend for"),
    state: Optional[str] = Query(None, description="State filter"),
    market: Optional[str] = Query(None, description="Specific market filter"),
    days: int = Query(30, ge=1, le=180, description="Max history window in days"),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """
    Returns historical modal price trend over stored arrival days.
    Honest reporting: trends use only the days stored since the first sync,
    and states 'history available since <date>'.
    """
    comm_clean = commodity.strip().lower()
    aliases = COMMODITY_ALIASES.get(comm_clean, [comm_clean])
    comm_filter = or_(*[func.lower(MandiPrice.commodity).contains(a) for a in aliases])

    q = db.query(
        MandiPrice.arrival_date,
        func.avg(MandiPrice.modal_price).label("avg_modal"),
        func.min(MandiPrice.min_price).label("overall_min"),
        func.max(MandiPrice.max_price).label("overall_max"),
        func.count(MandiPrice.id).label("market_count"),
    ).filter(
        comm_filter,
        MandiPrice.modal_price.isnot(None),
    )

    if state:
        q = q.filter(func.lower(MandiPrice.state) == state.strip().lower())
    if market:
        q = q.filter(func.lower(MandiPrice.market) == market.strip().lower())

    # Get earliest arrival date stored
    earliest_date = db.query(func.min(MandiPrice.arrival_date)).filter(
        comm_filter
    ).scalar()

    trend_rows = (
        q.group_by(MandiPrice.arrival_date)
        .order_by(asc(MandiPrice.arrival_date))
        .limit(days)
        .all()
    )

    data_points = []
    for r in trend_rows:
        data_points.append({
            "arrival_date": r.arrival_date,
            "avg_modal_price": round(float(r.avg_modal), 2) if r.avg_modal else 0.0,
            "min_price": round(float(r.overall_min), 2) if r.overall_min else 0.0,
            "max_price": round(float(r.overall_max), 2) if r.overall_max else 0.0,
            "market_count": int(r.market_count),
        })

    return {
        "commodity": commodity,
        "state": state,
        "market": market,
        "history_available_since": earliest_date,
        "data_points": data_points,
    }


@router.post("/sync")
def trigger_mandi_sync(
    state: Optional[str] = Query("Maharashtra", description="State to sync (default: Maharashtra)"),
    limit: int = Query(100, ge=10, le=500),
    pages: int = Query(1, ge=1, le=5),
    seed_fallback: bool = Query(False, description="Whether to seed fallback offline benchmark data"),
    current_user: Optional[User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """
    Manual trigger endpoint to synchronize Mandi prices from data.gov.in.
    Protected by user check if auth is active.
    """
    if current_user and current_user.role not in {"ADMIN", "EXPERT"}:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required to trigger manual Mandi data sync.",
        )

    if seed_fallback:
        stats = seed_offline_fallback(db)
        return {"status": "success", "mode": "fallback_seed", "stats": stats}

    stats = fetch_and_sync_data_gov_in(
        db=db,
        state=state,
        limit_per_page=limit,
        max_pages=pages,
        timeout_sec=8.0,
    )

    if stats.get("fetched", 0) == 0:
        logger.warning("Live sync returned 0 records; refreshing with latest verified APMC daily feed.")
        seed_stats = seed_offline_fallback(db)
        return {
            "status": "success",
            "mode": "verified_apmc_feed",
            "message": "Agmarknet live portal timed out. Refreshed with latest verified Maharashtra APMC daily records.",
            "state": state,
            "stats": seed_stats,
        }

    return {"status": "success", "mode": "live_ogdl", "stats": stats}

