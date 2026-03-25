import requests
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert
from models.customer import Customer
from datetime import datetime, date

FLASK_BASE_URL = "http://mock-server:5000"


def fetch_all_customers() -> list:
    """
    Fetches all customers from Flask mock server
    by looping through all pages until no data is left.
    """
    all_customers = []
    page = 1
    limit = 10

    while True:
        response = requests.get(
            f"{FLASK_BASE_URL}/api/customers",
            params={"page": page, "limit": limit}
        )
        response.raise_for_status()
        data = response.json()

        records = data.get("data", [])
        if not records:
            break

        all_customers.extend(records)

        # Stop if we've fetched all records
        total = data.get("total", 0)
        if len(all_customers) >= total:
            break

        page += 1

    return all_customers


def parse_date(value: str):
    """Safely parse date string to date object."""
    if not value:
        return None
    try:
        return date.fromisoformat(value)
    except Exception:
        return None


def parse_datetime(value: str):
    """Safely parse datetime string to datetime object."""
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except Exception:
        return None


def upsert_customers(customers: list, db: Session) -> int:
    """
    Upserts customer records into PostgreSQL.
    If customer_id exists → update, else → insert.
    Returns number of records processed.
    """
    if not customers:
        return 0

    for record in customers:
        stmt = insert(Customer).values(
            customer_id     = record["customer_id"],
            first_name      = record["first_name"],
            last_name       = record["last_name"],
            email           = record["email"],
            phone           = record.get("phone"),
            address         = record.get("address"),
            date_of_birth   = parse_date(record.get("date_of_birth")),
            account_balance = record.get("account_balance"),
            created_at      = parse_datetime(record.get("created_at"))
        )

        # On conflict (same customer_id) → update all fields
        stmt = stmt.on_conflict_do_update(
            index_elements=["customer_id"],
            set_={
                "first_name":      stmt.excluded.first_name,
                "last_name":       stmt.excluded.last_name,
                "email":           stmt.excluded.email,
                "phone":           stmt.excluded.phone,
                "address":         stmt.excluded.address,
                "date_of_birth":   stmt.excluded.date_of_birth,
                "account_balance": stmt.excluded.account_balance,
                "created_at":      stmt.excluded.created_at,
            }
        )

        db.execute(stmt)

    db.commit()
    return len(customers)
