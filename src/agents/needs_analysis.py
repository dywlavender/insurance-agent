"""需求分析 Agent"""
from __future__ import annotations
import re
from typing import Optional
from src.agents.base import AgentState
from src.data.models import UserProfile


def extract_user_profile(text: str) -> Optional[UserProfile]:
    """从用户输入中提取基本信息"""
    # 年龄
    age_match = re.search(r'(\d+)\s*[岁周岁]', text)
    age = int(age_match.group(1)) if age_match else None

    # 性别
    gender = None
    if re.search(r'男|男性|老公|先生', text):
        gender = "男"
    elif re.search(r'女|女性|老婆|女士', text):
        gender = "女"

    # 年收入
    income = 0.0
    income_match = re.search(r'年[收入]*(\d+)\s*万', text)
    if income_match:
        income = float(income_match.group(1)) * 10000
    else:
        income_match2 = re.search(r'年收入(\d+)[万]?', text)
        if income_match2:
            income = float(income_match2.group(1)) * 10000

    # 婚姻状态
    family = None
    if re.search(r'已婚|结婚|有?老婆|有?老公', text):
        family = "已婚"
    elif re.search(r'未婚|单身', text):
        family = "未婚"

    # 房贷
    mortgage = "房贷" in text or "房款" in text
    mortgage_match = re.search(r'房贷(\d+)\s*万', text)
    mortgage_amount = float(mortgage_match.group(1)) * 10000 if mortgage_match else 0.0

    if age and gender:
        return UserProfile(
            age=age,
            gender=gender,
            occupation="未知",
            annual_income=income,
            family_status=family or "未婚",
            has_mortgage=mortgage,
            mortgage_amount=mortgage_amount
        )
    return None


def build_risk_assessment(profile: UserProfile) -> str:
    """构建风险评估文本"""
    lines = []

    # 医疗风险
    if profile.age >= 40:
        lines.append(f"• 医疗风险：高（中年，健康波动期）")
    elif profile.age >= 30:
        lines.append(f"• 医疗风险：中（事业上升期，压力大）")
    else:
        lines.append(f"• 医疗风险：中低（年轻，体质较好）")

    # 身故风险
    if profile.has_mortgage or profile.family_status == "已婚":
        total_resp = profile.mortgage_amount + profile.annual_income * 5
        lines.append(f"• 身故风险：高（家庭经济支柱，责任重大）")
        lines.append(f"  家庭责任估算：房贷{profile.mortgage_amount/10000:.0f}万 + 5-10年收入 ≈ {total_resp/10000:.0f}万")
    else:
        lines.append(f"• 身故风险：中（单身/无负债）")

    # 收入中断风险
    if profile.annual_income >= 300000:
        lines.append(f"• 收入中断风险：高（年收入{profile.annual_income/10000:.0f}万，家庭依赖度高）")
    elif profile.annual_income >= 100000:
        lines.append(f"• 收入中断风险：中（年收入{profile.annual_income/10000:.0f}万）")
    else:
        lines.append(f"• 收入中断风险：低（年收入{profile.annual_income/10000:.0f}万）")

    return "\n".join(lines)


def build_priority_recommendation(profile: UserProfile) -> str:
    """构建险种优先级建议"""
    lines = []

    if profile.has_mortgage or profile.family_status == "已婚":
        lines.append("① 寿险（覆盖房贷和家庭责任）← 首先配置")
        lines.append("② 医疗险（基础保障）")
        lines.append("③ 重疾险（收入损失补偿）")
        lines.append("④ 意外险（高保额低保费）")
    else:
        lines.append("① 医疗险（基础保障）← 首先配置")
        lines.append("② 意外险（高保额低保费）")
        lines.append("③ 重疾险（收入损失补偿）")
        lines.append("④ 寿险（家庭责任明确后补充）")

    return "\n".join(lines)


def needs_analysis_node(state: AgentState) -> AgentState:
    """需求分析 Agent Node"""
    from langchain_core.messages import AIMessage

    last_message = state["messages"][-1].content if state["messages"] else ""

    profile = extract_user_profile(last_message)

    if profile:
        state["user_profile"] = profile
        risk_text = build_risk_assessment(profile)
        priority_text = build_priority_recommendation(profile)

        family_resp = profile.mortgage_amount + profile.annual_income * 5
        family_resp_text = f"\n建议寿险保额 ≥ {family_resp/10000:.0f}万" if family_resp > 0 else ""

        response = f"""根据您提供的信息，我整理如下：

【基础画像】{profile.age}岁 / {profile.gender} / {profile.family_status} {" / 有房贷" + str(int(profile.mortgage_amount/10000)) + "万" if profile.has_mortgage else ""}

【风险评估】
{risk_text}

【推荐优先级】
{priority_text}
{family_resp_text}

请确认以上信息是否准确，我可以为您设计具体保险方案。"""
    else:
        response = """请告诉我您的基本情况，便于我为您分析保险需求。例如：
• 年龄、性别、职业
• 年收入、家庭状况（是否结婚、有无子女）
• 是否有房贷或其他负债
• 之前购买过哪些保险

您也可以直接说"30岁男性，年收入30万，已婚有房贷100万"这样的格式。"""

    state["messages"].append(AIMessage(content=response))
    return state