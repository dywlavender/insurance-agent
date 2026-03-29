import pytest
import sqlite3
import os
from src.data.db import init_db, insert_product, get_products_by_category, get_product_by_id
from src.data.sample_data import get_sample_products

def test_init_db():
    # Use a test DB path
    init_db()
    conn = sqlite3.connect("insurance.db")
    cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='products'")
    assert cursor.fetchone() is not None
    conn.close()

def test_insert_and_get_products():
    init_db()
    products = get_sample_products()
    for p in products:
        insert_product(p)
    assert len(get_products_by_category("医疗险")) == 3
    assert len(get_products_by_category("重疾险")) == 3
    assert len(get_products_by_category("意外险")) == 2
    assert len(get_products_by_category("寿险")) == 3

def test_get_product_by_id():
    init_db()
    products = get_sample_products()
    p0 = products[0]
    insert_product(p0)
    p = get_product_by_id(p0.id)
    assert p is not None
    assert p.name == p0.name
    assert p.category == p0.category

def test_sample_data_has_all_categories():
    products = get_sample_products()
    cats = set(p.category for p in products)
    assert "医疗险" in cats
    assert "重疾险" in cats
    assert "意外险" in cats
    assert "寿险" in cats