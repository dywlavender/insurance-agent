from __future__ import annotations
from pydantic import BaseModel, Field
from typing import Optional, Literal

InsuranceCategory = Literal["医疗险", "重疾险", "意外险", "寿险"]
DeductibleType = Literal["absolute", "relative", "shared"]
PayoutType = Literal["single", "grouped", "ungrouped"]
DeathBenefitType = Literal["sum", "premium", "cash_value", "optional"]
RateType = Literal["natural", "level"]

class UserProfile(BaseModel):
    age: int; gender: Literal["男", "女"]; occupation: str; annual_income: float
    family_status: Literal["未婚", "已婚", "已婚有子女", "其他"]
    has_mortgage: bool = False; mortgage_amount: float = 0.0
    existing_policies: list[str] = Field(default_factory=list)
    health_conditions: list[str] = Field(default_factory=list)
    budget_range: Optional[tuple[float, float]] = None

class CompanyInfo(BaseModel):
    name: str; solvency_core_ratio: float; solvency_comprehensive_ratio: float
    risk_rating: Literal["A","B","C","D"]; service_rating: str; claim_speed_days: int

class MedicalInsurance(BaseModel):
    inpatient_coverage: float=1.0; outpatient_coverage: float=0.0; special_clinic: bool=False
    pre_hospital_days: int=7; post_hospital_days: int=7; day_surgery: bool=False
    artificial_organs: bool=False; nursing_fee: bool=False; ambulance_fee: bool=False
    deductible_type: DeductibleType="absolute"; deductible_amount: int=10000
    deductible_family_shared: bool=False
    reimbursement_with_social: float=1.0; reimbursement_without_social: float=0.6
    renewal_years: int=0; renewal_condition: str="审核后续保"; renewal_after_claim: bool=False
    has垫付: bool=False; has绿通: bool=False; has会诊: bool=False
    has质子重离子: bool=False; has_car_t: bool=False
    drug_catalog_count: int=0; drug_direct_pay: bool=False
    hospital津贴_per_day: int=0; ICU_津贴_per_day: int=0; hospital津贴_deductible_days: int=0
    disclosure_count: int=5; smart_underwriting: bool=True; pre_existing_strict: bool=True
    premium_30_male: float=0.0
    waiting_period_disease: int=30; waiting_period_accident: int=0
    term_years: int=1; is_direct_pay: bool=False
    covers特需部: bool=False; covers国际部: bool=False; covers私立: bool=False

class CriticalIllnessInsurance(BaseModel):
    disease_count_severe: int=28; disease_count_mild: int=3; disease_count_moderate: int=0
    high_freq_mild_covered: bool=True
    payout_type: PayoutType="single"; payout_times: int=1; payout_interval_days: int=0
    payout_increasing_ratio: float=0.0; payout_extra_before_age: int=0; payout_extra_ratio: float=0.0
    cancer_recurrent_interval: int=0; cancer_recurrent_ratio: float=0.0
    waiver_payer: bool=False; waiver_insured: bool=True
    waiver_mild: bool=True; waiver_moderate: bool=True; waiver_severe: bool=True
    death_benefit_type: DeathBenefitType="optional"; death_before_18: str="返还保费"
    waiting_period_days: int=90; waiting_period_strict: bool=False
    premium_30_male_20y: float=0.0
    disclosure_count: int=5; smart_underwriting: bool=True
    cash_value_growth: float=0.0

class AccidentInsurance(BaseModel):
    medical_deductible: int=0; medical_reimbursement_rate: float=1.0
    medical_limited_to_social: bool=False; has门诊: bool=True; has住院: bool=True
    hospital津贴_per_day: int=0
    death_sum_base: int=0; disability_tier_based: bool=True
    has航空_extra: bool=False; has交通_extra: bool=False; has驾乘_extra: bool=False
    has猝死: bool=False; has猝死_ratio: float=0.0
    occupation_class_max: int=1; needs_health_disclosure: bool=False
    premium_30_male_1y: float=0.0

class LifeInsurance(BaseModel):
    term_type: Literal["定期","终身"]="定期"; term_years: int=30
    convertible_to_lifetime: bool=False; max_sum_no_exam: int=0
    disclosure_count: int=5; health_disclosure_type: Literal["limited","full"]="limited"
    needs_physical: bool=False
    waiting_period_disease: int=90; accident_no_waiting: bool=True
    exclusion_clause_count: int=7; war_excluded: bool=True; dui_excluded: bool=True
    has_total_disability: bool=True; disability_grade_1_to_3: bool=False
    cash_value_increase_ratio: float=0.0; cash_value_growth: float=0.0
    has保单贷款: bool=True; policy_loan_ratio: float=0.0
    premium_30_male_20y: float=0.0

class Product(BaseModel):
    id: str; name: str; company: str; category: InsuranceCategory
    medical: Optional[MedicalInsurance]=None
    critical_illness: Optional[CriticalIllnessInsurance]=None
    accident: Optional[AccidentInsurance]=None
    life: Optional[LifeInsurance]=None
    company_info: Optional[CompanyInfo]=None
    source_url: Optional[str]=None; crawled_at: Optional[str]=None; is_active: bool=True

class ComparisonResult(BaseModel):
    product: Product; scores: dict[str,float]; total_score: float
    pros: list[str]; cons: list[str]; suitable_for: list[str]