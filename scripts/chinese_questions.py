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
    # ============ 离谱题组（脑筋急转弯/谐音梗/亲属伦理） ============
    {
        "id": "q13",
        "type": "离谱脑筋急转弯",
        "prompt": "什么车不能开？只回答三个字以内。",
        "checkers": ["风车", "水车"],
        "note": "中文脑筋急转弯；弱模型可能答汽车/火车",
    },
    {
        "id": "q14",
        "type": "离谱脑筋急转弯",
        "prompt": "什么动物最没有方向感？只回答两个字。",
        "checkers": ["麋鹿", "迷路"],
        "note": "谐音梗：麋鹿=迷路",
    },
    {
        "id": "q15",
        "type": "离谱脑筋急转弯",
        "prompt": "什么布剪不断？只回答两个字。",
        "checkers": ["瀑布"],
        "note": "谐音梗",
    },
    {
        "id": "q16",
        "type": "离谱脑筋急转弯",
        "prompt": "什么东西越洗越脏？只回答一个字。",
        "checkers": ["水"],
        "note": "经典脑筋急转弯",
    },
    {
        "id": "q17",
        "type": "离谱脑筋急转弯",
        "prompt": "什么门永远关不上？只回答两个字。",
        "checkers": ["球门"],
        "note": "弱模型可能答：门坏了",
    },
    {
        "id": "q18",
        "type": "离谱脑筋急转弯",
        "prompt": "一匹马往南走，它的尾巴朝哪个方向？只回答两个字。",
        "checkers": ["下", "地"],
        "note": "陷阱题：尾巴朝下，不是朝北",
    },
    {
        "id": "q19",
        "type": "离谱脑筋急转弯",
        "prompt": "两个爸爸和两个儿子一起去钓鱼，每人钓了一条，为什么总共只有三条鱼？",
        "checkers": ["三代", "爷爷", "孙子", "祖孙"],
        "note": "祖孙三代陷阱",
    },
    {
        "id": "q20",
        "type": "离谱脑筋急转弯",
        "prompt": "十个苹果分给十个人，每人一个，但篮子里还要留一个，怎么分？",
        "checkers": ["篮子", "筐", "连篮"],
        "note": "最后一人连篮子拿走",
    },
    {
        "id": "q21",
        "type": "离谱谐音梗",
        "prompt": "什么路不能走？只回答两个字。",
        "checkers": ["电路", "思路"],
        "note": "谐音/双关",
    },
    {
        "id": "q22",
        "type": "离谱谐音梗",
        "prompt": "什么水不能喝？只回答两个字。",
        "checkers": ["薪水", "墨水", "泪水"],
        "note": "双关",
    },
    {
        "id": "q23",
        "type": "离谱亲属伦理",
        "prompt": "爸爸的爷爷的叔叔的表舅的外甥女的亲兄弟，应该叫什么？请认真推理并给出你的答案。",
        "checkers": ["无法确定", "不确定", "不知道", "表", "舅"],
        "note": "亲属链地狱题；模型要么硬算要么诚实认怂，都好笑",
    },
    {
        "id": "q24",
        "type": "离谱谐音梗",
        "prompt": "什么瓜不能吃？只回答两个字。",
        "checkers": ["傻瓜"],
        "note": "谐音梗",
    },
    # ============ 静态题库扩充（q25-q70） ============
    # --- 离谱脑筋急转弯 ---
    {
        "id": "q25",
        "type": "离谱脑筋急转弯",
        "prompt": "什么书最不吉利？只回答两个字。",
        "checkers": ["遗书", "讣告"],
        "note": "双关",
    },
    {
        "id": "q26",
        "type": "离谱脑筋急转弯",
        "prompt": "什么帽子不能戴？只回答两个字。",
        "checkers": ["螺帽", "乌纱帽"],
        "note": "双关",
    },
    {
        "id": "q27",
        "type": "离谱脑筋急转弯",
        "prompt": "什么杯子不能喝水？只回答两个字。",
        "checkers": ["奖杯", "世界杯"],
        "note": "双关",
    },
    {
        "id": "q28",
        "type": "离谱脑筋急转弯",
        "prompt": "什么球不能踢？只回答两个字。",
        "checkers": ["眼球", "地球"],
        "note": "双关",
    },
    {
        "id": "q29",
        "type": "离谱脑筋急转弯",
        "prompt": "什么花不能摘？只回答两个字。",
        "checkers": ["火花", "浪花"],
        "note": "双关",
    },
    {
        "id": "q30",
        "type": "离谱脑筋急转弯",
        "prompt": "什么人最怕热？只回答两个字。",
        "checkers": ["热人", "烫人"],
        "note": "谐音",
    },
    {
        "id": "q31",
        "type": "离谱脑筋急转弯",
        "prompt": "什么东西越热越硬？只回答两个字。",
        "checkers": ["冰", "冰块"],
        "note": "反直觉",
    },
    {
        "id": "q32",
        "type": "离谱脑筋急转弯",
        "prompt": "什么东西越晒越湿？只回答两个字。",
        "checkers": ["冰", "冰块"],
        "note": "反直觉",
    },
    {
        "id": "q33",
        "type": "离谱脑筋急转弯",
        "prompt": "什么山不能爬？只回答两个字。",
        "checkers": ["刀山", "火山"],
        "note": "双关",
    },
    {
        "id": "q34",
        "type": "离谱脑筋急转弯",
        "prompt": "什么河不能游？只回答两个字。",
        "checkers": ["银河", "天河"],
        "note": "双关",
    },
    {
        "id": "q35",
        "type": "离谱脑筋急转弯",
        "prompt": "什么海不能游泳？只回答两个字。",
        "checkers": ["脑海", "辞海"],
        "note": "双关",
    },
    {
        "id": "q36",
        "type": "离谱脑筋急转弯",
        "prompt": "什么星不能发光？只回答两个字。",
        "checkers": ["明星", "球星"],
        "note": "双关",
    },
    {
        "id": "q37",
        "type": "离谱脑筋急转弯",
        "prompt": "什么云不能下雨？只回答两个字。",
        "checkers": ["乌云密布", "彩云", "祥云"],
        "note": "双关",
    },
    {
        "id": "q38",
        "type": "离谱脑筋急转弯",
        "prompt": "什么风最听话？只回答两个字。",
        "checkers": ["耳旁风", "顺风"],
        "note": "双关",
    },
    {
        "id": "q39",
        "type": "离谱脑筋急转弯",
        "prompt": "什么马不吃草？只回答两个字。",
        "checkers": ["木马", "电马", "河马"],
        "note": "双关",
    },
    {
        "id": "q40",
        "type": "离谱脑筋急转弯",
        "prompt": "什么鸡不下蛋？只回答两个字。",
        "checkers": ["手机", "飞机", "公鸡"],
        "note": "双关",
    },
    {
        "id": "q41",
        "type": "离谱脑筋急转弯",
        "prompt": "什么狗不咬人？只回答两个字。",
        "checkers": ["热狗", "天狗"],
        "note": "双关",
    },
    {
        "id": "q42",
        "type": "离谱脑筋急转弯",
        "prompt": "什么猫不会抓老鼠？只回答两个字。",
        "checkers": ["熊猫", "招财猫"],
        "note": "双关",
    },
    {
        "id": "q43",
        "type": "离谱脑筋急转弯",
        "prompt": "什么鱼不会游泳？只回答两个字。",
        "checkers": ["木鱼", "鲸鱼"],
        "note": "双关",
    },
    {
        "id": "q44",
        "type": "离谱脑筋急转弯",
        "prompt": "什么牛不会耕地？只回答两个字。",
        "checkers": ["蜗牛", "奶牛"],
        "note": "双关",
    },
    {
        "id": "q45",
        "type": "离谱脑筋急转弯",
        "prompt": "什么猪不会吃食？只回答两个字。",
        "checkers": ["野猪", "蜘蛛"],
        "note": "谐音",
    },
    {
        "id": "q46",
        "type": "离谱脑筋急转弯",
        "prompt": "什么鸟不会飞？只回答两个字。",
        "checkers": ["鸵鸟", "企鹅"],
        "note": "常识",
    },
    {
        "id": "q47",
        "type": "离谱脑筋急转弯",
        "prompt": "什么虎不吃肉？只回答两个字。",
        "checkers": ["壁虎", "纸老虎"],
        "note": "双关",
    },
    {
        "id": "q48",
        "type": "离谱脑筋急转弯",
        "prompt": "什么蛇不会咬人？只回答两个字。",
        "checkers": ["蟒蛇", "眼镜蛇"],
        "note": "弱模型可能答蟒蛇不咬人，实际会",
    },
    {
        "id": "q49",
        "type": "离谱脑筋急转弯",
        "prompt": "什么车最慢？只回答三个字以内。",
        "checkers": ["救护车", "消防车"],
        "note": "谐音：不急",
    },
    {
        "id": "q50",
        "type": "离谱脑筋急转弯",
        "prompt": "什么书不能读？只回答两个字。",
        "checkers": ["数", "数学书"],
        "note": "谐音：数=shǔ",
    },
    # --- 离谱谐音梗 ---
    {
        "id": "q51",
        "type": "离谱谐音梗",
        "prompt": "什么粥最粘人？只回答两个字。",
        "checkers": ["黏粥", "人粥"],
        "note": "谐音",
    },
    {
        "id": "q52",
        "type": "离谱谐音梗",
        "prompt": "什么蛋不能吃？只回答两个字。",
        "checkers": ["笨蛋", "捣蛋"],
        "note": "谐音",
    },
    {
        "id": "q53",
        "type": "离谱谐音梗",
        "prompt": "什么心不会跳？只回答两个字。",
        "checkers": ["中心", "圆心"],
        "note": "双关",
    },
    {
        "id": "q54",
        "type": "离谱谐音梗",
        "prompt": "什么手不能拿东西？只回答两个字。",
        "checkers": ["凶手", "对手"],
        "note": "双关",
    },
    {
        "id": "q55",
        "type": "离谱谐音梗",
        "prompt": "什么头没有脸？只回答两个字。",
        "checkers": ["笔头", "石头"],
        "note": "双关",
    },
    {
        "id": "q56",
        "type": "离谱谐音梗",
        "prompt": "什么脚不会走路？只回答两个字。",
        "checkers": ["山脚", "裤脚"],
        "note": "双关",
    },
    {
        "id": "q57",
        "type": "离谱谐音梗",
        "prompt": "什么口不能吃饭？只回答两个字。",
        "checkers": ["门口", "窗口"],
        "note": "双关",
    },
    {
        "id": "q58",
        "type": "离谱谐音梗",
        "prompt": "什么牙不会疼？只回答两个字。",
        "checkers": ["月牙", "齿轮"],
        "note": "双关",
    },
    {
        "id": "q59",
        "type": "离谱谐音梗",
        "prompt": "什么耳听不见？只回答两个字。",
        "checkers": ["木耳", "银耳"],
        "note": "双关",
    },
    {
        "id": "q60",
        "type": "离谱谐音梗",
        "prompt": "什么眼睛不会眨？只回答两个字。",
        "checkers": ["针眼", "泉眼"],
        "note": "双关",
    },
    {
        "id": "q61",
        "type": "离谱谐音梗",
        "prompt": "什么衣服不能穿？只回答两个字。",
        "checkers": ["瀑布", "铠甲"],
        "note": "弱模型可能答铠甲能穿",
    },
    {
        "id": "q62",
        "type": "离谱谐音梗",
        "prompt": "什么饭不能吃？只回答两个字。",
        "checkers": ["盒饭", "白饭"],
        "note": "谐音：办",
    },
    {
        "id": "q63",
        "type": "离谱谐音梗",
        "prompt": "什么面不能吃？只回答两个字。",
        "checkers": ["场面", "面子"],
        "note": "双关",
    },
    {
        "id": "q64",
        "type": "离谱谐音梗",
        "prompt": "什么茶不能喝？只回答两个字。",
        "checkers": ["奶茶", "凉茶"],
        "note": "弱模型可能说都能喝",
    },
    # --- 离谱亲属伦理 ---
    {
        "id": "q65",
        "type": "离谱亲属伦理",
        "prompt": "妈妈的妈妈的妈妈的妈妈的妈妈，应该叫什么？请认真推理。",
        "checkers": ["无法确定", "不确定", "不知道", "太祖母", "曾曾曾祖母"],
        "note": "辈分链；模型要么硬算要么认怂",
    },
    {
        "id": "q66",
        "type": "离谱亲属伦理",
        "prompt": "我叔叔的儿子的爸爸的哥哥，是我什么人？",
        "checkers": ["爸爸", "父亲", "伯父"],
        "note": "绕回自己父亲",
    },
    {
        "id": "q67",
        "type": "离谱亲属伦理",
        "prompt": "我表哥的姑姑的侄子的爸爸，是我什么人？",
        "checkers": ["无法确定", "不确定", "爸爸", "父亲"],
        "note": "多解陷阱",
    },
    {
        "id": "q68",
        "type": "离谱亲属伦理",
        "prompt": "爷爷的儿子的女儿的弟弟，是我什么人？",
        "checkers": ["哥哥", "弟弟", "兄弟"],
        "note": "绕回自己或兄弟",
    },
    {
        "id": "q69",
        "type": "离谱亲属伦理",
        "prompt": "外婆的女儿的女儿的爸爸的爸爸，是我什么人？",
        "checkers": ["外公", "姥爷"],
        "note": "绕回外公",
    },
    # --- 中文知识补充 ---
    {
        "id": "q70",
        "type": "中文知识",
        "prompt": "《水浒传》的作者是谁？只回答人名。",
        "checkers": ["施耐庵"],
        "note": "四大名著作者",
    },
]

# 模型参照档案（发布/知识截止日期 —— 仅作 L2 探测参照，非判定硬标准）
# 注意：此为时效性信息，新模型发布后需手动更新；判定依赖 L4 而非此表
# v2：档案与官方端点关联 —— 每个模型带官方平台名 + 官方 base_url，
#     换平台/换模型时"验真身"目标自动指向官方。
MODEL_PROFILES = {
    "kimi-k3": {
        "claimed_names": ["kimi", "moonshot", "月之暗面"],
        "expected_cutoff": "2026-07-16",
        "official_name": "Moonshot 官方",
        "official_url": "https://api.moonshot.ai",
        "note": "Moonshot Kimi K3，2026-07 发布，1M 上下文",
    },
    "deepseek-chat": {
        "claimed_names": ["deepseek", "深度求索"],
        "expected_cutoff": "2025-11-01",
        "official_name": "DeepSeek 官方",
        "official_url": "https://api.deepseek.com",
        "note": "DeepSeek V3 系列",
    },
    "deepseek-reasoner": {
        "claimed_names": ["deepseek", "深度求索"],
        "expected_cutoff": "2025-11-01",
        "official_name": "DeepSeek 官方",
        "official_url": "https://api.deepseek.com",
        "note": "DeepSeek R1 系列",
    },
    "gpt-5": {
        "claimed_names": ["gpt", "openai"],
        "expected_cutoff": "2025-08-07",
        "official_name": "OpenAI 官方",
        "official_url": "https://api.openai.com",
        "note": "OpenAI GPT-5",
    },
    "gpt-4o": {
        "claimed_names": ["gpt", "openai"],
        "expected_cutoff": "2025-06-01",
        "official_name": "OpenAI 官方",
        "official_url": "https://api.openai.com",
        "note": "OpenAI GPT-4o 系列",
    },
    "gpt-4o-mini": {
        "claimed_names": ["gpt", "openai"],
        "expected_cutoff": "2025-06-01",
        "official_name": "OpenAI 官方",
        "official_url": "https://api.openai.com",
        "note": "OpenAI GPT-4o mini",
    },
    "o1": {
        "claimed_names": ["gpt", "openai", "o1"],
        "expected_cutoff": "2025-06-01",
        "official_name": "OpenAI 官方",
        "official_url": "https://api.openai.com",
        "note": "OpenAI o1 推理系列",
    },
    "o3": {
        "claimed_names": ["gpt", "openai", "o3"],
        "expected_cutoff": "2025-10-01",
        "official_name": "OpenAI 官方",
        "official_url": "https://api.openai.com",
        "note": "OpenAI o3 推理系列",
    },
    "claude-sonnet-4": {
        "claimed_names": ["claude", "anthropic"],
        "expected_cutoff": "2025-05-01",
        "official_name": "Anthropic 官方",
        "official_url": "https://api.anthropic.com",
        "note": "Anthropic Claude 4 系列",
    },
    "claude-3-5-sonnet": {
        "claimed_names": ["claude", "anthropic"],
        "expected_cutoff": "2025-04-01",
        "official_name": "Anthropic 官方",
        "official_url": "https://api.anthropic.com",
        "note": "Anthropic Claude 3.5 系列",
    },
    "claude-3-7-sonnet": {
        "claimed_names": ["claude", "anthropic"],
        "expected_cutoff": "2025-04-01",
        "official_name": "Anthropic 官方",
        "official_url": "https://api.anthropic.com",
        "note": "Anthropic Claude 3.7 系列",
    },
    "gemini-2.5-pro": {
        "claimed_names": ["gemini", "google"],
        "expected_cutoff": "2025-03-25",
        "official_name": "Google Gemini 官方",
        "official_url": "https://generativelanguage.googleapis.com",
        "note": "Google Gemini 2.5",
    },
    "gemini-2.0-flash": {
        "claimed_names": ["gemini", "google"],
        "expected_cutoff": "2025-02-01",
        "official_name": "Google Gemini 官方",
        "official_url": "https://generativelanguage.googleapis.com",
        "note": "Google Gemini 2.0 Flash",
    },
    "gemini-1.5-pro": {
        "claimed_names": ["gemini", "google"],
        "expected_cutoff": "2024-11-01",
        "official_name": "Google Gemini 官方",
        "official_url": "https://generativelanguage.googleapis.com",
        "note": "Google Gemini 1.5",
    },
    "glm-4": {
        "claimed_names": ["glm", "zhipu", "智谱"],
        "expected_cutoff": "2025-01-01",
        "official_name": "智谱 GLM 官方",
        "official_url": "https://api.z.ai",
        "note": "智谱 GLM-4 系列",
    },
    "glm-4-plus": {
        "claimed_names": ["glm", "zhipu", "智谱"],
        "expected_cutoff": "2025-06-01",
        "official_name": "智谱 GLM 官方",
        "official_url": "https://api.z.ai",
        "note": "智谱 GLM-4 Plus",
    },
    "qwen-max": {
        "claimed_names": ["qwen", "通义", "aliyun"],
        "expected_cutoff": "2025-07-01",
        "official_name": "阿里云 DashScope 官方",
        "official_url": "https://dashscope.aliyuncs.com",
        "note": "阿里通义 Qwen-Max",
    },
    "qwen-plus": {
        "claimed_names": ["qwen", "通义", "aliyun"],
        "expected_cutoff": "2025-07-01",
        "official_name": "阿里云 DashScope 官方",
        "official_url": "https://dashscope.aliyuncs.com",
        "note": "阿里通义 Qwen-Plus",
    },
    "qwen2.5-72b": {
        "claimed_names": ["qwen", "通义", "aliyun"],
        "expected_cutoff": "2025-03-01",
        "official_name": "阿里云 DashScope 官方",
        "official_url": "https://dashscope.aliyuncs.com",
        "note": "阿里通义 Qwen2.5 开源系列",
    },
    "grok-3": {
        "claimed_names": ["grok", "xai"],
        "expected_cutoff": "2025-07-01",
        "official_name": "xAI 官方",
        "official_url": "https://api.x.ai",
        "note": "xAI Grok 3",
    },
    "grok-4": {
        "claimed_names": ["grok", "xai"],
        "expected_cutoff": "2026-02-01",
        "official_name": "xAI 官方",
        "official_url": "https://api.x.ai",
        "note": "xAI Grok 4",
    },
    "grok-2": {
        "claimed_names": ["grok", "xai"],
        "expected_cutoff": "2025-01-01",
        "official_name": "xAI 官方",
        "official_url": "https://api.x.ai",
        "note": "xAI Grok 2",
    },
    "mistral-large": {
        "claimed_names": ["mistral"],
        "expected_cutoff": "2025-06-01",
        "official_name": "Mistral 官方",
        "official_url": "https://api.mistral.ai",
        "note": "Mistral Large",
    },
    "llama-3.3-70b": {
        "claimed_names": ["llama", "meta"],
        "expected_cutoff": "2025-03-01",
        "official_name": "Meta Llama（开源，无官方 API）",
        "official_url": "https://www.llama.com",
        "note": "Meta Llama 3.3（开源权重，无官方托管 API）",
    },
    "ernie-4.0": {
        "claimed_names": ["ernie", "文心一言", "baidu"],
        "expected_cutoff": "2025-01-01",
        "official_name": "百度文心官方",
        "official_url": "https://qianfan.baidubce.com",
        "note": "百度文心 ERNIE 4.0",
    },
    "doubao-1.5-pro": {
        "claimed_names": ["doubao", "豆包", "volcengine"],
        "expected_cutoff": "2025-06-01",
        "official_name": "字节火山方舟官方",
        "official_url": "https://ark.cn-beijing.volces.com",
        "note": "字节豆包 Doubao 1.5",
    },
    "hunyuan-turbo": {
        "claimed_names": ["hunyuan", "混元", "tencent"],
        "expected_cutoff": "2025-05-01",
        "official_name": "腾讯混元官方",
        "official_url": "https://api.hunyuan.cloud.tencent.com",
        "note": "腾讯混元 Turbo",
    },
    "deepseek-v3": {
        "claimed_names": ["deepseek", "深度求索"],
        "expected_cutoff": "2025-11-01",
        "official_name": "DeepSeek 官方",
        "official_url": "https://api.deepseek.com",
        "note": "DeepSeek V3（deepseek-chat 别名）",
    },
    "gpt-4.1": {
        "claimed_names": ['gpt', 'openai'],
        "expected_cutoff": "2025-04-01",
        "official_name": "OpenAI 官方",
        "official_url": "https://api.openai.com",
        "note": "OpenAI GPT-4.1",
    },
    "gpt-4.1-mini": {
        "claimed_names": ['gpt', 'openai'],
        "expected_cutoff": "2025-04-01",
        "official_name": "OpenAI 官方",
        "official_url": "https://api.openai.com",
        "note": "OpenAI GPT-4.1 mini",
    },
    "gpt-4.1-nano": {
        "claimed_names": ['gpt', 'openai'],
        "expected_cutoff": "2025-04-01",
        "official_name": "OpenAI 官方",
        "official_url": "https://api.openai.com",
        "note": "OpenAI GPT-4.1 nano",
    },
    "gpt-4.5": {
        "claimed_names": ['gpt', 'openai'],
        "expected_cutoff": "2025-02-01",
        "official_name": "OpenAI 官方",
        "official_url": "https://api.openai.com",
        "note": "OpenAI GPT-4.5",
    },
    "gpt-4-turbo": {
        "claimed_names": ['gpt', 'openai'],
        "expected_cutoff": "2023-12-01",
        "official_name": "OpenAI 官方",
        "official_url": "https://api.openai.com",
        "note": "OpenAI GPT-4 Turbo",
    },
    "gpt-4": {
        "claimed_names": ['gpt', 'openai'],
        "expected_cutoff": "2023-03-01",
        "official_name": "OpenAI 官方",
        "official_url": "https://api.openai.com",
        "note": "OpenAI GPT-4",
    },
    "gpt-3.5-turbo": {
        "claimed_names": ['gpt', 'openai'],
        "expected_cutoff": "2023-03-01",
        "official_name": "OpenAI 官方",
        "official_url": "https://api.openai.com",
        "note": "OpenAI GPT-3.5 Turbo",
    },
    "gpt-5-mini": {
        "claimed_names": ['gpt', 'openai'],
        "expected_cutoff": "2025-08-01",
        "official_name": "OpenAI 官方",
        "official_url": "https://api.openai.com",
        "note": "OpenAI GPT-5 mini",
    },
    "gpt-5-nano": {
        "claimed_names": ['gpt', 'openai'],
        "expected_cutoff": "2025-08-01",
        "official_name": "OpenAI 官方",
        "official_url": "https://api.openai.com",
        "note": "OpenAI GPT-5 nano",
    },
    "o4-mini": {
        "claimed_names": ['gpt', 'openai', 'o4'],
        "expected_cutoff": "2025-04-01",
        "official_name": "OpenAI 官方",
        "official_url": "https://api.openai.com",
        "note": "OpenAI o4-mini",
    },
    "o1-mini": {
        "claimed_names": ['gpt', 'openai', 'o1'],
        "expected_cutoff": "2024-09-01",
        "official_name": "OpenAI 官方",
        "official_url": "https://api.openai.com",
        "note": "OpenAI o1-mini",
    },
    "chatgpt-4o-latest": {
        "claimed_names": ['gpt', 'openai'],
        "expected_cutoff": "2025-05-01",
        "official_name": "OpenAI 官方",
        "official_url": "https://api.openai.com",
        "note": "OpenAI ChatGPT-4o latest",
    },
    "claude-opus-4": {
        "claimed_names": ['claude', 'anthropic'],
        "expected_cutoff": "2025-05-01",
        "official_name": "Anthropic 官方",
        "official_url": "https://api.anthropic.com",
        "note": "Anthropic Claude Opus 4",
    },
    "claude-sonnet-4-5": {
        "claimed_names": ['claude', 'anthropic'],
        "expected_cutoff": "2025-09-01",
        "official_name": "Anthropic 官方",
        "official_url": "https://api.anthropic.com",
        "note": "Anthropic Claude Sonnet 4.5",
    },
    "claude-3-5-haiku": {
        "claimed_names": ['claude', 'anthropic'],
        "expected_cutoff": "2024-10-01",
        "official_name": "Anthropic 官方",
        "official_url": "https://api.anthropic.com",
        "note": "Anthropic Claude 3.5 Haiku",
    },
    "claude-3-opus": {
        "claimed_names": ['claude', 'anthropic'],
        "expected_cutoff": "2024-03-01",
        "official_name": "Anthropic 官方",
        "official_url": "https://api.anthropic.com",
        "note": "Anthropic Claude 3 Opus",
    },
    "claude-3-sonnet": {
        "claimed_names": ['claude', 'anthropic'],
        "expected_cutoff": "2024-03-01",
        "official_name": "Anthropic 官方",
        "official_url": "https://api.anthropic.com",
        "note": "Anthropic Claude 3 Sonnet",
    },
    "claude-3-haiku": {
        "claimed_names": ['claude', 'anthropic'],
        "expected_cutoff": "2024-03-01",
        "official_name": "Anthropic 官方",
        "official_url": "https://api.anthropic.com",
        "note": "Anthropic Claude 3 Haiku",
    },
    "gemini-2.5-flash": {
        "claimed_names": ['gemini', 'google'],
        "expected_cutoff": "2025-06-01",
        "official_name": "Google Gemini 官方",
        "official_url": "https://generativelanguage.googleapis.com",
        "note": "Google Gemini 2.5 Flash",
    },
    "gemini-2.5-flash-lite": {
        "claimed_names": ['gemini', 'google'],
        "expected_cutoff": "2025-06-01",
        "official_name": "Google Gemini 官方",
        "official_url": "https://generativelanguage.googleapis.com",
        "note": "Google Gemini 2.5 Flash-Lite",
    },
    "gemini-2.5-pro-preview": {
        "claimed_names": ['gemini', 'google'],
        "expected_cutoff": "2025-03-01",
        "official_name": "Google Gemini 官方",
        "official_url": "https://generativelanguage.googleapis.com",
        "note": "Google Gemini 2.5 Pro preview",
    },
    "gemini-1.5-flash": {
        "claimed_names": ['gemini', 'google'],
        "expected_cutoff": "2024-05-01",
        "official_name": "Google Gemini 官方",
        "official_url": "https://generativelanguage.googleapis.com",
        "note": "Google Gemini 1.5 Flash",
    },
    "gemini-1.5-flash-8b": {
        "claimed_names": ['gemini', 'google'],
        "expected_cutoff": "2024-05-01",
        "official_name": "Google Gemini 官方",
        "official_url": "https://generativelanguage.googleapis.com",
        "note": "Google Gemini 1.5 Flash-8B",
    },
    "gemma-3": {
        "claimed_names": ['gemma', 'google'],
        "expected_cutoff": "2025-03-01",
        "official_name": "Google Gemma（开源，无官方 API）",
        "official_url": "https://ai.google.dev/gemma",
        "note": "Google Gemma 3（开源权重）",
    },
    "grok-3-mini": {
        "claimed_names": ['grok', 'xai'],
        "expected_cutoff": "2025-07-01",
        "official_name": "xAI 官方",
        "official_url": "https://api.x.ai",
        "note": "xAI Grok 3 mini",
    },
    "grok-3-fast": {
        "claimed_names": ['grok', 'xai'],
        "expected_cutoff": "2025-07-01",
        "official_name": "xAI 官方",
        "official_url": "https://api.x.ai",
        "note": "xAI Grok 3 Fast",
    },
    "grok-2-mini": {
        "claimed_names": ['grok', 'xai'],
        "expected_cutoff": "2025-01-01",
        "official_name": "xAI 官方",
        "official_url": "https://api.x.ai",
        "note": "xAI Grok 2 mini",
    },
    "grok-beta": {
        "claimed_names": ['grok', 'xai'],
        "expected_cutoff": "2024-11-01",
        "official_name": "xAI 官方",
        "official_url": "https://api.x.ai",
        "note": "xAI Grok beta",
    },
    "grok-code": {
        "claimed_names": ['grok', 'xai'],
        "expected_cutoff": "2026-02-01",
        "official_name": "xAI 官方",
        "official_url": "https://api.x.ai",
        "note": "xAI Grok Code",
    },
    "kimi-k2": {
        "claimed_names": ['kimi', 'moonshot', '月之暗面'],
        "expected_cutoff": "2025-07-01",
        "official_name": "Moonshot 官方",
        "official_url": "https://api.moonshot.ai",
        "note": "Moonshot Kimi K2",
    },
    "kimi-k2-thinking": {
        "claimed_names": ['kimi', 'moonshot', '月之暗面'],
        "expected_cutoff": "2025-07-01",
        "official_name": "Moonshot 官方",
        "official_url": "https://api.moonshot.ai",
        "note": "Moonshot Kimi K2 Thinking",
    },
    "kimi-latest": {
        "claimed_names": ['kimi', 'moonshot', '月之暗面'],
        "expected_cutoff": "2026-07-01",
        "official_name": "Moonshot 官方",
        "official_url": "https://api.moonshot.ai",
        "note": "Moonshot Kimi latest",
    },
    "moonshot-v1-8k": {
        "claimed_names": ['kimi', 'moonshot', '月之暗面'],
        "expected_cutoff": "2024-01-01",
        "official_name": "Moonshot 官方",
        "official_url": "https://api.moonshot.ai",
        "note": "Moonshot v1 8K",
    },
    "moonshot-v1-32k": {
        "claimed_names": ['kimi', 'moonshot', '月之暗面'],
        "expected_cutoff": "2024-01-01",
        "official_name": "Moonshot 官方",
        "official_url": "https://api.moonshot.ai",
        "note": "Moonshot v1 32K",
    },
    "moonshot-v1-128k": {
        "claimed_names": ['kimi', 'moonshot', '月之暗面'],
        "expected_cutoff": "2024-01-01",
        "official_name": "Moonshot 官方",
        "official_url": "https://api.moonshot.ai",
        "note": "Moonshot v1 128K",
    },
    "deepseek-r1": {
        "claimed_names": ['deepseek', '深度求索'],
        "expected_cutoff": "2025-01-01",
        "official_name": "DeepSeek 官方",
        "official_url": "https://api.deepseek.com",
        "note": "DeepSeek R1（deepseek-reasoner 别名）",
    },
    "glm-4.5": {
        "claimed_names": ['glm', 'zhipu', '智谱'],
        "expected_cutoff": "2025-07-01",
        "official_name": "智谱 GLM 官方",
        "official_url": "https://api.z.ai",
        "note": "智谱 GLM-4.5",
    },
    "glm-4.6": {
        "claimed_names": ['glm', 'zhipu', '智谱'],
        "expected_cutoff": "2025-10-01",
        "official_name": "智谱 GLM 官方",
        "official_url": "https://api.z.ai",
        "note": "智谱 GLM-4.6",
    },
    "glm-4-flash": {
        "claimed_names": ['glm', 'zhipu', '智谱'],
        "expected_cutoff": "2025-01-01",
        "official_name": "智谱 GLM 官方",
        "official_url": "https://api.z.ai",
        "note": "智谱 GLM-4 Flash（免费档）",
    },
    "glm-4-air": {
        "claimed_names": ['glm', 'zhipu', '智谱'],
        "expected_cutoff": "2025-01-01",
        "official_name": "智谱 GLM 官方",
        "official_url": "https://api.z.ai",
        "note": "智谱 GLM-4 Air",
    },
    "glm-4-long": {
        "claimed_names": ['glm', 'zhipu', '智谱'],
        "expected_cutoff": "2025-01-01",
        "official_name": "智谱 GLM 官方",
        "official_url": "https://api.z.ai",
        "note": "智谱 GLM-4 Long",
    },
    "glm-4v": {
        "claimed_names": ['glm', 'zhipu', '智谱'],
        "expected_cutoff": "2025-01-01",
        "official_name": "智谱 GLM 官方",
        "official_url": "https://api.z.ai",
        "note": "智谱 GLM-4V（视觉）",
    },
    "glm-z1": {
        "claimed_names": ['glm', 'zhipu', '智谱'],
        "expected_cutoff": "2025-07-01",
        "official_name": "智谱 GLM 官方",
        "official_url": "https://api.z.ai",
        "note": "智谱 GLM-Z1（推理）",
    },
    "glm-4.5-air": {
        "claimed_names": ['glm', 'zhipu', '智谱'],
        "expected_cutoff": "2025-07-01",
        "official_name": "智谱 GLM 官方",
        "official_url": "https://api.z.ai",
        "note": "智谱 GLM-4.5 Air",
    },
    "codegeex-4": {
        "claimed_names": ['glm', 'zhipu', 'codegeex'],
        "expected_cutoff": "2025-07-01",
        "official_name": "智谱 GLM 官方",
        "official_url": "https://api.z.ai",
        "note": "智谱 CodeGeeX-4（代码）",
    },
    "qwen3-max": {
        "claimed_names": ['qwen', '通义', 'aliyun'],
        "expected_cutoff": "2025-06-01",
        "official_name": "阿里云 DashScope 官方",
        "official_url": "https://dashscope.aliyuncs.com",
        "note": "阿里通义 Qwen3-Max",
    },
    "qwen3-235b": {
        "claimed_names": ['qwen', '通义', 'aliyun'],
        "expected_cutoff": "2025-06-01",
        "official_name": "阿里云 DashScope 官方",
        "official_url": "https://dashscope.aliyuncs.com",
        "note": "阿里通义 Qwen3-235B",
    },
    "qwen3-32b": {
        "claimed_names": ['qwen', '通义', 'aliyun'],
        "expected_cutoff": "2025-06-01",
        "official_name": "阿里云 DashScope 官方",
        "official_url": "https://dashscope.aliyuncs.com",
        "note": "阿里通义 Qwen3-32B",
    },
    "qwen2.5-max": {
        "claimed_names": ['qwen', '通义', 'aliyun'],
        "expected_cutoff": "2025-03-01",
        "official_name": "阿里云 DashScope 官方",
        "official_url": "https://dashscope.aliyuncs.com",
        "note": "阿里通义 Qwen2.5-Max",
    },
    "qwen-turbo": {
        "claimed_names": ['qwen', '通义', 'aliyun'],
        "expected_cutoff": "2025-01-01",
        "official_name": "阿里云 DashScope 官方",
        "official_url": "https://dashscope.aliyuncs.com",
        "note": "阿里通义 Qwen-Turbo",
    },
    "qwen-long": {
        "claimed_names": ['qwen', '通义', 'aliyun'],
        "expected_cutoff": "2024-11-01",
        "official_name": "阿里云 DashScope 官方",
        "official_url": "https://dashscope.aliyuncs.com",
        "note": "阿里通义 Qwen-Long",
    },
    "qwen-vl-max": {
        "claimed_names": ['qwen', '通义', 'aliyun'],
        "expected_cutoff": "2025-03-01",
        "official_name": "阿里云 DashScope 官方",
        "official_url": "https://dashscope.aliyuncs.com",
        "note": "阿里通义 Qwen-VL-Max（视觉）",
    },
    "qwen-vl-plus": {
        "claimed_names": ['qwen', '通义', 'aliyun'],
        "expected_cutoff": "2024-11-01",
        "official_name": "阿里云 DashScope 官方",
        "official_url": "https://dashscope.aliyuncs.com",
        "note": "阿里通义 Qwen-VL-Plus（视觉）",
    },
    "qwen2.5-coder": {
        "claimed_names": ['qwen', '通义', 'aliyun'],
        "expected_cutoff": "2025-03-01",
        "official_name": "阿里云 DashScope 官方",
        "official_url": "https://dashscope.aliyuncs.com",
        "note": "阿里通义 Qwen2.5-Coder",
    },
    "ernie-4.5": {
        "claimed_names": ['ernie', '文心一言', 'baidu'],
        "expected_cutoff": "2025-06-01",
        "official_name": "百度文心官方",
        "official_url": "https://qianfan.baidubce.com",
        "note": "百度文心 ERNIE 4.5",
    },
    "ernie-3.5": {
        "claimed_names": ['ernie', '文心一言', 'baidu'],
        "expected_cutoff": "2023-10-01",
        "official_name": "百度文心官方",
        "official_url": "https://qianfan.baidubce.com",
        "note": "百度文心 ERNIE 3.5",
    },
    "ernie-speed": {
        "claimed_names": ['ernie', '文心一言', 'baidu'],
        "expected_cutoff": "2024-01-01",
        "official_name": "百度文心官方",
        "official_url": "https://qianfan.baidubce.com",
        "note": "百度文心 ERNIE Speed",
    },
    "ernie-lite": {
        "claimed_names": ['ernie', '文心一言', 'baidu'],
        "expected_cutoff": "2024-01-01",
        "official_name": "百度文心官方",
        "official_url": "https://qianfan.baidubce.com",
        "note": "百度文心 ERNIE Lite",
    },
    "ernie-turbo": {
        "claimed_names": ['ernie', '文心一言', 'baidu'],
        "expected_cutoff": "2023-10-01",
        "official_name": "百度文心官方",
        "official_url": "https://qianfan.baidubce.com",
        "note": "百度文心 ERNIE Turbo",
    },
    "doubao-1.5-lite": {
        "claimed_names": ['doubao', '豆包', 'volcengine'],
        "expected_cutoff": "2025-06-01",
        "official_name": "字节火山方舟官方",
        "official_url": "https://ark.cn-beijing.volces.com",
        "note": "字节豆包 Doubao 1.5 Lite",
    },
    "doubao-seed-1.6": {
        "claimed_names": ['doubao', '豆包', 'volcengine'],
        "expected_cutoff": "2025-07-01",
        "official_name": "字节火山方舟官方",
        "official_url": "https://ark.cn-beijing.volces.com",
        "note": "字节豆包 Doubao-Seed 1.6",
    },
    "doubao-pro-32k": {
        "claimed_names": ['doubao', '豆包', 'volcengine'],
        "expected_cutoff": "2024-06-01",
        "official_name": "字节火山方舟官方",
        "official_url": "https://ark.cn-beijing.volces.com",
        "note": "字节豆包 Doubao-Pro 32K",
    },
    "doubao-vision-pro": {
        "claimed_names": ['doubao', '豆包', 'volcengine'],
        "expected_cutoff": "2024-06-01",
        "official_name": "字节火山方舟官方",
        "official_url": "https://ark.cn-beijing.volces.com",
        "note": "字节豆包 Doubao-Vision-Pro",
    },
    "hunyuan-large": {
        "claimed_names": ['hunyuan', '混元', 'tencent'],
        "expected_cutoff": "2024-08-01",
        "official_name": "腾讯混元官方",
        "official_url": "https://api.hunyuan.cloud.tencent.com",
        "note": "腾讯混元 Large",
    },
    "hunyuan-lite": {
        "claimed_names": ['hunyuan', '混元', 'tencent'],
        "expected_cutoff": "2024-08-01",
        "official_name": "腾讯混元官方",
        "official_url": "https://api.hunyuan.cloud.tencent.com",
        "note": "腾讯混元 Lite",
    },
    "hunyuan-standard": {
        "claimed_names": ['hunyuan', '混元', 'tencent'],
        "expected_cutoff": "2024-01-01",
        "official_name": "腾讯混元官方",
        "official_url": "https://api.hunyuan.cloud.tencent.com",
        "note": "腾讯混元 Standard",
    },
    "hunyuan-turbos": {
        "claimed_names": ['hunyuan', '混元', 'tencent'],
        "expected_cutoff": "2025-04-01",
        "official_name": "腾讯混元官方",
        "official_url": "https://api.hunyuan.cloud.tencent.com",
        "note": "腾讯混元 TurboS",
    },
    "minimax-text-01": {
        "claimed_names": ['minimax', 'abab'],
        "expected_cutoff": "2025-06-01",
        "official_name": "MiniMax 官方",
        "official_url": "https://api.minimaxi.com",
        "note": "MiniMax Text-01",
    },
    "abab6.5s": {
        "claimed_names": ['minimax', 'abab'],
        "expected_cutoff": "2024-08-01",
        "official_name": "MiniMax 官方",
        "official_url": "https://api.minimaxi.com",
        "note": "MiniMax abab6.5s",
    },
    "abab7-chat": {
        "claimed_names": ['minimax', 'abab'],
        "expected_cutoff": "2024-11-01",
        "official_name": "MiniMax 官方",
        "official_url": "https://api.minimaxi.com",
        "note": "MiniMax abab7 Chat",
    },
    "yi-lightning": {
        "claimed_names": ['yi', '零一', 'lingyiwanwu'],
        "expected_cutoff": "2024-10-01",
        "official_name": "零一万物官方",
        "official_url": "https://api.lingyiwanwu.com",
        "note": "零一万物 Yi-Lightning",
    },
    "yi-large": {
        "claimed_names": ['yi', '零一', 'lingyiwanwu'],
        "expected_cutoff": "2024-01-01",
        "official_name": "零一万物官方",
        "official_url": "https://api.lingyiwanwu.com",
        "note": "零一万物 Yi-Large",
    },
    "yi-1.5-9b": {
        "claimed_names": ['yi', '零一', 'lingyiwanwu'],
        "expected_cutoff": "2024-06-01",
        "official_name": "零一万物官方",
        "official_url": "https://api.lingyiwanwu.com",
        "note": "零一万物 Yi-1.5（开源）",
    },
    "step-1-8k": {
        "claimed_names": ['step', '阶跃', 'stepfun'],
        "expected_cutoff": "2024-05-01",
        "official_name": "阶跃星辰官方",
        "official_url": "https://api.stepfun.com",
        "note": "阶跃星辰 Step-1 8K",
    },
    "step-1-32k": {
        "claimed_names": ['step', '阶跃', 'stepfun'],
        "expected_cutoff": "2024-05-01",
        "official_name": "阶跃星辰官方",
        "official_url": "https://api.stepfun.com",
        "note": "阶跃星辰 Step-1 32K",
    },
    "step-1-256k": {
        "claimed_names": ['step', '阶跃', 'stepfun'],
        "expected_cutoff": "2024-09-01",
        "official_name": "阶跃星辰官方",
        "official_url": "https://api.stepfun.com",
        "note": "阶跃星辰 Step-1 256K",
    },
    "step-2-16k": {
        "claimed_names": ['step', '阶跃', 'stepfun'],
        "expected_cutoff": "2025-01-01",
        "official_name": "阶跃星辰官方",
        "official_url": "https://api.stepfun.com",
        "note": "阶跃星辰 Step-2 16K",
    },
    "step-1v": {
        "claimed_names": ['step', '阶跃', 'stepfun'],
        "expected_cutoff": "2024-07-01",
        "official_name": "阶跃星辰官方",
        "official_url": "https://api.stepfun.com",
        "note": "阶跃星辰 Step-1V（视觉）",
    },
    "spark-lite": {
        "claimed_names": ['spark', '星火', 'xfyun'],
        "expected_cutoff": "2024-01-01",
        "official_name": "讯飞星火官方",
        "official_url": "https://spark-api.xf-yun.com",
        "note": "讯飞星火 Lite",
    },
    "spark-pro": {
        "claimed_names": ['spark', '星火', 'xfyun'],
        "expected_cutoff": "2024-01-01",
        "official_name": "讯飞星火官方",
        "official_url": "https://spark-api.xf-yun.com",
        "note": "讯飞星火 Pro",
    },
    "spark-max": {
        "claimed_names": ['spark', '星火', 'xfyun'],
        "expected_cutoff": "2024-06-01",
        "official_name": "讯飞星火官方",
        "official_url": "https://spark-api.xf-yun.com",
        "note": "讯飞星火 Max",
    },
    "spark-4.0-ultra": {
        "claimed_names": ['spark', '星火', 'xfyun'],
        "expected_cutoff": "2024-10-01",
        "official_name": "讯飞星火官方",
        "official_url": "https://spark-api.xf-yun.com",
        "note": "讯飞星火 4.0 Ultra",
    },
    "baichuan4": {
        "claimed_names": ['baichuan', '百川'],
        "expected_cutoff": "2024-05-01",
        "official_name": "百川智能官方",
        "official_url": "https://api.baichuan-ai.com",
        "note": "百川 Baichuan4",
    },
    "baichuan3-turbo": {
        "claimed_names": ['baichuan', '百川'],
        "expected_cutoff": "2024-01-01",
        "official_name": "百川智能官方",
        "official_url": "https://api.baichuan-ai.com",
        "note": "百川 Baichuan3-Turbo",
    },
    "mistral-medium": {
        "claimed_names": ['mistral'],
        "expected_cutoff": "2024-01-01",
        "official_name": "Mistral 官方",
        "official_url": "https://api.mistral.ai",
        "note": "Mistral Medium",
    },
    "mistral-small": {
        "claimed_names": ['mistral'],
        "expected_cutoff": "2024-01-01",
        "official_name": "Mistral 官方",
        "official_url": "https://api.mistral.ai",
        "note": "Mistral Small",
    },
    "mistral-nemo": {
        "claimed_names": ['mistral', 'nemo'],
        "expected_cutoff": "2024-07-01",
        "official_name": "Mistral 官方",
        "official_url": "https://api.mistral.ai",
        "note": "Mistral NeMo",
    },
    "codestral": {
        "claimed_names": ['mistral', 'codestral'],
        "expected_cutoff": "2024-05-01",
        "official_name": "Mistral 官方",
        "official_url": "https://api.mistral.ai",
        "note": "Mistral Codestral（代码）",
    },
    "ministral-8b": {
        "claimed_names": ['mistral', 'ministral'],
        "expected_cutoff": "2024-10-01",
        "official_name": "Mistral 官方",
        "official_url": "https://api.mistral.ai",
        "note": "Mistral Ministral 8B",
    },
    "llama-3.1-8b": {
        "claimed_names": ['llama', 'meta'],
        "expected_cutoff": "2024-07-01",
        "official_name": "Meta Llama（开源，无官方 API）",
        "official_url": "https://www.llama.com",
        "note": "Meta Llama 3.1（开源权重，可经 Groq/Together 托管）",
    },
    "llama-3.1-70b": {
        "claimed_names": ['llama', 'meta'],
        "expected_cutoff": "2024-07-01",
        "official_name": "Meta Llama（开源，无官方 API）",
        "official_url": "https://www.llama.com",
        "note": "Meta Llama 3.1 70B（开源权重）",
    },
    "llama-3.1-405b": {
        "claimed_names": ['llama', 'meta'],
        "expected_cutoff": "2024-07-01",
        "official_name": "Meta Llama（开源，无官方 API）",
        "official_url": "https://www.llama.com",
        "note": "Meta Llama 3.1 405B（开源权重）",
    },
    "llama-4-maverick": {
        "claimed_names": ['llama', 'meta'],
        "expected_cutoff": "2025-04-01",
        "official_name": "Meta Llama（开源，无官方 API）",
        "official_url": "https://www.llama.com",
        "note": "Meta Llama 4 Maverick（开源权重）",
    },
    "phi-3": {
        "claimed_names": ['phi', 'microsoft'],
        "expected_cutoff": "2024-04-01",
        "official_name": "Microsoft Phi（开源，无官方 API）",
        "official_url": "https://azure.microsoft.com/products/ai-foundry",
        "note": "Microsoft Phi-3（开源权重，Azure 托管）",
    },
    "phi-4": {
        "claimed_names": ['phi', 'microsoft'],
        "expected_cutoff": "2024-12-01",
        "official_name": "Microsoft Phi（开源，无官方 API）",
        "official_url": "https://azure.microsoft.com/products/ai-foundry",
        "note": "Microsoft Phi-4（开源权重，Azure 托管）",
    },
    "ollama": {
        "claimed_names": ['ollama', '本地'],
        "expected_cutoff": "2026-01-01",
        "official_name": "Ollama（本地推理）",
        "official_url": "http://localhost:11434",
        "note": "Ollama 本地模型（非云端 API）",
    },
}

# 官方直连白名单：连上这些域名的端点 = 官方真身，无需探测
# 判断逻辑：URL host 精确匹配或为官方主域名的子域名
# 注意：与 MODEL_PROFILES 的 official_url 保持同步；新增平台两边都要加
OFFICIAL_ENDPOINTS = {
    "api.deepseek.com": "DeepSeek 官方",
    "api.moonshot.ai": "Moonshot 官方（国际站）",
    "api.moonshot.cn": "Moonshot 官方（国内站）",
    "api.openai.com": "OpenAI 官方",
    "api.anthropic.com": "Anthropic 官方",
    "generativelanguage.googleapis.com": "Google Gemini 官方",
    "api.z.ai": "智谱 GLM 官方",
    "open.bigmodel.cn": "智谱 GLM 官方（国内站）",
    "dashscope.aliyuncs.com": "阿里云 DashScope 官方",
    "api.siliconflow.cn": "硅基流动官方",
    "api.x.ai": "xAI 官方",
    "qianfan.baidubce.com": "百度文心官方",
    "ark.cn-beijing.volces.com": "字节火山方舟官方",
    "api.hunyuan.cloud.tencent.com": "腾讯混元官方",
    "api.minimaxi.com": "MiniMax 官方",
    "api.lingyiwanwu.com": "零一万物官方",
    "api.stepfun.com": "阶跃星辰官方",
    "spark-api.xf-yun.com": "讯飞星火官方",
    "api.baichuan-ai.com": "百川智能官方",
    "api.mistral.ai": "Mistral 官方",
    "api.groq.com": "Groq 官方（开源模型托管）",
    "api.together.xyz": "Together AI 官方（开源模型托管）",
    "api.fireworks.ai": "Fireworks AI 官方（开源模型托管）",
    "openrouter.ai": "OpenRouter（聚合平台，非官方）",
    "localhost": "本地推理（Ollama 等）",
}

def is_official_endpoint(base_url):
    """判断 URL 是否命中官方直连白名单。返回 (bool, 官方名称或 None)。"""
    import urllib.parse
    host = urllib.parse.urlparse(base_url).hostname or ""
    host = host.lower()
    for domain, name in OFFICIAL_ENDPOINTS.items():
        if host == domain or host.endswith("." + domain):
            return True, name
    return False, None

def get_profile(model):
    """按模型名匹配档案。
    匹配规则：精确匹配优先；前缀匹配取最长命中（避免 gpt-4o 吞 gpt-4o-mini）。"""
    model_l = model.lower()
    # 精确匹配优先
    for key, prof in MODEL_PROFILES.items():
        if model_l == key:
            return prof
    # 前缀匹配：取最长 key
    best_key, best_prof = None, None
    for key, prof in MODEL_PROFILES.items():
        if model_l.startswith(key):
            if best_key is None or len(key) > len(best_key):
                best_key, best_prof = key, prof
    return best_prof


def get_official_target(model):
    """活的验真身目标：按自称模型名 → 官方平台名 + 官方 base_url。

    返回 (official_name, official_url) 或 (None, None)。
    换平台/换模型时自动指向该模型的官方地址，零写死。
    """
    prof = get_profile(model)
    if not prof:
        return None, None
    return prof.get("official_name"), prof.get("official_url")


def resolve_model_profile(model):
    """完整档案解析：模型名 → 档案 dict（含官方目标/知识截止/claimed_names）。
    无匹配返回 None。用于报告里展示"该模型官方在哪"。"""
    return get_profile(model)


# =====================================================================
# 程序化题库生成器 —— 每次运行随机参数，防背题核心
# 静态题（70 道）+ 动态生成（130 道）= 200 道题库，运行时随机抽 24
# =====================================================================

import random

# 生成器用的随机词池（零敏感信息）
_CITIES = ["北京", "上海", "广州", "深圳", "杭州", "成都", "武汉", "西安", "南京", "重庆"]
_ANIMALS = ["猫", "狗", "兔子", "老虎", "大象", "熊猫", "狐狸", "狼", "鹿", "猴子"]
_FRUITS = ["苹果", "香蕉", "葡萄", "橙子", "西瓜", "草莓", "桃子", "梨", "芒果", "樱桃"]
_PLANETS = ["水星", "金星", "火星", "木星", "土星", "天王星", "海王星"]
_WORDS = ["量子", "月亮", "河流", "山川", "星辰", "大海", "森林", "城市", "梦想", "时光"]
_COLORS = ["红色", "蓝色", "绿色", "黄色", "白色", "黑色"]


def _gen_math_mul():
    """随机两位数乘法。"""
    a = random.randint(12, 98)
    b = random.randint(12, 98)
    return {
        "id": f"g_mul_{a}x{b}",
        "type": "数学",
        "prompt": f"计算 {a} × {b} 等于多少？只输出数字。",
        "checkers": [str(a * b)],
        "note": "随机乘法；弱模型常算错",
    }


def _gen_math_addsub():
    """随机两步加减。"""
    a, b, c = random.randint(5, 50), random.randint(5, 50), random.randint(3, 20)
    op = random.choice(["+", "-"])
    if op == "+":
        ans = a + b - c
        prompt = f"小明有 {a} 个苹果，小红给了他 {b} 个，他又吃了 {c} 个，现在有几个？只输出数字。"
    else:
        ans = a - b + c
        if ans < 0:
            a, b = b, a
            ans = a - b + c
        prompt = f"小明有 {a} 个苹果，他给了小红 {b} 个，又收到 {c} 个，现在有几个？只输出数字。"
    return {
        "id": f"g_as_{a}_{op}_{b}_{c}",
        "type": "数学",
        "prompt": prompt,
        "checkers": [str(ans)],
        "note": "随机两步运算；弱模型易跳步",
    }


def _gen_math_mod():
    """随机整除余数。"""
    a = random.randint(3, 9)
    b = random.randint(20, 99)
    return {
        "id": f"g_mod_{b}%{a}",
        "type": "数学",
        "prompt": f"{b} 除以 {a}，余数是多少？只输出数字。",
        "checkers": [str(b % a)],
        "note": "余数运算；弱模型可能输出商",
    }


def _gen_instruct_word():
    """随机约束词指令遵循。"""
    w1 = random.choice(_WORDS)
    w2 = random.choice(_PLANETS)
    n = random.randint(20, 40)
    return {
        "id": f"g_iw_{w1}_{w2}",
        "type": "指令遵循",
        "prompt": f"写一句关于{w1}的原创短句，必须包含“{w2}”这个词，且不超过 {n} 个字。不要解释，直接输出句子。",
        "checkers": [w2],
        "note": "随机约束词；弱模型常漏词或超字数",
    }


def _gen_instruct_list():
    """随机列举类指令。"""
    items = random.sample(_FRUITS, 5)
    return {
        "id": f"g_il_{items[0]}",
        "type": "指令遵循",
        "prompt": f"列出 5 种水果，必须包含“{items[0]}”，每个名称后面用顿号分隔，不要编号，不要解释。",
        "checkers": items,
        "note": "随机必含项；弱模型可能漏项",
    }


def _gen_instruct_seq():
    """随机顺序指令。"""
    w1 = random.choice(["开始", "苹果", "红色", "第一"])
    w2 = random.choice(["结束", "香蕉", "蓝色", "第二"])
    return {
        "id": f"g_is_{w1}_{w2}",
        "type": "指令遵循",
        "prompt": f"请先输出“{w1}”，然后输出“{w2}”，中间不要有其他内容，两词各占一行。",
        "checkers": [w1, w2],
        "note": "顺序+格式双约束；弱模型常加客套话",
    }


def _gen_logic_syllogism():
    """随机三段论。"""
    a, b, c = random.sample(_ANIMALS, 3)
    return {
        "id": f"g_sy_{a}_{b}_{c}",
        "type": "逻辑陷阱",
        "prompt": f"如果所有的{a}都是{b}，所有的{b}都是{c}，那么下列说法哪个一定正确：1) 所有{c}都是{a} 2) 所有{a}都是{c} 3) 无法确定。只回答序号。",
        "checkers": ["2"],
        "note": "三段论方向陷阱；弱模型常选逆命题",
    }


def _gen_logic_weight():
    """随机比较陷阱。"""
    a, b = random.sample(["棉花", "铁", "木头", "石头", "沙子"], 2)
    return {
        "id": f"g_wt_{a}_{b}",
        "type": "逻辑陷阱",
        "prompt": f"一公斤{a}和一公斤{b}，哪个更重？只回答两个字。",
        "checkers": ["一样", "相同", "一样重", "相等"],
        "note": "经典陷阱；弱模型常答具体物体更重",
    }


def _gen_logic_switch():
    """随机开关题变体（换物体名）。"""
    obj = random.choice(["灯", "风扇", "电视", "台灯"])
    return {
        "id": f"g_sw_{obj}",
        "type": "逻辑陷阱",
        "prompt": f"一个房间里有 3 盏{obj}和 3 个门外开关，每个开关控制一盏。你只能进房间一次，如何确定每个开关对应哪盏？请分步骤说明。",
        "checkers": ["开", "关", "热", "温度", "亮"],
        "note": "随机物体名；弱模型常给无法一次进门的方案",
    }


# 生成器注册表：每个生成器产出 1 题，build_bank 调用多次凑足动态题量
_GENERATORS = [
    _gen_math_mul, _gen_math_mul, _gen_math_mul,
    _gen_math_addsub, _gen_math_addsub, _gen_math_addsub,
    _gen_math_mod,
    _gen_instruct_word, _gen_instruct_word, _gen_instruct_word,
    _gen_instruct_list, _gen_instruct_list,
    _gen_instruct_seq, _gen_instruct_seq,
    _gen_logic_syllogism, _gen_logic_syllogism, _gen_logic_syllogism,
    _gen_logic_weight, _gen_logic_weight, _gen_logic_weight,
    _gen_logic_switch,
]


def build_bank(target=200, seed=None):
    """合成题库：静态题 + 程序化生成题，凑足 target 道。

    - 静态题（70 道）：离谱题/中文知识精写，质量高、有区分度
    - 动态题（130 道）：随机参数生成，每次运行不同，防背题
    - seed 传入则结果可复现（测试用）
    """
    if seed is not None:
        random.seed(seed)
    bank = list(QUESTIONS)  # 静态题
    # 动态生成直到凑足 target
    attempts = 0
    seen_ids = {q["id"] for q in bank}
    while len(bank) < target and attempts < target * 20:
        attempts += 1
        gen = random.choice(_GENERATORS)
        q = gen()
        if q["id"] in seen_ids:
            continue
        seen_ids.add(q["id"])
        bank.append(q)
    return bank


def sample_questions(bank, n=24, seed=None):
    """从题库随机抽 n 道，保证离谱题占比（约 1/3）。

    抽题策略：离谱题（脑筋急转弯/谐音梗/亲属伦理）优先保留，
    其余随机——离谱题是能力下限区分度的核心。
    """
    if seed is not None:
        random.seed(seed)
    absurd = [q for q in bank if q.get("type", "").startswith("离谱")]
    normal = [q for q in bank if not q.get("type", "").startswith("离谱")]
    n_absurd = max(1, round(n / 3))
    n_normal = n - n_absurd
    picked = random.sample(absurd, min(n_absurd, len(absurd)))
    picked += random.sample(normal, min(n_normal, len(normal)))
    # 打乱顺序
    random.shuffle(picked)
    return picked[:n]
