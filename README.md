# 保险投保推荐专家

智能保险顾问，支持医疗险、重疾险、意外险、寿险的智能需求分析与产品对比。

## 安装

```bash
pip install -e .
```

## 使用

```bash
python -m src.main
```

## 功能

- 智能需求分析（年龄/收入/家庭/房贷多维度评估）
- 个性化产品推荐（多维度打分排序）
- 多险种产品对比（ASCII 表格 + 优劣势分析）
- 支持：医疗险、重疾险、意外险、寿险

## 内置产品数据

- 医疗险：平安e生保、好医保长期医疗、众安尊享e生
- 重疾险：平安福满分、太平洋金福人生、国寿福佑人生
- 意外险：平安综合意外险、众安综合意外险
- 寿险：平安定寿、中信保诚祯爱优选、阳光增额终身寿险

## 测试

```bash
pytest tests/ -v
```

## 项目结构

```
src/
├── main.py          # CLI 入口
├── agents/          # Agent 核心
│   ├── base.py
│   ├── needs_analysis.py
│   ├── recommendation.py
│   └── comparison.py
├── data/            # 数据层
│   ├── models.py
│   ├── db.py
│   └── sample_data.py
└── evaluation/      # 评估层
    └── scorer.py
```