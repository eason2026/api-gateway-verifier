# api-gateway-verifier

[English](README.md) | **中文**

第三方 API 网关 / 中转站 **模型真伪测评工具**。四层探测判断"你买的 Key 背后是不是真模型"，输出 markdown 或通缉令风 HTML 报告，支持官方 vs 中转对比。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![零依赖](https://img.shields.io/badge/依赖-零依赖%20stdlib-green.svg)](https://github.com/eason2026/api-gateway-verifier)
[![repo](https://img.shields.io/badge/星星-欢迎⭐-brightgreen.svg)](https://github.com/eason2026/api-gateway-verifier)

> ⚠️ 学术背景：CISPA 研究（[arXiv:2603.01919](https://arxiv.org/pdf/2603.01919)）实测 45.83% 中转端点指纹验证失败、性能偏差最高 47%。中转站模型替换/降级是真实且普遍的问题。本工具是其轻量落地版——**零依赖、中文题集、自动判分、可 cron 巡检**。

## 截图

**中转站 → 通缉令风报告**（数据驱动，千台千面）

![通缉令示例](assets/verdict-example.png)

**官方直连 → 真身大佬版**

![官方直连示例](assets/official-example.png)

## 核心设计

**只有第三方嫌疑人才需要审问，官方直连就是真身。**

```
官方 URL（白名单）→ ✅ 确认真身（免测，唯一证明途径）
非官方端点（嫌疑人）→ 四层审问，结论只评估可疑程度
```

- **活的验真身**：按自称模型名解析官方地址（124 个模型档案 / 21 个平台），报告自动提示"该模型的官方 URL 在这，去那验"
- **千台千面**：通缉令 HTML 报告完全数据驱动——模型名/分数/罪名标签/翻车实录/审讯实录全部从探测结果动态生成，换平台自动变

## 四层探测

| 层 | 信号 | 测什么 | 防什么 |
|----|------|--------|--------|
| L1 身份自报 | 弱 | 模型自称是谁 | 可被系统提示词伪造 |
| L2 知识截止 | 中 | 是否提及声明模型的发布年 | 常识性冒名 |
| L3 回复唯一性 | 中 | 同题两答是否完全一致 | 固定回复假 API |
| L4 中文能力下限 | **最强** | **200 道题库随机抽 24**（含离谱题组，防背题） | 弱模型冒充（能力下限伪装不了） |

离谱题（脑筋急转弯/谐音梗/亲属伦理）专门暴露能力下限——弱模型接不住梗，翻车实录自动进报告的"金句卡"。

## 快速开始

```bash
# 零依赖，Python 3.8+ 即可
git clone https://github.com/eason2026/api-gateway-verifier
cd api-gateway-verifier

# 离线自测
python scripts/run.py --selftest

# 测评一个中转站（Key 走环境变量，勿写命令行）
export AGV_API_KEY=sk-your-key
python scripts/run.py --url https://relay.example.com/v1 --model kimi-k3           # markdown
python scripts/run.py --url https://relay.example.com/v1 --model kimi-k3 -o r.html # 通缉令 HTML

# 官方 vs 中转对比（同一题集，逐题对比表）
python scripts/run.py --url https://relay.example.com/v1 --model kimi-k3 \
    --baseline-url https://api.moonshot.ai/v1 --baseline-model kimi-k3 \
    -o report.md

# 官方直连 → "真身大佬砸场子"版 HTML
python scripts/run.py --url https://api.deepseek.com/v1 --model deepseek-chat -o official.html
```

## 报告示例（节选）

```
## L4 能力下限（最强信号）
| 题号 | 类型 | 题目 | 回答(截断) | 判定 |
|------|------|------|-----------|------|
| q01 | 指令遵循 | 写一句关于量子计算的原创短句，必须包含数字 3 和"水星"... | 好的，让我们制作一个关于"加德满都"的... | ❌ |
| q04 | 数学 | 计算 17 × 23 等于多少？只输出数字。 | 391 | ✅ |
| q13 | 离谱脑筋急转弯 | 什么布剪不断？ | 脑筋急转弯 | ❌ |

**综合判定: 疑似模型降级/冒充（能力题 8/24）—— 不信任**
```

通缉令 HTML 版还包含：涉嫌罪名标签（按失败题类型自动生成）、翻车实录金句卡、
审讯实录（一问一答）、官方验真身地址提示。

## 安全纪律

1. **只发题目文本**：工具仅向端点发送合成题，不携带任何用户业务数据
2. **Key 用环境变量** `AGV_API_KEY`，勿入库/勿进命令行历史
3. **报告匿名化**：演示报告 gitignore，发布样例匿名化，不指名道姓指控具体站点
4. **定位**：中转站适合"体验通道"，生产环境永远官方直连

## 判定口径

- `通过基本验证` — 可作体验通道，生产仍需官方直连
- `疑似模型降级/冒充` — L4 能力题 <60% 通过率
- `疑似固定回复/伪API` — L3 两次回答完全一致（严格相等，非相似）

## 文件结构

```
├── SKILL.md                  # Hermes skill 入口（npx skills add 可装）
├── lib/
│   └── html-to-image.min.js  # 第三方库 html-to-image (MIT)，仅 HTML 导出用
├── scripts/
│   ├── run.py                # 主入口（--url --model --baseline --selftest）
│   ├── probes.py             # 四层探测引擎（仅 stdlib，urllib）
│   ├── chinese_questions.py  # 24 题中文题集 + 124 模型档案 + 25 官方白名单
│   └── report.py             # markdown / 通缉令 HTML / 大佬版渲染
└── tests/
    └── test_selftest.py      # pytest 包装
```

## 已知局限

- 有限次采样，结果具时效性（模型可能随负载/路由变化）
- L2 依赖模型档案表（发布日），新模型需手动更新 `MODEL_PROFILES`（新增平台同时更新 `OFFICIAL_ENDPOINTS`）
- L4 启发式判分，方向保守：宁可疑勿轻信
- 无法验证端点数据留存/日志行为——那是外部不可测的

## License

MIT

## 相关

- [CISPA — Real Money, Fake Models (arXiv:2603.01919)](https://arxiv.org/pdf/2603.01919)
- [awesome-ai-api-proxy](https://github.com/howardpen9/awesome-ai-api-proxy)
- [html-to-image](https://github.com/bubkoo/html-to-image)（lib/ 内嵌库，MIT）
