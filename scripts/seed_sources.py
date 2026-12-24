import sys
import yaml
from datetime import datetime

sys.path.insert(0, 'backend')
from app.db.session import SessionLocal
from app.db.models.treatment_knowledge import Source

def seed_sources():
    with open('data/source_registry.yaml', 'r', encoding='utf-8') as f:
        data = yaml.safe_load(f)

    db = SessionLocal()
    sources = data.get('sources', [])
    count = 0
    for s in sources:
        existing = db.query(Source).filter(Source.id == s['id']).first()
        if not existing:
            src = Source(
                id=s['id'],
                name=s.get('title', s['id']),
                short_name=s.get('short_name'),
                publisher=s.get('publisher', 'Official Government Agency'),
                url=s.get('official_url', ''),
                asof_date=str(s.get('as_on_date', '')),
                license=s.get('license', 'GODL-India'),
                hash=s.get('sha256', ''),
                downloaded_on=datetime.utcnow(),
                total_pages=s.get('total_pages'),
                raw_file_location=s.get('raw_file_location')
            )
            db.add(src)
            count += 1
        else:
            # Update fields if needed
            existing.name = s.get('title', existing.name)
            existing.hash = s.get('sha256', existing.hash)
            existing.raw_file_location = s.get('raw_file_location', existing.raw_file_location)

    db.commit()
    total = db.query(Source).count()
    print(f"Successfully seeded/verified {count} new sources. Total in Source table: {total}")
    db.close()

if __name__ == "__main__":
    seed_sources()

