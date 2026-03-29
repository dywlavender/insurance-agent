import pytest
from src.evaluation.scorer import (
    score_medical, score_critical_illness, score_accident, score_life,
    compare_products, MEDICAL_WEIGHTS, CI_WEIGHTS, ACCIDENT_WEIGHTS, LIFE_WEIGHTS
)
from src.data.models import MedicalInsurance, CriticalIllnessInsurance, AccidentInsurance, LifeInsurance, Product
from src.data.sample_data import get_sample_products


def test_score_medical():
    m = MedicalInsurance(
        renewal_years=20,
        deductible_amount=5000,
        premium_30_male=259.0,
        has垫付=True, has绿通=True, has质子重离子=True, has_car_t=True,
        inpatient_coverage=1.0, special_clinic=True
    )
    scores, pros, cons, suitable = score_medical(m)
    assert scores["续保条件"] == 100
    assert scores["增值服务"] == 100
    assert len(pros) >= 2


def test_compare_medical_products():
    products = [p for p in get_sample_products() if p.category == "医疗险"]
    results = compare_products(products)
    assert len(results) == 3
    assert results[0].total_score >= results[1].total_score


def test_compare_all_categories():
    for cat in ["医疗险", "重疾险", "意外险", "寿险"]:
        cat_products = [p for p in get_sample_products() if p.category == cat]
        if cat_products:
            results = compare_products(cat_products)
            assert len(results) == len(cat_products)
            assert results[0].total_score >= results[-1].total_score


def test_medical_weights_sum_to_one():
    total = sum(MEDICAL_WEIGHTS.values())
    assert abs(total - 1.0) < 0.001


def test_ci_weights_sum_to_one():
    total = sum(CI_WEIGHTS.values())
    assert abs(total - 1.0) < 0.001