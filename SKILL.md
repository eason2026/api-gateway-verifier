---
name: api-gateway-verifier
description: 测评第三方 API 网关/中转站模型真伪。四层探测（身份自报/知识截止/回复唯一性/中文能力下限），输出 markdown 报告，可官方 vs 中转对比。触发词：验中转站、模型真伪、kimi key 测评、gateway verify。
version: 1.0.0
metadata:
  hermes:
    tags: [security, api, verification, chinese, gateway]
    category: security
---

# API Gateway Verifier — 中转站模型真伪测评

对任意 OpenAI 兼容端点（特别是第三方中转站/API 网关）执行四层探测，
判断其声明的模型是否真实，输出 markdown 报告。

## 何时使用

- 用户拿到一个第三方 API Key（中转站/网关），想知道"这 Key 背后是不是真模型"
- 用户想对比官方 API 与中转站的模型质量差异
- 用户想定期（cron）巡检中转站是否悄悄降级/换模型

## 四层探测

| 层 | 信号强度 | 测什么 | 防什么 |
|----|---------|--------|--------|
| L1 身份自报 | 弱 | 模型自称是谁 | 可被系统提示词伪造 |
| L2 知识截止 | 中 | 回答是否提及声明模型的发布年 | 常识性冒名 |
| L3 回复唯一性 | 中 | 同题两答是否一致 | 固定回复假 API |
| L4 中文能力下限 | **最强** | 12 道可自动判分的合成题 | 弱模型冒充（伪装不了能力下限） |

## 快速开始

```bash
cd api-gateway-verifier

# 离线自测
python scripts/run.py --selftest

# 单端点测评（Key 存环境变量，勿写命令行）
export AGV_API_KEY=sk-xxx
python scripts/run.py --url https://ccvv.toter.me/v1 --model kimi-k3

# 官方 vs 中转对比
python scripts/run.py --url https://ccvv.toter.me/v1 --model kimi-k3 \
    --baseline-url https://api.moonshot.ai/v1 --baseline-model kimi-k3 \
    -o report.md
```

## 安全纪律（重要）

1. **工具只发送题目文本**（合成题，零敏感信息），不携带任何用户业务数据
2. **Key 用环境变量** `AGV_API_KEY`，勿写入命令行/脚本/仓库
3. **报告只报匿名数据**，不要指名道姓指控具体站点（可能吃商誉官司）
4. 中转站适合"体验通道"，生产环境永远官方直连

## 判定口径

- `通过基本验证` — 可作体验通道，生产仍需官方直连
- `疑似模型降级/冒充` — L4 能力题 <60% 通过率
- `疑似固定回复/伪API` — L3 两次回答高度一致

## 文件结构

```
api-gateway-verifier/
├── SKILL.md                  # 本文件
├── README.md                 # 项目说明（GitHub 首页）
├── .env.example              # 环境变量模板
├── LICENSE                   # MIT
├── scripts/
│   ├── run.py                # 主入口（--url --model --baseline --selftest）
│   ├── probes.py             # 四层探测引擎（零依赖 stdlib）
│   ├── chinese_questions.py  # 中文题集 + 模型参照档案
│   └── report.py             # markdown 报告渲染
└── tests/
    └── test_selftest.py      # pytest 包装（可选）
```

## 注意事项 / 已知局限

- 探测为有限次采样，模型可能随负载/路由变化，结果具时效性
- L2 依赖模型档案表（发布日），新模型需手动更新 `chinese_questions.py` 的 `MODEL_PROFILES`
- L4 为启发式判分，存在误报可能（但方向保守：宁可疑勿轻信）
- 参考学术背景：CISPA《Real Money, Fake Models》(arXiv:2603.01919) 实证 45.83% 中转端点指纹失败——本工具是其轻量落地版，非学术替代
