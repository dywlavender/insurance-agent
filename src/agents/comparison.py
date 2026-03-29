"""产品对比 Agent"""
from __future__ import annotations
from langchain_core.messages import AIMessage
from src.agents.base import AgentState
from src.evaluation.scorer import compare_products


def build_comparison_table(
    results,
    category: str
) -> str:
    """构建产品对比 ASCII 表格"""
    if not results:
        return "暂无对比数据"

    n = len(results)
    sep = "┼".join(["─" * 14 for _ in range(n + 1)])

    header = f"""【{category}产品对比】

┌─────────────┐{''.join([f'{"─"*14}│' for _ in range(n)])}
│ 维度         │ {'│ '.join([r.product.name[:12].ljust(12) for r in results])} │
├─────────────┼{sep}┤"""

    lines = [header]

    # 确定维度
    if category == "医疗险":
        dims = ["保障范围", "续保条件", "保费", "增值服务", "公司实力"]
    elif category == "重疾险":
        dims = ["赔付设计", "保费性价比", "等待期", "豁免责任", "公司实力"]
    elif category == "意外险":
        dims = ["意外医疗", "性价比", "伤残保障", "职业限制", "公司实力"]
    else:
        dims = ["免责条款", "保费性价比", "等待期", "核保宽松度", "公司实力"]

    for dim in dims:
        vals = []
        for r in results:
            score = r.scores.get(dim, 0)
            vals.append(f"{score:5.0f}".rjust(12))
        lines.append(f"│ {dim[:5].ljust(9)} │ {'│ '.join(vals)} │")

    total_line = f"├─────────────┼{sep}┤"
    lines.append(total_line)

    total_vals = [f"{r.total_score:5.1f}".rjust(12) for r in results]
    lines.append(f"│ 综合评分     │ {'│ '.join(total_vals)} │")
    lines.append(f"└─────────────┴{''.join(['─'*14 + '┘' for _ in range(n)])}")

    # 优劣势分析
    lines.append("\n【优劣势分析】")
    for r in results:
        lines.append(f"\n▶ {r.product.name}（{r.product.company}）")
        if r.pros:
            lines.append(f"  优势：{'；'.join(r.pros)}")
        if r.cons:
            lines.append(f"  劣势：{'；'.join(r.cons)}")
        if r.suitable_for:
            lines.append(f"  适合：{'；'.join(r.suitable_for)}")

    return "\n".join(lines)


def comparison_node(state: AgentState) -> AgentState:
    """产品对比 Agent Node"""
    results = state.get("comparison_results")
    category = state.get("current_category") or "医疗险"

    if not results:
        state["messages"].append(AIMessage(content="请先获取推荐方案后再进行产品对比。"))
        return state

    table_text = build_comparison_table(results, category)
    state["messages"].append(AIMessage(content=table_text))
    return state