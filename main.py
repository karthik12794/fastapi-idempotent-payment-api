from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel
import sqlite3
import json

app = FastAPI()

DB_NAME = "payments.db"


def get_db():
    return sqlite3.connect(DB_NAME)


def create_table():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS payments (
            idempotency_key TEXT PRIMARY KEY,
            amount REAL NOT NULL,
            response TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


create_table()


class Payment(BaseModel):
    amount: float


@app.post("/payments")
def create_payment(
    payment: Payment,
    idempotency_key: str = Header(..., alias="Idempotency-Key")
):
    if not idempotency_key.strip():
        raise HTTPException(status_code=400, detail="Invalid key")

    conn = get_db()

    try:
        # Lock database transaction to handle concurrent requests
        conn.execute("BEGIN IMMEDIATE")

        cursor = conn.execute(
            "SELECT response FROM payments WHERE idempotency_key = ?",
            (idempotency_key,)
        )

        existing = cursor.fetchone()

        if existing:
            conn.commit()
            return json.loads(existing[0])

        # Process payment
        response = {
            "status": "success",
            "amount": payment.amount,
            "message": "Payment processed successfully"
        }

        conn.execute(
            "INSERT INTO payments VALUES (?, ?, ?)",
            (idempotency_key, payment.amount, json.dumps(response))
        )

        conn.commit()
        return response

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()
