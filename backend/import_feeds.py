"""Import approved partner feeds into LOADORA's PostgreSQL database."""
import argparse
import json
import logging
import os
import re
import time
from urllib.parse import urlsplit

import httpx
from pydantic import Field
from sqlalchemy.dialects.postgresql import insert

from app.database import SessionLocal
from app.geography import get_coordinates, validate_district
from app.models import ImportReceipt, Load, User
from app.schemas.load import LoadCreate


logger = logging.getLogger(__name__)
MAX_FEED_BYTES = 2 * 1024 * 1024


class FeedListing(LoadCreate):
    external_id: str = Field(min_length=1, max_length=120)
    title: str = Field(min_length=1, max_length=200)
    weight: float = Field(gt=0, allow_inf_nan=False)
    price: float | None = Field(default=None, ge=0, allow_inf_nan=False)


def fetch_feed(url):
    parsed = urlsplit(url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Feed URL must use HTTPS")
    payload = bytearray()
    with httpx.stream("GET", url, timeout=15, follow_redirects=False) as response:
        response.raise_for_status()
        for chunk in response.iter_bytes():
            payload.extend(chunk)
            if len(payload) > MAX_FEED_BYTES:
                raise ValueError("Feed is too large")
    rows = json.loads(payload)
    if not isinstance(rows, list) or len(rows) > 1000:
        raise ValueError("Feed must contain a JSON array of at most 1,000 listings")
    return [FeedListing.model_validate(row) for row in rows]


def import_listings(source, owner_id, listings):
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,39}", source):
        raise ValueError("Invalid source identifier")
    count = 0
    with SessionLocal.begin() as db:
        owner = db.get(User, owner_id)
        if not owner or not owner.is_active or owner.role not in ("company", "admin"):
            raise ValueError("An active company or administrator must own the feed")
        for listing in listings:
            get_coordinates(listing.from_city, None)
            get_coordinates(listing.to_city, None)
            validate_district(listing.from_city, listing.from_district)
            validate_district(listing.to_city, listing.to_district)
            if listing.delivery_date and listing.delivery_date < listing.loading_date:
                raise ValueError("Delivery date precedes loading date")
            receipt = insert(ImportReceipt).values(source=source, external_id=listing.external_id)
            created = db.execute(receipt.on_conflict_do_nothing().returning(ImportReceipt.external_id)).scalar()
            if created is None:
                continue
            db.add(Load(
                **listing.model_dump(exclude={"external_id"}),
                user_id=owner.id,
                source=f"feed:{source}",
            ))
            count += 1
    return count


def run_feeds(config):
    failed = False
    for source, feed in config.items():
        try:
            rows = fetch_feed(feed["url"])
            logger.info("%s: %d listings imported", source, import_listings(source, int(feed["owner_id"]), rows))
        except Exception as error:
            logger.error("%s: import failed (%s)", source, type(error).__name__)
            failed = True
    return not failed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--interval", type=int, help="Polling interval in seconds, at least 60")
    args = parser.parse_args()
    if args.interval is not None and args.interval < 60:
        parser.error("--interval must be at least 60 seconds")
    config = json.loads(os.environ.get("LOADORA_APPROVED_FEEDS", "{}"))
    if not isinstance(config, dict) or not config:
        parser.error("LOADORA_APPROVED_FEEDS must be a nonempty JSON object")
    logging.basicConfig(level=logging.INFO)
    while True:
        success = run_feeds(config)
        if args.interval is None:
            return 0 if success else 1
        time.sleep(args.interval)


if __name__ == "__main__":
    raise SystemExit(main())
