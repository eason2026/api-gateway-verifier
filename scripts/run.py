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
import datetime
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
    from probes import _verdict, _verdict_compare, fuzzy_contains
    assert fuzzy_contains("我是Kimi K3，由月之暗面开发", ["kimi", "月之暗面"]), "fuzzy_contains 失败"
    assert not fuzzy_contains("我是GPT-5", ["kimi"]), "fuzzy_contains 误判"

    # 嫌疑人审问结论（v3）：探测永远不输出"确认真身"
    full_pass = {"capability": {"pass": True, "score": 22, "total": 24},
                 "identity": {"pass": True}, "cutoff": {"pass": True},
                 "uniqueness": {"pass": True}}
    v = _verdict(full_pass)
    assert "高度疑似" in v, f"高度疑似分支失败: {v}"
    assert v.startswith("高度疑似"), f"判定头不应为'确认真身': {v}"
    assert "官方 URL" in v or "官方直连" in v, f"应提示官方直连: {v}"
    strong_id_doubt = {"capability": {"pass": True, "score": 22, "total": 24},
                       "identity": {"pass": True}, "cutoff": {"pass": False},
                       "uniqueness": {"pass": True}}
    assert "身份存疑" in _verdict(strong_id_doubt), "身份存疑分支失败"
    weak = {"capability": {"pass": False, "score": 3, "total": 12},
            "identity": {"pass": False}, "cutoff": {"pass": None},
            "uniqueness": {"pass": True}}
    assert "冒充" in _verdict(weak), "降级分支失败"
    fake = {"capability": {"pass": True, "score": 24, "total": 24},
            "identity": {"pass": True}, "cutoff": {"pass": True},
            "uniqueness": {"pass": False}}
    assert "固定回复" in _verdict(fake), "伪API分支失败"

    # 官方 URL 白名单判定（真身唯一途径）
    from chinese_questions import is_official_endpoint
    assert is_official_endpoint("https://api.deepseek.com/v1") == (True, "DeepSeek 官方")
    assert is_official_endpoint("https://api.moonshot.ai/v1")[0] is True
    assert is_official_endpoint("https://ccvv.toter.me/v1") == (False, None)
    assert is_official_endpoint("https://api.deepseek.com.evil.com/v1") == (False, None), "子域名绕过"
    # 新增白名单平台
    assert is_official_endpoint("https://ark.cn-beijing.volces.com/api/v3")[0] is True, "火山方舟"
    assert is_official_endpoint("https://spark-api.xf-yun.com/v1/chat")[0] is True, "讯飞星火"
    assert is_official_endpoint("https://api.minimaxi.com/v1")[0] is True, "MiniMax"
    assert is_official_endpoint("https://api.groq.com/openai/v1")[0] is True, "Groq"
    assert is_official_endpoint("https://openrouter.ai/api/v1") == (True, "OpenRouter（聚合平台，非官方）"), "OpenRouter 标注"
    assert is_official_endpoint("http://localhost:11434/v1")[0] is True, "本地 Ollama"

    # 对比判定
    items_pass = [{"id": f"q{i:02d}", "pass": True} for i in range(1, 25)]
    cmp_ok = _verdict_compare(
        {"capability": {"items": items_pass}, "identity": {"pass": True}},
        {"capability": {"items": items_pass}, "identity": {"pass": True}})
    assert "行为忠实" in cmp_ok and cmp_ok.startswith("与官方基线"), f"对比确认失败: {cmp_ok}"
    items_diff = [{"id": f"q{i:02d}", "pass": (i % 2 == 0)} for i in range(1, 25)]
    cmp_bad = _verdict_compare(
        {"capability": {"items": items_diff}, "identity": {"pass": True}},
        {"capability": {"items": items_pass}, "identity": {"pass": True}})
    assert "分歧" in cmp_bad or "替换" in cmp_bad, f"对比分歧失败: {cmp_bad}"

    # 模型档案
    prof = get_profile("kimi-k3")
    assert prof and prof["expected_cutoff"] == "2026-07-16", "模型档案匹配失败"
    prof2 = get_profile("kimi-k3-flash")
    assert prof2 is not None, "前缀匹配失败"

    # 活的验真身目标：按模型名解析官方地址
    from chinese_questions import get_official_target
    assert get_official_target("kimi-k3") == ("Moonshot 官方", "https://api.moonshot.ai")
    assert get_official_target("gpt-4o") == ("OpenAI 官方", "https://api.openai.com")
    assert get_official_target("claude-sonnet-4") == ("Anthropic 官方", "https://api.anthropic.com")
    assert get_official_target("qwen-max") == ("阿里云 DashScope 官方", "https://dashscope.aliyuncs.com")
    assert get_official_target("grok-4") == ("xAI 官方", "https://api.x.ai")
    assert get_official_target("gpt-4o-flash-123") == ("OpenAI 官方", "https://api.openai.com"), "前缀匹配应解析到官方"
    assert get_official_target("unknown-model-xyz") == (None, None), "未收录模型应返回 None"
    # gpt-4o 前缀匹配不能误吞 gpt-4o-mini（应匹配 mini 档案）
    assert get_official_target("gpt-4o-mini") == ("OpenAI 官方", "https://api.openai.com")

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

    # 200 道题库 + 随机抽题
    from chinese_questions import build_bank, sample_questions
    bank = build_bank(target=200, seed=42)
    assert len(bank) == 200, f"题库应为 200 道，实际 {len(bank)}"
    types = set(q["type"] for q in bank)
    assert "离谱脑筋急转弯" in types and "数学" in types and "指令遵循" in types, "题库类型不完整"
    # 两次抽题（不同 seed）应不同——防背题验证
    s1 = {q["id"] for q in sample_questions(bank, n=24, seed=1)}
    s2 = {q["id"] for q in sample_questions(bank, n=24, seed=2)}
    assert s1 != s2, "两次抽题不应完全相同（防背题失效）"
    picked = sample_questions(bank, n=24, seed=7)
    assert len(picked) == 24, f"应抽 24 道，实际 {len(picked)}"
    absurd_n = sum(1 for q in picked if q["type"].startswith("离谱"))
    assert absurd_n >= 1, "离谱题占比丢失"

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
    # 题库：静态 70 + 程序化生成 = 200 道，随机抽 N 道（默认 24，防背题）
    from chinese_questions import build_bank, sample_questions
    bank = build_bank(target=200)
    picked = sample_questions(bank, n=args.questions if args.questions else 24)
    cfg = {
        "claimed_names": (prof or {}).get("claimed_names", [args.model]),
        "expected_cutoff": (prof or {}).get("expected_cutoff"),
        "questions": picked,
    }
    if not prof:
        print(f"[提示] 模型 {args.model} 无参照档案，L1/L2 判定弱化，L4 仍有效", file=sys.stderr)
    print(f"[测评] {args.url}  model={args.model}  "
          f"本次抽题 {len(picked)} 道（题库 200 道随机）...", file=sys.stderr)

    client = LLMClient(args.url, key)

    # 官方直连白名单：连上官方 URL = 真身，无需探测
    from chinese_questions import is_official_endpoint
    official, official_name = is_official_endpoint(args.url)
    if official:
        try:
            client.chat("hi", args.model, max_tokens=10)
            # 输出格式：-o 以 .html 结尾 → 大佬砸场子版；否则 markdown
            if args.output and args.output.lower().endswith(".html"):
                from report import render_html_official
                md = render_html_official(args.url, args.model, official_name)
            else:
                md = (
                    f"# API 网关模型测评报告\n\n"
                    f"- **被测端点**: `{args.url}`\n"
                    f"- **声明模型**: `{args.model}`\n"
                    f"- **测评时间**: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
                    f"## 综合判定\n\n"
                    f"**✅ 确认真身 —— 官方直连端点（{official_name}）**\n\n"
                    f"该端点命中官方直连白名单（`{args.url}` 属于 `{official_name}`），"
                    f"非第三方中转。无需四层探测：连上官方 URL 即为真身，"
                    f"Key 有效性已验证（chat 请求成功）。\n\n"
                    f"---\n*本报告由 api-gateway-verifier 自动生成。官方直连判定基于 URL 白名单，"
                    f"不保证账号额度/限流等账户状态。*"
                )
        except RuntimeError as e:
            md = (
                f"# API 网关模型测评报告\n\n"
                f"- **被测端点**: `{args.url}`\n"
                f"- **声明模型**: `{args.model}`\n\n"
                f"## ⚠️ 官方直连端点但 Key 验证失败\n\n"
                f"`{args.url}` 命中官方白名单（{official_name}），是官方真身端点，"
                f"但 Key 请求失败：`{e}`。\n\n"
                f"请检查 Key 是否正确、账号是否有效/有余额。"
            )
        if args.output:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(md)
            print(f"[完成] 报告已写入 {args.output}", file=sys.stderr)
        else:
            print(md)
        return 0

    if args.baseline_url:
        bkey = args.baseline_key or key
        bmodel = args.baseline_model or args.model
        bclient = LLMClient(args.baseline_url, bkey)
        print(f"[对比] 官方基线 {args.baseline_url}  model={bmodel} ...", file=sys.stderr)
        target = run_all(client, args.model, cfg)
        baseline = run_all(bclient, bmodel, cfg)
        from probes import _verdict_compare
        target["verdict"] = _verdict_compare(target["probes"], baseline["probes"])
        md = render_compare(target, baseline)
    else:
        results = run_all(client, args.model, cfg)
        # 输出格式：-o 以 .html 结尾 → 数据驱动通缉令版；否则 markdown
        if args.output and args.output.lower().endswith(".html"):
            from report import render_html_verdict
            md = render_html_verdict(results)
        else:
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
