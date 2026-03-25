from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from database import engine, Base, get_db
from models.customer import Customer
from services.ingestion import fetch_all_customers, upsert_customers

# Create tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Customer Pipeline Service")


# ─────────────────────────────────────────
# POST /api/ingest
# Fetch all data from Flask → upsert into DB
# ─────────────────────────────────────────
@app.post("/api/ingest")
def ingest(db: Session = Depends(get_db)):
    try:
        customers = fetch_all_customers()
        if not customers:
            raise HTTPException(status_code=502, detail="No data received from mock server")

        records_processed = upsert_customers(customers, db)

        return {
            "status": "success",
            "records_processed": records_processed
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ─────────────────────────────────────────
# GET /api/customers
# Paginated list from PostgreSQL
# ─────────────────────────────────────────
@app.get("/api/customers")
def get_customers(page: int = 1, limit: int = 10, db: Session = Depends(get_db)):
    if page < 1 or limit < 1:
        raise HTTPException(status_code=400, detail="page and limit must be positive integers")

    offset = (page - 1) * limit
    total = db.query(Customer).count()
    customers = db.query(Customer).offset(offset).limit(limit).all()

    return {
        "data": [
            {
                "customer_id":     c.customer_id,
                "first_name":      c.first_name,
                "last_name":       c.last_name,
                "email":           c.email,
                "phone":           c.phone,
                "address":         c.address,
                "date_of_birth":   str(c.date_of_birth) if c.date_of_birth else None,
                "account_balance": float(c.account_balance) if c.account_balance else None,
                "created_at":      str(c.created_at) if c.created_at else None,
            }
            for c in customers
        ],
        "total": total,
        "page": page,
        "limit": limit
    }


# ─────────────────────────────────────────
# GET /api/customers/{id}
# Single customer from PostgreSQL
# ─────────────────────────────────────────
@app.get("/api/customers/{customer_id}")
def get_customer(customer_id: str, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.customer_id == customer_id).first()

    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    return {
        "customer_id":     customer.customer_id,
        "first_name":      customer.first_name,
        "last_name":       customer.last_name,
        "email":           customer.email,
        "phone":           customer.phone,
        "address":         customer.address,
        "date_of_birth":   str(customer.date_of_birth) if customer.date_of_birth else None,
        "account_balance": float(customer.account_balance) if customer.account_balance else None,
        "created_at":      str(customer.created_at) if customer.created_at else None,
    }
