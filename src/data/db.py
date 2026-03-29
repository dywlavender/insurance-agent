import sqlite3
import json
from pathlib import Path
from typing import Optional

from src.data.models import (
    Product, MedicalInsurance, CriticalIllnessInsurance,
    AccidentInsurance, LifeInsurance, CompanyInfo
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
    # 序列化完整 Product（包含 company_info）
    data = product.model_dump()
    # 序列化时排除 None 的子模型
    json_data = {
        k: v for k, v in data.items()
        if v is not None and k not in ("id", "name", "company", "category", "source_url", "crawled_at", "is_active")
    }
    conn.execute("""
        INSERT OR REPLACE INTO products (id,name,company,category,data,source_url,crawled_at,is_active)
        VALUES (?,?,?,?,?,?,?,?)
    """, (product.id, product.name, product.company, product.category, json.dumps(json_data, ensure_ascii=False),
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
    # data 包含 insurance sub-model 和 company_info
    cat = row["category"]
    kwargs = {
        "id": row["id"],
        "name": row["name"],
        "company": row["company"],
        "category": row["category"],
        "source_url": row["source_url"],
        "crawled_at": row["crawled_at"],
        "is_active": bool(row["is_active"]),
    }
    # 添加 company_info（如果有）
    if "company_info" in data and data["company_info"]:
        kwargs["company_info"] = CompanyInfo(**data["company_info"])
    # 添加对应的险种子模型
    if cat == "医疗险" and "medical" in data:
        kwargs["medical"] = MedicalInsurance(**data["medical"])
    elif cat == "重疾险" and "critical_illness" in data:
        kwargs["critical_illness"] = CriticalIllnessInsurance(**data["critical_illness"])
    elif cat == "意外险" and "accident" in data:
        kwargs["accident"] = AccidentInsurance(**data["accident"])
    elif cat == "寿险" and "life" in data:
        kwargs["life"] = LifeInsurance(**data["life"])
    return Product(**kwargs)