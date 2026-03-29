"""保险产品多维度打分器"""
from __future__ import annotations
from typing import Optional

from src.data.models import (
    Product, UserProfile, ComparisonResult,
    MedicalInsurance, CriticalIllnessInsurance,
    AccidentInsurance, LifeInsurance, CompanyInfo
)

# === 权重配置 ===
MEDICAL_WEIGHTS = {
    "保障范围": 0.30,
    "续保条件": 0.25,
    "保费": 0.20,
    "增值服务": 0.15,
    "公司实力": 0.10,
}

CI_WEIGHTS = {
    "赔付设计": 0.25,
    "保费性价比": 0.20,
    "等待期": 0.15,
    "豁免责任": 0.15,
    "身故责任": 0.15,
    "公司实力": 0.10,
}

ACCIDENT_WEIGHTS = {
    "意外医疗": 0.30,
    "性价比": 0.25,
    "伤残保障": 0.20,
    "职业限制": 0.15,
    "公司实力": 0.10,
}

LIFE_WEIGHTS = {
    "免责条款": 0.25,
    "保费性价比": 0.20,
    "等待期": 0.15,
    "核保宽松度": 0.15,
    "身故责任": 0.10,
    "公司实力": 0.15,
}


def score_company(company) -> float:
    """基于公司信息计算实力评分 (0-100)"""
    if not company:
        return 75.0
    score = 0.0
    # 偿付能力核心率 (满分40)
    if company.solvency_core_ratio >= 150:
        score += 40
    elif company.solvency_core_ratio >= 100:
        score += 25
    else:
        score += 10
    # 风险评级 (满分30)
    rating_map = {"AAA": 30, "AA": 25, "A": 20, "B": 15, "C": 10, "D": 0}
    score += rating_map.get(company.risk_rating, 15)
    # 理赔速度 (满分30)
    if company.claim_speed_days <= 1:
        score += 30
    elif company.claim_speed_days <= 3:
        score += 20
    elif company.claim_speed_days <= 7:
        score += 10
    return min(100.0, score)


def score_medical(
    m: MedicalInsurance,
    profile: Optional[UserProfile] = None,
    company: Optional = None
) -> tuple[dict[str, float], list[str], list[str], list[str]]:
    """医疗险打分"""
    scores = {}
    pros = []
    cons = []

    # --- 保障范围 (0-100) ---
    cov = 0
    cov += 30 if m.inpatient_coverage == 1.0 else 10
    cov += 15 if m.special_clinic else 0
    cov += 10 if m.day_surgery else 0
    cov += 10 if m.pre_hospital_days >= 7 else 5
    cov += 10 if m.post_hospital_days >= 30 else 5
    cov += 10 if m.artificial_organs else 0
    cov += 10 if m.ambulance_fee else 0
    cov = min(100, cov)
    scores["保障范围"] = cov
    if cov >= 80:
        pros.append(f"保障范围全面（{int(cov)}分）")
    elif cov < 60:
        cons.append("保障范围有限")

    # --- 续保条件 (0-100) ---
    renewal = 0
    if m.renewal_years >= 20:
        renewal = 100
    elif m.renewal_years >= 6:
        renewal = 80
    elif m.renewal_years >= 1:
        renewal = 50
    else:
        renewal = 20
    if m.renewal_after_claim:
        renewal = min(100, renewal + 10)
    scores["续保条件"] = renewal
    if renewal >= 80:
        pros.append(f"保证续保{m.renewal_years}年")
    elif renewal < 40:
        cons.append("不保证续保")

    # --- 保费 (0-100, 越低越好) ---
    if m.premium_30_male > 0:
        premium_score = max(0.0, 100.0 - (m.premium_30_male - 233.0) / 5.0)
    else:
        premium_score = 50.0
    scores["保费"] = premium_score

    # --- 增值服务 (0-100) ---
    val = 0
    if m.has垫付:
        val += 25
    if m.has绿通:
        val += 25
    if m.has质子重离子:
        val += 25
    if m.has_car_t:
        val += 25
    scores["增值服务"] = val
    if val >= 50:
        pros.append("增值服务全面")

    # --- 公司实力 (动态评分) ---
    scores["公司实力"] = score_company(company)

    # --- 适合人群 ---
    suitable = []
    if renewal >= 80:
        suitable.append("追求长期稳定保障")
    if m.deductible_amount <= 5000:
        suitable.append("体质较弱/易生病人群")
    if m.covers特需部:
        suitable.append("追求优质医疗资源")

    return scores, pros, cons, suitable


def score_critical_illness(
    ci: CriticalIllnessInsurance,
    profile: Optional[UserProfile] = None,
    company: Optional = None
) -> tuple[dict[str, float], list[str], list[str], list[str]]:
    """重疾险打分"""
    scores = {}
    pros = []
    cons = []

    # --- 赔付设计 (0-100) ---
    payout = 0
    if ci.payout_type == "ungrouped":
        payout += 40
    elif ci.payout_type == "grouped":
        payout += 25
    else:
        payout += 10
    payout += min(30, ci.payout_times * 10)
    if ci.payout_increasing_ratio > 0:
        payout += 15
    if ci.payout_extra_before_age > 0:
        payout += 15
    payout = min(100, payout)
    scores["赔付设计"] = payout
    if payout >= 80:
        pros.append(f"重疾{ci.payout_type}多次赔")

    # --- 保费性价比 (0-100) ---
    if ci.premium_30_male_20y > 0:
        ratio = (100000.0 / ci.premium_30_male_20y) * 10
        premium_score = min(100.0, ratio * 5.0)
    else:
        premium_score = 50.0
    scores["保费性价比"] = premium_score

    # --- 等待期 (0-100) ---
    if ci.waiting_period_days <= 90:
        wp = 100
    elif ci.waiting_period_days <= 180:
        wp = 70
    else:
        wp = 40
    scores["等待期"] = wp
    if wp >= 90:
        pros.append("等待期90天较短")
    elif wp < 60:
        cons.append(f"等待期{ci.waiting_period_days}天偏长")

    # --- 豁免责任 (0-100) ---
    waiver = 0
    if ci.waiver_payer:
        waiver += 25
    if ci.waiver_insured:
        waiver += 25
    if ci.waiver_mild:
        waiver += 25
    if ci.waiver_severe:
        waiver += 25
    scores["豁免责任"] = waiver

    # --- 身故责任 (0-100) ---
    if ci.death_benefit_type == "sum":
        death = 80
    elif ci.death_benefit_type == "optional":
        death = 90
    else:
        death = 50
    scores["身故责任"] = death

    # --- 公司实力 ---
    scores["公司实力"] = score_company(company)

    suitable = []
    if payout >= 80:
        suitable.append("追求全面多次赔付")
    if ci.death_benefit_type == "optional":
        suitable.append("希望灵活选择身故责任")

    return scores, pros, cons, suitable


def score_accident(
    a: AccidentInsurance,
    profile: Optional[UserProfile] = None,
    company: Optional = None
) -> tuple[dict[str, float], list[str], list[str], list[str]]:
    """意外险打分"""
    scores = {}
    pros = []
    cons = []

    # --- 意外医疗 (0-100) ---
    med = 0
    if a.medical_deductible == 0:
        med += 30
    elif a.medical_deductible <= 100:
        med += 20
    if a.medical_reimbursement_rate == 1.0:
        med += 30
    elif a.medical_reimbursement_rate >= 0.8:
        med += 20
    if not a.medical_limited_to_social:
        med += 20
    if a.hospital津贴_per_day > 0:
        med += 20
    med = min(100, med)
    scores["意外医疗"] = med
    if med >= 80:
        pros.append("意外医疗保障好（0免赔/100%报销）")

    # --- 性价比 (0-100) ---
    if a.premium_30_male_1y > 0 and a.death_sum_base > 0:
        ratio = (a.death_sum_base / 10000.0) / a.premium_30_male_1y
        cost_effective = min(100.0, ratio * 8.0)
    else:
        cost_effective = 50.0
    scores["性价比"] = cost_effective
    if cost_effective >= 80:
        pros.append(f"性价比高（{a.death_sum_base/10000:.0f}万保额/年费{a.premium_30_male_1y}元）")

    # --- 伤残保障 (0-100) ---
    dis = 70 if a.disability_tier_based else 40
    if a.has航空_extra or a.has交通_extra:
        dis += 20
    if a.has猝死:
        dis += 10
    dis = min(100, dis)
    scores["伤残保障"] = dis

    # --- 职业限制 (0-100) ---
    occ = (a.occupation_class_max / 6.0) * 100.0
    scores["职业限制"] = occ
    if occ >= 80:
        pros.append(f"承保职业范围广（1-{a.occupation_class_max}类）")
    elif occ < 50:
        cons.append(f"职业限制严（仅1-{a.occupation_class_max}类）")

    scores["公司实力"] = score_company(company)

    suitable = []
    if a.occupation_class_max >= 5:
        suitable.append("5-6类高危职业人群")
    if a.death_sum_base >= 500000:
        suitable.append("家庭经济支柱")

    return scores, pros, cons, suitable


def score_life(
    l: LifeInsurance,
    profile: Optional[UserProfile] = None,
    company: Optional = None
) -> tuple[dict[str, float], list[str], list[str], list[str]]:
    """寿险打分"""
    scores = {}
    pros = []
    cons = []

    # --- 免责条款 (越少越好, 0-100) ---
    excl = max(0.0, 100.0 - (l.exclusion_clause_count - 3) * 20.0)
    if l.exclusion_clause_count <= 3:
        pros.append("免责条款仅3条，极少")
    elif l.exclusion_clause_count >= 7:
        cons.append(f"免责条款{l.exclusion_clause_count}条偏多")
    scores["免责条款"] = excl

    # --- 保费性价比 (0-100) ---
    if l.premium_30_male_20y > 0 and l.max_sum_no_exam > 0:
        ratio = (l.max_sum_no_exam / 10000.0) / l.premium_30_male_20y
        cost_effective = min(100.0, ratio * 8.0)
    else:
        cost_effective = 50.0
    scores["保费性价比"] = cost_effective

    # --- 等待期 (0-100) ---
    if l.waiting_period_disease <= 90:
        wp = 100.0
    elif l.waiting_period_disease <= 180:
        wp = 60.0
    else:
        wp = 30.0
    scores["等待期"] = wp
    if wp >= 90:
        pros.append("等待期仅90天")

    # --- 核保宽松度 (0-100) ---
    uw = 100.0 - (l.disclosure_count - 3) * 15.0
    uw = max(0.0, uw)
    scores["核保宽松度"] = uw
    if l.disclosure_count <= 3:
        pros.append("健康告知仅3条，核保宽松")

    # --- 身故责任 (0-100) ---
    if l.term_type == "终身":
        death = 90
        pros.append("终身保障，资产传承")
    elif l.convertible_to_lifetime:
        death = 80
        pros.append("可灵活转换为终身寿险")
    else:
        death = 70
    scores["身故责任"] = death

    # --- 公司实力 ---
    scores["公司实力"] = score_company(company)

    suitable = []
    if l.term_type == "定期" and l.exclusion_clause_count <= 3:
        suitable.append("追求高性价比定期寿险")
    if l.term_type == "终身":
        suitable.append("有财富传承/债务隔离需求")
    if l.convertible_to_lifetime:
        suitable.append("希望灵活转换为终身寿险")

    return scores, pros, cons, suitable


def compare_products(
    products: list[Product],
    profile: Optional[UserProfile] = None
) -> list[ComparisonResult]:
    """对产品列表进行多维度打分并排序"""
    results = []

    for product in products:
        if product.category == "医疗险" and product.medical:
            scores, pros, cons, suitable = score_medical(
                product.medical, profile, product.company_info
            )
            total = sum(scores[k] * MEDICAL_WEIGHTS[k] for k in MEDICAL_WEIGHTS)
        elif product.category == "重疾险" and product.critical_illness:
            scores, pros, cons, suitable = score_critical_illness(
                product.critical_illness, profile, product.company_info
            )
            total = sum(scores[k] * CI_WEIGHTS[k] for k in CI_WEIGHTS)
        elif product.category == "意外险" and product.accident:
            scores, pros, cons, suitable = score_accident(
                product.accident, profile, product.company_info
            )
            total = sum(scores[k] * ACCIDENT_WEIGHTS[k] for k in ACCIDENT_WEIGHTS)
        elif product.category == "寿险" and product.life:
            scores, pros, cons, suitable = score_life(
                product.life, profile, product.company_info
            )
            total = sum(scores[k] * LIFE_WEIGHTS[k] for k in LIFE_WEIGHTS)
        else:
            continue

        results.append(ComparisonResult(
            product=product,
            scores=scores,
            total_score=round(total, 1),
            pros=pros,
            cons=cons,
            suitable_for=suitable
        ))

    # 按总分降序
    results.sort(key=lambda x: x.total_score, reverse=True)
    return results