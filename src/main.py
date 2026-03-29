"""保险投保推荐专家 CLI"""
import typer
from typing import Optional
from langchain_core.messages import HumanMessage
from src.agents.base import AgentState
from src.agents.needs_analysis import needs_analysis_node
from src.agents.recommendation import recommendation_node
from src.agents.comparison import comparison_node

app = typer.Typer(help="保险投保推荐专家 - 您的智能保险顾问")

# 全局状态
global_state: AgentState = {
    "messages": [],
    "user_profile": None,
    "current_category": None,
    "recommended_products": None,
    "comparison_results": None,
    "pending_question": None,
}


def print_welcome():
    banner = """
╔═══════════════════════════════════════════════════╗
║       保险投保推荐专家 v0.1                       ║
║                                                   ║
║  我可以帮您：                                      ║
║  • 分析您的保险需求                                ║
║  • 推荐适合的保险产品                              ║
║  • 对比多款产品优劣势                              ║
║  • 解读条款和健康告知                              ║
║                                                   ║
║  支持：医疗险、重疾险、意外险、寿险               ║
╚═══════════════════════════════════════════════════╝
"""
    print(banner)


@app.command()
def main():
    print_welcome()
    print("\n请选择操作：")
    print("  [1] 开始咨询（输入您的基本情况）")
    print("  [2] 获取推荐方案")
    print("  [3] 产品对比")
    print("  [4] 切换险种类别")
    print("  [5] 帮助")
    print("  [0] 退出\n")

    while True:
        try:
            choice = input("请输入选项: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n\n再见！")
            break

        if choice == "1" or choice == "":
            print("\n请描述您的情况，例如：")
            print("   30岁男性，年收入30万，已婚有房贷100万\n")
            user_input = input(">>> ").strip()
            if not user_input:
                continue

            global_state["messages"] = [HumanMessage(content=user_input)]
            global_state["current_category"] = None
            global_state["user_profile"] = None
            global_state["recommended_products"] = None
            global_state["comparison_results"] = None

            needs_analysis_node(global_state)
            response = global_state["messages"][-1].content
            print(f"\n{response}\n")

            # 险种选择使用 A/B/C/D 避免与主菜单选项冲突
            print("请选择您想了解的险种：")
            print("  [A] 医疗险  [B] 重疾险  [C] 意外险  [D] 寿险")
            cat_map = {"a": "医疗险", "b": "重疾险", "c": "意外险", "d": "寿险", "A": "医疗险", "B": "重疾险", "C": "意外险", "D": "寿险"}
            cat_choice = input("请输入选项(默认A): ").strip().lower() or "a"
            global_state["current_category"] = cat_map.get(cat_choice, "医疗险")
            print(f"已选择：{global_state['current_category']}\n")

        elif choice == "2":
            if not global_state["user_profile"]:
                print("\n请先完成需求分析（选项1）\n")
                continue
            print(f"\n正在为您生成{global_state.get('current_category', '医疗险')}推荐方案...\n")
            recommendation_node(global_state)
            response = global_state["messages"][-1].content
            print(f"{response}\n")

        elif choice == "3":
            if not global_state["comparison_results"]:
                print("\n请先获取推荐方案（选项2）\n")
                continue
            comparison_node(global_state)
            response = global_state["messages"][-1].content
            print(f"{response}\n")

        elif choice == "4":
            print("\n请选择险种类别：")
            print("  [A] 医疗险  [B] 重疾险  [C] 意外险  [D] 寿险")
            cat_map = {"a": "医疗险", "b": "重疾险", "c": "意外险", "d": "寿险", "A": "医疗险", "B": "重疾险", "C": "意外险", "D": "寿险"}
            cat_choice = input("请输入选项: ").strip().lower()
            if cat_choice in cat_map:
                global_state["current_category"] = cat_map[cat_choice]
                global_state["recommended_products"] = None
                global_state["comparison_results"] = None
                print(f"已切换到：{cat_map[cat_choice]}\n")
            else:
                print("无效选项\n")

        elif choice == "5":
            help_text = """
【使用指南】

1. 首先输入您的情况（年龄、性别、收入、家庭状况等）
2. 我会分析您的风险并给出险种配置优先级
3. 选择险种后，我会推荐适合的产品
4. 您可以对比多款产品的详细差异

【支持的保险公司】
• 头部险司：平安、国寿、太平洋、人保等
• 互联网平台：众安、蚂蚁保、微保等

【支持的险种】
• 医疗险：住院医疗、特殊门诊、靶向药等
• 重疾险：轻症/重症/特疾保障
• 意外险：意外医疗、身故伤残
• 寿险：定期寿险、终身寿险

【示例对话】
'30岁，已婚，年收入25万，有房贷80万'
'帮我看看平安和太平洋的重疾险哪个好'
'我想给父母买个医疗险'
"""
            print(help_text)

        elif choice == "0":
            print("\n感谢使用，再见！\n")
            break

        else:
            print("\n无效选项，请重新输入\n")


if __name__ == "__main__":
    app()