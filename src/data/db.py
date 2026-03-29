import sqlite3
import json
from pathlib import Path
from typing import Optional

from src.data.models import (
    Product, MedicalInsurance, CriticalIllnessInsurance,
    AccidentInsurance, LifeInsurance
)

DB_PATH = Path(__file__).parent.parent.parent / "insurance.db"

def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id TEXT PRIMARY KEY, name TEXT NOT NULL, company TEXT NOT NULL, category TEXT NOT NULL,
            data TEXT NOT NULL, source_url TEXT, crawled_at TEXT, is_active INTEGER DEFAULT 1
        )
    """)
    conn.execute("CREATE INDEX IF NOT EXISTS idx_category ON products(category)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_company ON products(company)")
    conn.commit()
    conn.close()

def insert_product(product: Product):
    conn = get_connection()
    if product.category == "医疗险":
        data = product.medical.model_dump_json()
    elif product.category == "重疾险":
        data = product.critical_illness.model_dump_json()
    elif product.category == "意外险":
        data = product.accident.model_dump_json()
    else:
        data = product.life.model_dump_json()
    conn.execute("""
        INSERT OR REPLACE INTO products (id,name,company,category,data,source_url,crawled_at,is_active)
        VALUES (?,?,?,?,?,?,?,?)
    """, (product.id, product.name, product.company, product.category, data,
          product.source_url, product.crawled_at, int(product.is_active)))
    conn.commit()
    conn.close()

def get_products_by_category(category: str) -> list[Product]:
    conn = get_connection()
    cursor = conn.execute(
        "SELECT * FROM products WHERE category=? AND is_active=1", (category,)
    )
    rows = cursor.fetchall()
    conn.close()
    return [_row_to_product(r, json.loads(r["data"])) for r in rows]

def get_product_by_id(product_id: str) -> Optional[Product]:
    conn = get_connection()
    cursor = conn.execute("SELECT * FROM products WHERE id=?", (product_id,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        return None
    return _row_to_product(row, json.loads(row["data"]))

def _row_to_product(row, data: dict) -> Product:
    p = Product(
        id=row["id"], name=row["name"], company=row["company"], category=row["category"],
        source_url=row["source_url"], crawled_at=row["crawled_at"], is_active=bool(row["is_active"])
    )
    cat = row["category"]
    if cat == "医疗险":
        p.medical = MedicalInsurance(**data)
    elif cat == "重疾险":
        p.critical_illness = CriticalIllnessInsurance(**data)
    elif cat == "意外险":
        p.accident = AccidentInsurance(**data)
    elif cat == "寿险":
        p.life = LifeInsurance(**data)
    return p