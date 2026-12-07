from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.database import get_db


router = APIRouter(
    prefix="/api/v1/analytics",
    tags=["Financial Analytics"]
)


@router.get("/overview")
def get_overview(db: Session = Depends(get_db)):

    result = db.execute(text("""
        SELECT
            COUNT(*) AS total_transactions,

            COALESCE(
                SUM(amount) FILTER (
                    WHERE status = 'SUCCESS'
                ), 0
            ) AS total_revenue,

            COUNT(*) FILTER (
                WHERE status = 'FAILED'
            ) AS failed_transactions,

            COUNT(*) FILTER (
                WHERE status = 'PENDING'
            ) AS pending_transactions,

            COUNT(*) FILTER (
                WHERE risk_score >= 70
            ) AS high_risk_transactions,

            COUNT(DISTINCT customer_name)
                AS total_customers

        FROM transactions
    """)).mappings().one()

    return dict(result)


@router.get("/revenue")
def get_revenue(db: Session = Depends(get_db)):

    result = db.execute(text("""
        SELECT
            TO_CHAR(created_at, 'YYYY-MM-DD') AS date,
            SUM(amount) AS revenue,
            COUNT(*) AS transaction_count

        FROM transactions

        WHERE status = 'SUCCESS'

        GROUP BY 1
        ORDER BY 1
    """)).mappings().all()

    return [dict(row) for row in result]


@router.get("/failures")
def get_failures(db: Session = Depends(get_db)):

    result = db.execute(text("""
        SELECT
            error_code,
            COUNT(*) AS failure_count,
            SUM(amount) AS affected_amount

        FROM transactions

        WHERE status = 'FAILED'

        GROUP BY error_code

        ORDER BY failure_count DESC
    """)).mappings().all()

    return [dict(row) for row in result]


@router.get("/risk")
def get_risk(db: Session = Depends(get_db)):

    result = db.execute(text("""
        SELECT
            id,
            customer_name,
            amount,
            payment_method,
            risk_score,
            status,
            created_at

        FROM transactions

        WHERE risk_score >= 70

        ORDER BY risk_score DESC, id

        LIMIT 50
    """)).mappings().all()

    return [dict(row) for row in result]


@router.get("/customers")
def get_customers(db: Session = Depends(get_db)):

    result = db.execute(text("""
        SELECT
            customer_name,
            COUNT(*) AS transaction_count,
            SUM(amount) AS total_spending

        FROM transactions

        WHERE status = 'SUCCESS'

        GROUP BY customer_name

        ORDER BY total_spending DESC

        LIMIT 10
    """)).mappings().all()

    return [dict(row) for row in result]


@router.get("/transactions")
def get_transactions(db: Session = Depends(get_db)):

    result = db.execute(text("""
        SELECT
            id,
            customer_name,
            amount,
            status,
            payment_method,
            error_code,
            risk_score,
            created_at

        FROM transactions

        ORDER BY created_at DESC, id DESC

        LIMIT 100
    """)).mappings().all()

    return [dict(row) for row in result]