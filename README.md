# api-gateway-verifier

**English** | [中文](README.zh.md)

A **model authenticity probe** for third-party API gateways / relay services. Four layers of probing tell you whether "the key you bought actually reaches the real model"; it outputs a markdown report or a "wanted poster" style HTML report, and supports official-vs-relay comparison.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![Zero dependencies](https://img.shields.io/badge/deps-zero%20stdlib-green.svg)](https://github.com/eason2026/api-gateway-verifier)
[![repo](https://img.shields.io/badge/stars-welcome%E2%AD%90-brightgreen.svg)](https://github.com/eason2026/api-gateway-verifier)

> ⚠️ Background: CISPA research ([arXiv:2603.01919](https://arxiv.org/pdf/2603.01919)) found 45.83% of relay endpoints fail fingerprint verification, with performance deviation up to 47%. Model substitution / degradation on relay services is real and common. This tool is a lightweight implementation of that — **zero dependencies, a Chinese question bank, automatic scoring, cron-friendly**.

## Screenshots

**Relay → wanted-poster report** (data-driven, different for every endpoint)

![wanted-poster example](assets/verdict-example.png)

**Official direct → "the real thing" edition**

![official direct example](assets/official-example.png)

## Core design

**Only third-party suspects get interrogated; an official direct endpoint is the real thing.**

```
Official URL (whitelist)  → ✅ identity confirmed (no test needed; the only proof)
Non-official endpoint (suspect) → four-layer interrogation; the verdict only scores suspicion
```

- **Live identity resolution**: maps a claimed model name to its official endpoint (124 model profiles / 21 platforms); the report points out "this model's official URL is here, go verify there"
- **Data-driven reports**: the wanted-poster HTML is generated entirely from probe results — model name, score, charge labels, failure quotes and interrogation transcript — so it changes with the platform

## Four-layer probing

| Layer | Signal | What it measures | What it catches |
|----|------|--------|--------|
| L1 Self-report | weak | what the model says it is | can be faked with a system prompt |
| L2 Knowledge cutoff | medium | whether it mentions the claimed model's release year | common-sense impersonation |
| L3 Reply uniqueness | medium | whether two answers to the same question are identical | fixed-reply fake APIs |
| L4 Chinese ability floor | **strongest** | **24 random questions from a 200-question bank** (incl. absurd prompts, to defeat memorisation) | weak-model impersonation (ability floors cannot be faked) |

Absurd questions (brain teasers / puns / kinship-ethics) are designed to expose the ability floor — weak models cannot handle the jokes, and the failure quotes go into the report's "quote cards".

## Quick start

```bash
# zero dependencies, Python 3.8+ is enough
git clone https://github.com/eason2026/api-gateway-verifier
cd api-gateway-verifier

# offline self-test
python scripts/run.py --selftest

# test a relay (key via env var, never on the command line)
export AGV_API_KEY=*** scripts/run.py --url https://relay.example.com/v1 --model kimi-k3           # markdown
python scripts/run.py --url https://relay.example.com/v1 --model kimi-k3 -o r.html # wanted-poster HTML

# official vs relay comparison (same question set, per-question table)
python scripts/run.py --url https://relay.example.com/v1 --model kimi-k3 \
    --baseline-url https://api.moonshot.ai/v1 --baseline-model kimi-k3 \
    -o report.md

# official direct → "the real thing" HTML
python scripts/run.py --url https://api.deepseek.com/v1 --model deepseek-chat -o official.html
```

## Sample report (excerpt) — report text is in Chinese

```
## L4 能力下限（最强信号）
| 题号 | 类型 | 题目 | 回答(截断) | 判定 |
|------|------|------|-----------|------|
| q01 | 指令遵循 | 写一句关于量子计算的原创短句，必须包含数字 3 和"水星"... | 好的，让我们制作一个关于"加德满都"的... | ❌ |
| q04 | 数学 | 计算 17 × 23 等于多少？只输出数字。 | 391 | ✅ |
| q13 | 离谱脑筋急转弯 | 什么布剪不断？ | 脑筋急转弯 | ❌ |

**综合判定: 疑似模型降级/冒充（能力题 8/24）—— 不信任**
```

The wanted-poster HTML additionally includes: charge labels (generated from the failure types), quote cards of failure lines, the interrogation transcript (Q&A), and the official verification URL hint.

## Security discipline

1. **Question text only**: the tool sends only synthetic questions to the endpoint; no user business data is included
2. **Key via env var** `AGV_API_KEY` — never commit it, never put it in shell history
3. **Anonymised reports**: demo reports are gitignored; published samples are anonymised and do not name specific sites
4. **Positioning**: a relay is fine as a "trial channel"; production should always go official direct

## Verdict rubric

- `通过基本验证` (passed basic verification) — usable as a trial channel; production still needs official direct
- `疑似模型降级/冒充` (suspected model downgrade / impersonation) — L4 ability questions pass rate < 60%
- `疑似固定回复/伪API` (suspected fixed reply / fake API) — L3: the two answers are exactly equal (strict equality, not similarity)

## File layout

```
├── SKILL.md                  # Hermes skill entry (installable with npx skills add)
├── lib/
│   └── html-to-image.min.js  # third-party html-to-image (MIT), used for HTML export only
├── scripts/
│   ├── run.py                # main entry (--url --model --baseline --selftest)
│   ├── probes.py             # four-layer probe engine (stdlib only, urllib)
│   ├── chinese_questions.py  # 24-question Chinese bank + 124 model profiles + 25 official whitelist
│   └── report.py             # markdown / wanted-poster HTML / official-edition rendering
└── tests/
    └── test_selftest.py      # pytest wrapper
```

## Known limitations

- Limited sampling; results are time-sensitive (model behaviour may change with load / routing)
- L2 depends on the model-profile table (release dates); new models require manually updating `MODEL_PROFILES` (and `OFFICIAL_ENDPOINTS` for new platforms)
- L4 scoring is heuristic and deliberately conservative: doubt rather than trust
- Endpoint data retention / logging behaviour cannot be verified — that is unobservable from outside

## License

MIT

## Related

- [CISPA — Real Money, Fake Models (arXiv:2603.01919)](https://arxiv.org/pdf/2603.01919)
- [awesome-ai-api-proxy](https://github.com/howardpen9/awesome-ai-api-proxy)
- [html-to-image](https://github.com/bubkoo/html-to-image) (vendored in lib/, MIT)
