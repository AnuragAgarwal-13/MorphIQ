import random
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import text

from app.core.database import engine


random.seed(42)

TOTAL_TRANSACTIONS = 5000

PAYMENT_METHODS = [
    "UPI",
    "CREDIT_CARD",
    "DEBIT_CARD",
    "NET_BANKING",
    "WALLET"
]

ERROR_CODES = [
    "INSUFFICIENT_FUNDS",
    "NETWORK_TIMEOUT",
    "BANK_DECLINED",
    "INVALID_CREDENTIALS",
    "GATEWAY_ERROR",
    "LIMIT_EXCEEDED"
]


def generate_transactions():

    transactions = []
    now = datetime.now(timezone.utc)

    for _ in range(TOTAL_TRANSACTIONS):

        status = random.choices(
            ["SUCCESS", "FAILED", "PENDING"],
            weights=[80, 15, 5],
            k=1
        )[0]

        error_code = (
            random.choice(ERROR_CODES)
            if status == "FAILED"
            else None
        )

        risk_score = (
            random.uniform(70, 100)
            if random.random() < 0.08
            else random.uniform(0, 69)
        )

        transactions.append({
            "customer_name":
                f"Customer_{random.randint(1, 500):04d}",

            "amount": Decimal(
                str(round(random.uniform(100, 50000), 2))
            ),

            "status": status,
            "payment_method": random.choice(PAYMENT_METHODS),
            "error_code": error_code,
            "risk_score": round(risk_score, 2),

            "created_at": now - timedelta(
                seconds=random.randint(0, 90 * 86400)
            )
        })

    return transactions


def seed_database():

    with engine.begin() as connection:

        existing_count = connection.execute(
            text("SELECT COUNT(*) FROM transactions")
        ).scalar_one()

        connection.execute(
            text("""
                INSERT INTO user_preferences (user_key)
                VALUES ('demo_user')
                ON CONFLICT (user_key) DO NOTHING
            """)
        )

        if existing_count > 0:
            print(f"Existing transactions: {existing_count}")
            print("Seeding skipped to avoid duplicate data.")
            return

        transactions = generate_transactions()

        connection.execute(
            text("""
                INSERT INTO transactions (
                    customer_name,
                    amount,
                    status,
                    payment_method,
                    error_code,
                    risk_score,
                    created_at
                )
                VALUES (
                    :customer_name,
                    :amount,
                    :status,
                    :payment_method,
                    :error_code,
                    :risk_score,
                    :created_at
                )
            """),
            transactions
        )

    print("Database seeded successfully!")
    print(f"Transactions inserted: {TOTAL_TRANSACTIONS}")
    print("Demo user initialized.")


if __name__ == "__main__":
    seed_database()