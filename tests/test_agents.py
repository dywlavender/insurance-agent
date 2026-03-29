import pytest
from langchain_core.messages import HumanMessage
from src.agents.base import AgentState
from src.agents.needs_analysis import needs_analysis_node, extract_user_profile
from src.agents.recommendation import recommendation_node
from src.agents.comparison import comparison_node, build_comparison_table
from src.evaluation.scorer import compare_products
from src.data.models import UserProfile, MedicalInsurance, Product


def test_extract_user_profile():
    profile = extract_user_profile("30岁男性，年收入30万，已婚有房贷100万")
    assert profile is not None
    assert profile.age == 30
    assert profile.gender == "男"
    assert profile.annual_income == 300000.0
    assert profile.has_mortgage == True
    assert profile.mortgage_amount == 1000000.0


def test_extract_user_profile_simple():
    profile = extract_user_profile("我今年28岁，女，收入大概20万年薪")
    assert profile is not None
    assert profile.age == 28
    assert profile.gender == "女"


def test_needs_analysis_node():
    state: AgentState = {
        "messages": [HumanMessage(content="30岁男性，年收入30万，已婚有房贷100万")],
        "user_profile": None,
        "current_category": None,
        "recommended_products": None,
        "comparison_results": None,
        "pending_question": None,
    }
    new_state = needs_analysis_node(state)
    assert new_state["user_profile"] is not None
    assert new_state["user_profile"].age == 30
    assert len(new_state["messages"]) == 2  # input + response


def test_recommendation_node_with_profile():
    state: AgentState = {
        "messages": [],
        "user_profile": UserProfile(
            age=30, gender="男", occupation="工程师",
            annual_income=300000, family_status="已婚",
            has_mortgage=True, mortgage_amount=1000000
        ),
        "current_category": "医疗险",
        "recommended_products": None,
        "comparison_results": None,
        "pending_question": None,
    }
    new_state = recommendation_node(state)
    assert len(new_state["messages"]) == 1
    assert "推荐方案" in new_state["messages"][-1].content


def test_build_comparison_table():
    products = [
        Product(
            id="p1", name="产品A", company="公司A", category="医疗险",
            medical=MedicalInsurance(renewal_years=20, premium_30_male=200.0)
        ),
        Product(
            id="p2", name="产品B", company="公司B", category="医疗险",
            medical=MedicalInsurance(renewal_years=6, premium_30_male=300.0)
        ),
    ]
    results = compare_products(products)
    table = build_comparison_table(results, "医疗险")
    assert "产品A" in table
    assert "产品B" in table
    assert "综合评分" in table