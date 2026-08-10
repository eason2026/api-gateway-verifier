# -*- coding: utf-8 -*-
"""
report.py — 生成 markdown 测评报告

输出结构：
  # API 网关模型测评报告
  概览表（端点/模型/判定/时间）
  四层探测明细（身份/截止/唯一性/能力）
  能力题逐题结果表
  判定结论 + 使用建议
  免责声明
"""

import datetime


def render(results):
    """results: run_all() 的返回值 dict。返回 markdown 字符串。"""
    r = results
    probes = r["probes"]
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    lines = []
    lines.append("# API 网关模型测评报告")
    lines.append("")
    lines.append(f"- **被测端点**: `{r['base_url']}`")
    lines.append(f"- **声明模型**: `{r['model']}`")
    lines.append(f"- **测评时间**: {ts}")
    lines.append("")

    # 概览
    lines.append("## 概览")
    lines.append("")
    lines.append("| 探测层 | 结果 |")
    lines.append("|--------|------|")
    lines.append(f"| L1 身份自报 | {'✅ 匹配' if probes['identity']['pass'] else '❌ 不匹配'} |")
    cutoff = probes['cutoff']
    lines.append(f"| L2 知识截止 | {'✅ 吻合' if cutoff['pass'] else ('⚪ 未判定' if cutoff['pass'] is None else '❌ 不吻合')} |")
    lines.append(f"| L3 回复唯一性 | {'✅ 正常' if probes['uniqueness']['pass'] else '❌ 疑似固定回复'} |")
    cap = probes['capability']
    cap_txt = f"{cap.get('score', 0)}/{cap.get('total', 0)}" if cap.get('total') else "—"
    cap_ok = cap.get('pass', False)
    lines.append(f"| L4 能力下限 | {'✅ ' if cap_ok else '❌ '}{cap_txt} |")
    lines.append("")
    lines.append(f"**综合判定: {r['verdict']}**")
    lines.append("")

    # L1
    lines.append("## L1 身份自报（弱信号）")
    lines.append("")
    lines.append(f"> {probes['identity']['detail']}")
    lines.append("")

    # L2
    lines.append("## L2 知识截止（中等信号）")
    lines.append("")
    lines.append(f"> {probes['cutoff']['detail']}")
    lines.append("")

    # L3
    lines.append("## L3 回复唯一性（防固定回复）")
    lines.append("")
    lines.append(f"> {probes['uniqueness']['detail']}")
    lines.append("")

    # L4
    lines.append("## L4 能力下限（最强信号）")
    lines.append("")
    if cap.get('items'):
        lines.append("| 题号 | 类型 | 题目 | 回答(截断) | 判定 |")
        lines.append("|------|------|------|-----------|------|")
        for it in cap["items"]:
            ans = it["answer"].replace("\n", " ")[:60]
            mark = "✅" if it["pass"] else "❌"
            lines.append(f"| {it['id']} | {it['type']} | {it['prompt']} | {ans} | {mark} |")
        lines.append("")
        lines.append(f"> 通过 {cap.get('score', 0)}/{cap.get('total', 0)} 题。")
        lines.append("")
    else:
        lines.append("> 无题目执行结果。")
        lines.append("")

    # 结论
    lines.append("## 使用建议")
    lines.append("")
    if r['verdict'].startswith("通过"):
        lines.append("- 该端点通过基本验证，**可作体验通道**（如尝鲜新模型手感）。")
        lines.append("- **生产环境仍建议官方直连**：中转站无法保证数据不留存、不套娃、不跑路。")
        lines.append("- 敏感业务数据请勿经中转站传输。")
    else:
        lines.append("- 该端点**未通过验证**，不建议作为任何生产链路依赖。")
        lines.append("- 若仅尝鲜：小额充值、不传敏感数据、用完即弃。")
    lines.append("")

    # 免责
    lines.append("---")
    lines.append("*本报告由 api-gateway-verifier 自动生成，结果基于有限次探测，"
                 "不构成对任何服务商的结论性指控。模型可能随时间、负载、路由变化；"
                 "能力题判定为启发式，存在误报可能。*")
    lines.append("")
    return "\n".join(lines)


def render_compare(target, baseline):
    """target 与 baseline 两份 run_all() 结果对比渲染。"""
    lines = []
    lines.append("# API 网关模型测评报告（官方 vs 中转对比）")
    lines.append("")
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines.append(f"- **测评时间**: {ts}")
    lines.append("")

    def cap_of(r):
        c = r["probes"]["capability"]
        return f"{c.get('score', 0)}/{c.get('total', 0)}"

    lines.append("## 能力下限对比")
    lines.append("")
    lines.append("| 端点 | 声明模型 | 身份 | 截止 | 唯一性 | 能力题 | 判定 |")
    lines.append("|------|----------|------|------|--------|--------|------|")
    for label, r in (("官方基线", baseline), ("被测端点", target)):
        p = r["probes"]
        lines.append(
            f"| {label} | `{r['model']}` | "
            f"{'✅' if p['identity']['pass'] else '❌'} | "
            f"{'✅' if p['cutoff']['pass'] else ('⚪' if p['cutoff']['pass'] is None else '❌')} | "
            f"{'✅' if p['uniqueness']['pass'] else '❌'} | "
            f"{cap_of(r)} | {r['verdict']} |")
    lines.append("")

    # 逐题对比
    t_items = {it["id"]: it for it in target["probes"]["capability"].get("items", [])}
    b_items = {it["id"]: it for it in baseline["probes"]["capability"].get("items", [])}
    if t_items and b_items:
        lines.append("## 逐题对比")
        lines.append("")
        lines.append("| 题号 | 类型 | 官方基线 | 被测端点 | 差异 |")
        lines.append("|------|------|----------|----------|------|")
        for qid in t_items:
            t = t_items[qid]
            b = b_items.get(qid)
            t_ok = "✅" if t["pass"] else "❌"
            if b is None:
                lines.append(f"| {qid} | {t['type']} | — | {t_ok} | 仅被测 |")
                continue
            b_ok = "✅" if b["pass"] else "❌"
            diff = "同" if t_ok == b_ok else "**异**"
            lines.append(f"| {qid} | {t['type']} | {b_ok} | {t_ok} | {diff} |")
        lines.append("")

    lines.append("---")
    lines.append("*对比基于同一题集、相近时间窗。官方基线仅为参照，不代表官方模型"
                 "在所有任务上的绝对表现。*")
    lines.append("")
    return "\n".join(lines)
