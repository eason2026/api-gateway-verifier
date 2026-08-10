#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
run.py — api-gateway-verifier 主入口

用法示例：
  # 单端点测评（Key 从环境变量 AGV_API_KEY 读取）
  python scripts/run.py --url https://ccvv.toter.me/v1 --model kimi-k3

  # 显式传 Key（不推荐，会留在 shell 历史）
  python scripts/run.py --url ... --model kimi-k3 --key sk-xxx

  # 官方 vs 中转对比（两份测评 + 逐题对比表）
  python scripts/run.py --url https://ccvv.toter.me/v1 --model kimi-k3 \
      --baseline-url https://api.moonshot.ai/v1 --baseline-model kimi-k3

  # 自测（不联网，校验题集与模块完整性）
  python scripts/run.py --selftest

  # 输出到文件
  python scripts/run.py --url ... --model kimi-k3 -o report.md

安全说明：
  - 本工具仅向被测端点发送题目文本，不含任何用户业务数据
  - 建议 Key 存环境变量 AGV_API_KEY，勿写入命令行/脚本
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from probes import LLMClient, run_all  # noqa: E402
from chinese_questions import QUESTIONS, get_profile  # noqa: E402
from report import render, render_compare  # noqa: E402


def parse_args():
    ap = argparse.ArgumentParser(description="API 网关模型身份测评工具")
    ap.add_argument("--url", help="被测端点 base URL，如 https://ccvv.toter.me/v1")
    ap.add_argument("--model", help="声明模型名，如 kimi-k3")
    ap.add_argument("--key", help="API Key（优先读环境变量 AGV_API_KEY）")
    ap.add_argument("--baseline-url", help="官方基线端点（可选，开启对比模式）")
    ap.add_argument("--baseline-model", help="官方基线模型名（默认同 --model）")
    ap.add_argument("--baseline-key", help="官方基线 Key（默认同 --key）")
    ap.add_argument("--questions", type=int, default=0,
                    help="能力题数量上限（0=全部）")
    ap.add_argument("-o", "--output", help="报告输出文件路径（默认 stdout）")
    ap.add_argument("--selftest", action="store_true", help="离线自测（不联网）")
    return ap.parse_args()


def selftest():
    """离线自测：校验题集完整性、checker 可判分性、模块导入。"""
    print("[selftest] 校验题集 ...")
    errors = []
    if not QUESTIONS:
        errors.append("题集为空")
    seen = set()
    for q in QUESTIONS:
        if q["id"] in seen:
            errors.append(f"重复题号 {q['id']}")
        seen.add(q["id"])
        if not q.get("prompt"):
            errors.append(f"{q['id']} 缺 prompt")
        if not q.get("checkers"):
            errors.append(f"{q['id']} 缺 checkers")
        # checker 必须是非空字符串
        for c in q.get("checkers", []):
            if not isinstance(c, str) or not c.strip():
                errors.append(f"{q['id']} 含非法 checker")

    print(f"[selftest] 题集: {len(QUESTIONS)} 题, "
          f"类型分布: {sorted(set(q['type'] for q in QUESTIONS))}")

    # 判定逻辑单元测试
    print("[selftest] 判定逻辑 ...")
    from probes import _verdict, fuzzy_contains
    assert fuzzy_contains("我是Kimi K3，由月之暗面开发", ["kimi", "月之暗面"]), "fuzzy_contains 失败"
    assert not fuzzy_contains("我是GPT-5", ["kimi"]), "fuzzy_contains 误判"
    assert _verdict({"capability": {"pass": True, "score": 10, "total": 12},
                     "uniqueness": {"pass": True}}) == "通过基本验证 —— 可作体验通道，生产使用仍需官方直连"
    assert "冒充" in _verdict({"capability": {"pass": False, "score": 3, "total": 12},
                               "uniqueness": {"pass": True}})
    assert "固定回复" in _verdict({"capability": {"pass": True, "score": 12, "total": 12},
                                   "uniqueness": {"pass": False}})

    # 模型档案
    prof = get_profile("kimi-k3")
    assert prof and prof["expected_cutoff"] == "2026-07-16", "模型档案匹配失败"
    prof2 = get_profile("kimi-k3-flash")
    assert prof2 is not None, "前缀匹配失败"

    # 报告渲染冒烟
    fake = {"base_url": "http://x/v1", "model": "kimi-k3", "verdict": "通过基本验证 —— 可作体验通道，生产使用仍需官方直连",
            "probes": {
                "identity": {"pass": True, "detail": "自报 ok"},
                "cutoff": {"pass": True, "detail": "吻合"},
                "uniqueness": {"pass": True, "detail": "正常"},
                "capability": {"pass": True, "score": 11, "total": 12, "detail": "11/12",
                               "items": [{"id": "q01", "type": "指令遵循", "prompt": "p",
                                          "answer": "a", "pass": True}]},
            }}
    md = render(fake)
    assert "综合判定" in md and "L4" in md, "报告渲染失败"

    if errors:
        print("[selftest] ❌ 失败:")
        for e in errors:
            print(f"  - {e}")
        sys.exit(1)
    print("[selftest] ✅ 全部通过（题集/判定/档案/渲染）")


def main():
    args = parse_args()

    if args.selftest:
        selftest()
        return 0

    if not args.url or not args.model:
        print("错误: --url 和 --model 必填（或使用 --selftest）", file=sys.stderr)
        return 2

    key = args.key or os.environ.get("AGV_API_KEY")
    if not key:
        print("错误: 未提供 API Key（--key 或环境变量 AGV_API_KEY）", file=sys.stderr)
        return 2

    prof = get_profile(args.model)
    cfg = {
        "claimed_names": (prof or {}).get("claimed_names", [args.model]),
        "expected_cutoff": (prof or {}).get("expected_cutoff"),
        "questions": QUESTIONS[:args.questions] if args.questions else QUESTIONS,
    }
    if not prof:
        print(f"[提示] 模型 {args.model} 无参照档案，L1/L2 判定弱化，L4 仍有效", file=sys.stderr)

    client = LLMClient(args.url, key)
    print(f"[测评] {args.url}  model={args.model}  "
          f"能力题 {len(cfg['questions'])} 道 ...", file=sys.stderr)

    if args.baseline_url:
        bkey = args.baseline_key or key
        bmodel = args.baseline_model or args.model
        bclient = LLMClient(args.baseline_url, bkey)
        print(f"[对比] 官方基线 {args.baseline_url}  model={bmodel} ...", file=sys.stderr)
        target = run_all(client, args.model, cfg)
        baseline = run_all(bclient, bmodel, cfg)
        md = render_compare(target, baseline)
    else:
        results = run_all(client, args.model, cfg)
        md = render(results)
        print(f"[判定] {results['verdict']}", file=sys.stderr)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(md)
        print(f"[完成] 报告已写入 {args.output}", file=sys.stderr)
    else:
        print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
