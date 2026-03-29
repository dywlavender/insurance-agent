"""推荐 Agent"""
from __future__ import annotations
from langchain_core.messages import AIMessage
from src.agents.base import AgentState
from src.data.db import init_db, insert_product, get_products_by_category
from src.data.sample_data import get_sample_products
from src.evaluation.scorer import compare_products


def recommendation_node(state: AgentState) -> AgentState:
    """推荐 Agent Node"""
    from src.data.models import Product

    profile = state.get("user_profile")
    if not profile:
        state["messages"].append(AIMessage(content="请先完成需求分析，再获取推荐方案。"))
        return state

    category = state.get("current_category") or "医疗险"

    # 尝试从数据库加载产品
    try:
        init_db()
        products = get_products_by_category(category)
        if not products:
            for p in get_sample_products():
                if p.category == category:
                    insert_product(p)
            products = get_products_by_category(category)
    except Exception:
        products = [p for p in get_sample_products() if p.category == category]

    if not products:
        state["messages"].append(AIMessage(content=f"暂无{category}产品数据"))
        return state

    # 对比排序
    results = compare_products(products, profile)
    state["comparison_results"] = results
    state["recommended_products"] = [r.product for r in results]

    # 构建响应
    if results:
        response = f"""【{category}推荐方案】

根据您的需求，为您推荐以下产品（按综合评分排序）：

"""
        for i, r in enumerate(results, 1):
            product = r.product
            if category == "医疗险" and product.medical:
                premium = f"{product.medical.premium_30_male}元/月"
                renewal = f"{product.medical.renewal_years}年保证续保" if product.medical.renewal_years > 0 else "不保证续保"
            elif category == "重疾险" and product.critical_illness:
                premium = f"{product.critical_illness.premium_30_male_20y}元/年"
                renewal = "—"
            elif category == "意外险" and product.accident:
                premium = f"{product.accident.premium_30_male_1y}元/年"
                renewal = "1年期"
            elif category == "寿险" and product.life:
                term_str = f"{product.life.term_years}年定期" if product.life.term_type == "定期" else "终身寿险"
                premium = f"{product.life.premium_30_male_20y}元/年"
                renewal = term_str
            else:
                premium = "—"
                renewal = "—"

            response += f"""{i}. 【{product.name}】（{product.company}）
   综合评分：{r.total_score}分
   保费参考：{premium}
   期限：{renewal}
   优势：{', '.join(r.pros[:2]) if r.pros else '—'}
   适合：{', '.join(r.suitable_for[:2]) if r.suitable_for else '—'}

"""
    else:
        response = "暂未找到合适的产品，请调整筛选条件。"

    state["messages"].append(AIMessage(content=response))
    return state