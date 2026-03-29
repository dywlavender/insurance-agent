import pytest
from src.data.models import (
    MedicalInsurance, CriticalIllnessInsurance,
    AccidentInsurance, LifeInsurance, Product, UserProfile, ComparisonResult
)

def test_medical_insurance_defaults():
    m = MedicalInsurance()
    assert m.deductible_amount == 10000
    assert m.renewal_years == 0

def test_product_creation():
    m = MedicalInsurance(premium_30_male=233.0)
    p = Product(id="test", name="Test", company="Co", category="医疗险", medical=m)
    assert p.medical.premium_30_male == 233.0

def test_user_profile():
    u = UserProfile(age=30, gender="男", occupation="工程师", annual_income=300000, family_status="已婚",
                    has_mortgage=True, mortgage_amount=1000000)
    assert u.has_mortgage == True

def test_comparison_result():
    m = MedicalInsurance()
    p = Product(id="test", name="Test", company="Co", category="医疗险", medical=m)
    r = ComparisonResult(product=p, scores={"保障范围": 85.0}, total_score=82.5,
                         pros=["大公司"], cons=["贵"], suitable_for=["普通人"])
    assert r.total_score == 82.5