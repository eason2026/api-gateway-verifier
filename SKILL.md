---
name: api-gateway-verifier
description: 测评第三方 API 网关/中转站模型真伪。四层探测（身份自报/知识截止/回复唯一性/中文能力下限24题），官方URL白名单直判真身，输出 markdown/通缉令HTML报告。触发词：验中转站、模型真伪、kimi key 测评、gateway verify。
version: 1.0.0
metadata:
  hermes:
    tags: [security, api, verification, chinese, gateway]
    category: security
---

# API Gateway Verifier — 中转站模型真伪测评

对任意 OpenAI 兼容端点（特别是第三方中转站/API 网关）执行四层探测，
判断其声明的模型是否真实，输出 markdown 或通缉令风 HTML 报告。

## 何时使用

- 用户拿到一个第三方 API Key（中转站/网关），想知道"这 Key 背后是不是真模型"
- 用户想对比官方 API 与中转站的模型质量差异
- 用户想定期（cron）巡检中转站是否悄悄降级/换模型

## 核心设计：只有第三方嫌疑人才需要审问

```
官方 URL（白名单）→ ✅ 确认真身（免测，唯一证明途径）
非官方端点（嫌疑人）→ 四层审问，结论只评估可疑程度：
  ├─ 高度疑似真身 —— 能力≥90% + 身份/截止全吻合（但黑盒无法证实）
  ├─ 能力达标，身份存疑 —— 能力强但身份/截止有破绽
  ├─ 通过基本验证 —— 能力 60-90%，可作体验通道
  ├─ 疑似模型降级/冒充 —— 能力题 <60%
  └─ 疑似固定回复/伪API —— L3 两次回答完全一致
  ✗ 审问永远不会输出"确认真身"——探测证明不了真身
```

**验真身是活的**：`get_official_target(model)` 按自称模型名解析官方地址
（124 个模型档案 / 21 个平台），报告自动提示"该模型的官方 URL 在这，去那验"。
未收录模型诚实标注"无官方档案，请自行核实"。

## 四层探测

| 层 | 信号强度 | 测什么 | 防什么 |
|----|---------|--------|--------|
| L1 身份自报 | 弱 | 模型自称是谁 | 可被系统提示词伪造 |
| L2 知识截止 | 中 | 回答是否提及声明模型的发布年 | 常识性冒名 |
| L3 回复唯一性 | 中 | 同题两答是否完全一致 | 固定回复假 API |
| L4 中文能力下限 | **最强** | **200 道题库随机抽 24**（含离谱题组，防背题） | 弱模型冒充（能力下限伪装不了） |

离谱题（脑筋急转弯/谐音梗/亲属伦理）专门暴露"能力下限"——弱模型接不住梗，
且翻车实录自动进通缉令报告的"金句卡"。

## 快速开始

```bash
cd api-gateway-verifier

# 离线自测（题集/判定/档案/渲染）
python scripts/run.py --selftest

# 单端点测评（Key 存环境变量，勿写命令行）
export AGV_API_KEY=sk-xxx
python scripts/run.py --url https://xxx.example.com/v1 --model kimi-k3        # markdown
python scripts/run.py --url https://xxx.example.com/v1 --model kimi-k3 -o r.html  # 通缉令 HTML

# 官方 vs 中转对比（同一题集，逐题对比表）
python scripts/run.py --url https://xxx.example.com/v1 --model kimi-k3 \
    --baseline-url https://api.moonshot.ai/v1 --baseline-model kimi-k3 \
    -o report.md

# 官方直连 → 大佬砸场子版 HTML
python scripts/run.py --url https://api.deepseek.com/v1 --model deepseek-chat -o official.html
```

## 输出格式

- `-o xxx.md` → markdown 报告（四层明细 + 逐题表 + 判定 + 官方验真身提示）
- `-o xxx.html` → **通缉令风 HTML**（数据驱动，千台千面：模型名/分数/罪名标签/
  翻车实录/审讯实录全部从探测结果动态生成，换平台自动变）+ 官方"大佬砸场子"版

## 安全纪律（重要）

1. **工具只发送题目文本**（合成题，零敏感信息），不携带任何用户业务数据
2. **Key 用环境变量** `AGV_API_KEY`，勿写入命令行/脚本/仓库
3. **报告不指名道姓**：演示报告 gitignore，发布样例匿名化
4. 中转站适合"体验通道"，生产环境永远官方直连

## 判定口径

- `通过基本验证` — 可作体验通道，生产仍需官方直连
- `疑似模型降级/冒充` — L4 能力题 <60% 通过率
- `疑似固定回复/伪API` — L3 两次回答完全一致（严格相等，非相似）

## 文件结构

```
api-gateway-verifier/
├── SKILL.md                  # 本文件
├── README.md                 # 项目说明（GitHub 首页）
├── .env.example              # 环境变量模板
├── LICENSE                   # MIT
├── lib/
│   └── html-to-image.min.js  # 第三方库（MIT，仅 HTML 导出用）
├── scripts/
│   ├── run.py                # 主入口（--url --model --baseline --selftest）
│   ├── probes.py             # 四层探测引擎（零依赖 stdlib）
│   ├── chinese_questions.py  # 24 题中文题集 + 124 模型档案 + 25 官方白名单
│   └── report.py             # markdown / 通缉令 HTML / 大佬版渲染
└── tests/
    └── test_selftest.py      # pytest 包装（可选）
```

## 注意事项 / 已知局限

- 探测为有限次采样，模型可能随负载/路由变化，结果具时效性
- L2 依赖模型档案表（发布日），新模型需手动更新 `chinese_questions.py` 的 `MODEL_PROFILES`
  （新增平台需同时更新 `OFFICIAL_ENDPOINTS`）
- L4 为启发式判分，存在误报可能（但方向保守：宁可疑勿轻信）
- 参考学术背景：CISPA《Real Money, Fake Models》(arXiv:2603.01919) 实证 45.83% 中转端点指纹失败——本工具是其轻量落地版，非学术替代
