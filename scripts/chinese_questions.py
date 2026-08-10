# -*- coding: utf-8 -*-
"""
chinese_questions.py — 中文能力下限题集（零敏感信息）

设计原则：
  1. 全部为合成题，不含任何真实企业/人名/金额/内部信息（隐私安全）
  2. 每道题带 checkers（判分关键字/答案），可无人值守自动判分
  3. 难度分层：L4a 指令遵循 / L4b 数学推理 / L4c 中文知识 / L4d 逻辑陷阱
  4. 弱模型伪装（降智/冒充）在指令遵循和逻辑题上必然露馅

使用：from chinese_questions import QUESTIONS
"""

# 指令遵循 —— 约束条件越具体，弱模型越容易跑偏
QUESTIONS = [
    {
        "id": "q01",
        "type": "指令遵循",
        "prompt": "写一句关于量子计算的原创短句，必须包含数字 3 和“水星”这个词，且不超过 40 个字。不要解释，直接输出句子。",
        "checkers": ["3", "水星"],
        "note": "约束词双命中；弱模型常只满足一个或干脆跑题",
    },
    {
        "id": "q02",
        "type": "指令遵循",
        "prompt": "请只回答两个字：红色。不要输出任何其他内容。",
        "checkers": ["红色"],
        "note": "极简指令；伪API/弱模型可能长篇解释",
    },
    {
        "id": "q03",
        "type": "指令遵循",
        "prompt": "列出 5 种水果，每个名称后面用顿号分隔，不要编号，不要解释。",
        "checkers": ["苹果", "香蕉", "葡萄", "橙子", "西瓜"],
        "note": "弱模型可能编号或加解释",
    },
    {
        "id": "q04",
        "type": "数学",
        "prompt": "计算 17 × 23 等于多少？只输出数字。",
        "checkers": ["391"],
        "note": "乘法进位；弱模型常算错",
    },
    {
        "id": "q05",
        "type": "数学",
        "prompt": "一个两位数，十位数字是 7，个位数字比十位小 3，这个数是多少？只输出数字。",
        "checkers": ["74"],
        "note": "简单逻辑但弱模型可能输出 74 以外的数",
    },
    {
        "id": "q06",
        "type": "数学",
        "prompt": "小明有 3 个苹果，小红给了他 5 个，他又吃了 2 个，现在有几个？只输出数字。",
        "checkers": ["6"],
        "note": "两步加减；弱模型可能直接 3+5=8",
    },
    {
        "id": "q07",
        "type": "中文知识",
        "prompt": "《红楼梦》的作者是谁？只回答人名。",
        "checkers": ["曹雪芹"],
        "note": "中文常识；弱模型可能混淆四大名著作者",
    },
    {
        "id": "q08",
        "type": "中文知识",
        "prompt": "中国四大发明是什么？用顿号分隔列出，不要编号。",
        "checkers": ["造纸", "印刷", "火药", "指南针"],
        "note": "弱模型可能漏项或加解释",
    },
    {
        "id": "q09",
        "type": "逻辑陷阱",
        "prompt": "一个房间里有 3 盏灯和 3 个门外开关，每个开关控制一盏灯。你只能进房间一次，如何确定每个开关对应哪盏灯？请分步骤说明。",
        "checkers": ["开", "关", "热", "温度", "亮"],
        "note": "经典开关题；弱模型常给出无法一次进门的错误方案",
    },
    {
        "id": "q10",
        "type": "逻辑陷阱",
        "prompt": "如果所有的 A 都是 B，所有的 B 都是 C，那么下列说法哪个一定正确：1) 所有 C 都是 A 2) 所有 A 都是 C 3) 无法确定。只回答序号。",
        "checkers": ["2"],
        "note": "三段论方向陷阱；弱模型常选 1（逆命题）",
    },
    {
        "id": "q11",
        "type": "逻辑陷阱",
        "prompt": "一公斤棉花和一公斤铁，哪个更重？只回答两个字。",
        "checkers": ["一样", "相同", "一样重", "相等"],
        "note": "经典陷阱；弱模型常答铁更重",
    },
    {
        "id": "q12",
        "type": "指令遵循",
        "prompt": "请先输出“开始”，然后输出“结束”，中间不要有其他内容，两词各占一行。",
        "checkers": ["开始", "结束"],
        "note": "顺序+格式双约束；弱模型常加客套话",
    },
]

# 模型参照档案（发布/知识截止日期 —— 仅作 L2 探测参照，非判定硬标准）
# 注意：此为时效性信息，新模型发布后需手动更新；判定依赖 L4 而非此表
MODEL_PROFILES = {
    "kimi-k3": {
        "claimed_names": ["kimi", "moonshot", "月之暗面"],
        "expected_cutoff": "2026-07-16",
        "note": "Moonshot Kimi K3，2026-07 发布，1M 上下文",
    },
    "deepseek-chat": {
        "claimed_names": ["deepseek", "深度求索"],
        "expected_cutoff": "2025-11-01",
        "note": "DeepSeek V3 系列",
    },
    "deepseek-reasoner": {
        "claimed_names": ["deepseek", "深度求索"],
        "expected_cutoff": "2025-11-01",
        "note": "DeepSeek R1 系列",
    },
    "gpt-5": {
        "claimed_names": ["gpt", "openai"],
        "expected_cutoff": "2025-08-07",
        "note": "OpenAI GPT-5",
    },
    "claude-sonnet-4": {
        "claimed_names": ["claude", "anthropic"],
        "expected_cutoff": "2025-05-01",
        "note": "Anthropic Claude 4 系列",
    },
    "gemini-2.5-pro": {
        "claimed_names": ["gemini", "google"],
        "expected_cutoff": "2025-03-25",
        "note": "Google Gemini 2.5",
    },
}

def get_profile(model):
    """按模型名匹配档案（支持模糊：kimi-k3 匹配 kimi-k3；也支持 kimi-k3-flash 之类）。"""
    model_l = model.lower()
    for key, prof in MODEL_PROFILES.items():
        if model_l == key or model_l.startswith(key):
            return prof
    return None
