# api-gateway-verifier

第三方 API 网关 / 中转站 **模型真伪测评工具**。四层探测判断"你买的 Key 背后是不是真模型"，输出 markdown 报告，支持官方 vs 中转对比。

> ⚠️ 学术背景：CISPA 研究（[arXiv:2603.01919](https://arxiv.org/pdf/2603.01919)）实测 45.83% 中转端点指纹验证失败、性能偏差最高 47%。中转站模型替换/降级是真实且普遍的问题。本工具是其轻量落地版——**零依赖、中文题集、自动判分、可 cron 巡检**。

## 四层探测

| 层 | 信号 | 测什么 | 防什么 |
|----|------|--------|--------|
| L1 身份自报 | 弱 | 模型自称是谁 | 可被系统提示词伪造 |
| L2 知识截止 | 中 | 是否提及声明模型的发布年 | 常识性冒名 |
| L3 回复唯一性 | 中 | 同题两答是否一致 | 固定回复假 API |
| L4 中文能力下限 | **最强** | 12 道可自动判分合成题 | 弱模型冒充（能力下限伪装不了） |

## 快速开始

```bash
# 零依赖，Python 3.8+ 即可
git clone https://github.com/xiyisen/api-gateway-verifier
cd api-gateway-verifier

# 离线自测
python scripts/run.py --selftest

# 测评一个中转站（Key 走环境变量，勿写命令行）
export AGV_API_KEY=sk-your-key
python scripts/run.py --url https://ccvv.toter.me/v1 --model kimi-k3

# 官方 vs 中转对比（同一题集，逐题对比表）
python scripts/run.py --url https://ccvv.toter.me/v1 --model kimi-k3 \
    --baseline-url https://api.moonshot.ai/v1 --baseline-model kimi-k3 \
    -o report.md
```

## 报告示例（节选）

```
## L4 能力下限（最强信号）
| 题号 | 类型 | 题目 | 回答(截断) | 判定 |
|------|------|------|-----------|------|
| q01 | 指令遵循 | 写一句关于量子计算的原创短句，必须包含数字 3 和"水星"... | 好的，让我们制作一个关于"加德满都"的... | ❌ |
| q04 | 数学 | 计算 17 × 23 等于多少？只输出数字。 | 391 | ✅ |

**综合判定: 疑似模型降级/冒充（能力题 8/12）—— 不信任**
```

## 安全纪律

1. **只发题目文本**：工具仅向端点发送合成题，不携带任何用户业务数据
2. **Key 用环境变量** `AGV_API_KEY`，勿入库/勿进命令行历史
3. **报告匿名化**：只报数据，不指名道姓指控具体站点
4. **定位**：中转站适合"体验通道"，生产环境永远官方直连

## 判定口径

- `通过基本验证` — 可作体验通道，生产仍需官方直连
- `疑似模型降级/冒充` — L4 能力题 <60% 通过率
- `疑似固定回复/伪API` — L3 两次回答高度一致

## 文件结构

```
├── SKILL.md                  # Hermes skill 入口（npx skills add 可装）
├── scripts/
│   ├── run.py                # 主入口（--url --model --baseline --selftest）
│   ├── probes.py             # 四层探测引擎（仅 stdlib，urllib）
│   ├── chinese_questions.py  # 中文题集 + 模型参照档案
│   └── report.py             # markdown 报告渲染
└── tests/
    └── test_selftest.py      # pytest 包装
```

## 已知局限

- 有限次采样，结果具时效性（模型可能随负载/路由变化）
- L2 依赖模型档案表（发布日），新模型需手动更新 `MODEL_PROFILES`
- L4 启发式判分，方向保守：宁可疑勿轻信
- 无法验证端点数据留存/日志行为——那是外部不可测的

## License

MIT

## 相关

- [CISPA — Real Money, Fake Models (arXiv:2603.01919)](https://arxiv.org/pdf/2603.01919)
- [awesome-ai-api-proxy](https://github.com/howardpen9/awesome-ai-api-proxy)
